"""
Enrichment job: crawl /about, /beliefs, /youth (and priority pages) for DISCOVERED orgs,
extract raw text, store in website_intelligence (JSONB), update status ENRICHED.
Throttle and max pages per domain; no hardcoded credentials.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.models.organization import Organization

logger = logging.getLogger(__name__)

PRIORITY_PATHS = ["/about", "/about-us", "/beliefs", "/what-we-believe", "/youth", "/ministries", "/contact"]
MAX_PAGES_PER_DOMAIN = 15
PAGE_TIMEOUT_SEC = 30
THROTTLE_SEC = 2


def _normalize_domain(domain: str) -> str:
    """Ensure domain has scheme for requests."""
    d = (domain or "").strip().lower()
    if not d:
        return ""
    if not d.startswith("http"):
        d = "https://" + d
    return d


def _extract_main_text(html: str, url: str) -> str:
    """Extract main content text from HTML; strip scripts, nav, footer."""
    try:
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header", "form", "iframe"]):
            tag.decompose()
        body = soup.find("body") or soup
        if not body:
            return ""
        text = body.get_text(separator=" ", strip=True)
        return " ".join(text.split())
    except Exception:
        return ""


def _fetch_page(url: str) -> tuple[str, int]:
    """Fetch page; return (text, status_code)."""
    try:
        with httpx.Client(timeout=PAGE_TIMEOUT_SEC, follow_redirects=True) as client:
            r = client.get(url)
            r.raise_for_status()
            text = _extract_main_text(r.text, url)
            return text[:50000], r.status_code
    except Exception as e:
        logger.debug("Fetch failed %s: %s", url, e)
        return "", 0


def _crawl_domain(domain: str) -> list[dict[str, Any]]:
    """Crawl priority paths for domain; return list of {page_type, url, text_content, word_count}."""
    base = _normalize_domain(domain)
    if not base:
        return []
    parsed = urlparse(base)
    base_host = parsed.netloc or ""
    pages = []
    for path in PRIORITY_PATHS:
        if len(pages) >= MAX_PAGES_PER_DOMAIN:
            break
        url = urljoin(base, path)
        if urlparse(url).netloc != base_host:
            continue
        time.sleep(THROTTLE_SEC)
        text, status = _fetch_page(url)
        if not text and status != 200:
            continue
        page_type = path.strip("/").replace("-", "_") or "home"
        word_count = len(text.split())
        pages.append({
            "page_type": page_type,
            "url": url,
            "text_content": text[:30000],
            "word_count": word_count,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
        })
    return pages


def get_orgs_for_enrichment(db: Session, batch_size: int = 50) -> list[Organization]:
    """Return organizations with status DISCOVERED and non-null domain."""
    stmt = (
        select(Organization)
        .where(Organization.status == "DISCOVERED", Organization.domain.isnot(None), Organization.domain != "")
        .limit(batch_size)
    )
    return list(db.execute(stmt).scalars().all())


def run_enrichment_batch(batch_size: int = 50) -> dict[str, Any]:
    """
    Run enrichment for a batch of DISCOVERED orgs: crawl, extract, store website_intelligence, set ENRICHED.
    Returns summary with enriched_count, failed_count, errors.
    """
    db = SessionLocal()
    enriched_count = 0
    failed_count = 0
    errors: list[str] = []
    try:
        orgs = get_orgs_for_enrichment(db, batch_size=batch_size)
        for org in orgs:
            try:
                pages = _crawl_domain(org.domain or "")
                if not pages:
                    org.status = "ENRICHED"
                    org.website_intelligence = {"pages": [], "note": "no_content_fetched"}
                else:
                    org.website_intelligence = {"pages": pages, "extracted_at": datetime.now(timezone.utc).isoformat()}
                    org.status = "ENRICHED"
                db.commit()
                enriched_count += 1
            except Exception as e:
                failed_count += 1
                errors.append(f"{org.id}: {str(e)[:200]}")
                db.rollback()
                continue
        return {"enriched_count": enriched_count, "failed_count": failed_count, "errors": errors[:20]}
    finally:
        db.close()
