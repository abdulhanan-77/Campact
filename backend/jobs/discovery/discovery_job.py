"""
Discovery job: get next PENDING city, run Apify Google Search, parse results,
insert organizations with status DISCOVERED, update city_queue.
Idempotent and resumable; all config from env.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.core.database import SessionLocal
from backend.integrations.apify_client import ApifyClient
from backend.jobs.discovery.dedupe import generate_dedupe_key, normalize_domain
from backend.jobs.discovery.query_builder import build_search_queries
from backend.models.city_queue import CityQueue
from backend.models.organization import Organization

logger = logging.getLogger(__name__)

# Apify Google Search Scraper actor ID (public actor)
GOOGLE_SEARCH_ACTOR_ID = "apify/google-search-scraper"


def _extract_domain_from_url(url: str | None) -> str:
    """Extract domain from URL (no protocol, no path)."""
    if not url:
        return ""
    from urllib.parse import urlparse
    parsed = urlparse(url if "://" in url else f"https://{url}")
    host = (parsed.netloc or parsed.path or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host.split("/")[0] or ""


# Generic domains to ignore (search engines, directories if unwanted, social media if we strictly want websites)
IGNORE_DOMAINS = {
    "google.com", "www.google.com", "bing.com", "yahoo.com", 
    "facebook.com", "instagram.com", "twitter.com", "youtube.com",
    "yellowpages.com", "yelp.com", "mapquest.com",
    "linkedin.com", "pinterest.com"
}

def _parse_search_results(items: list[dict[str, Any]], city_name: str, state: str) -> list[dict[str, Any]]:
    """Parse Apify dataset items into organization-like dicts (name, domain, city, snippet)."""
    seen_domains: set[str] = set()
    result = []
    
    logger.info(f"Parsing {len(items)} raw items from Apify...")
    
    # Flatten items if they contain 'organicResults' list
    flat_items = []
    for item in items:
        if "organicResults" in item and isinstance(item["organicResults"], list):
            flat_items.extend(item["organicResults"])
        else:
            flat_items.append(item)
    
    logger.info(f"Flattened to {len(flat_items)} individual search results.")

    for item in flat_items:
        url = item.get("url") or item.get("link") or ""
        domain = _extract_domain_from_url(url)
        
        if not domain:
            logger.debug(f"Skipping item with empty domain: {url}")
            continue
            
        if domain in IGNORE_DOMAINS:
            logger.debug(f"Skipping ignored domain: {domain}")
            continue
            
        if domain in seen_domains:
            continue

        seen_domains.add(domain)
        name = (item.get("title") or item.get("name") or "").strip() or None
        snippet = (item.get("description") or item.get("snippet") or "").strip() or None
        
        # Simple heuristic: if name looks like a URL, skip it
        if name and (name.lower().startswith("http") or name.lower().startswith("www")):
             name = None

        result.append({
            "name": name or domain, # Fallback to domain if no name
            "domain": domain,
            "normalized_domain": normalize_domain(domain),
            "city": city_name,
            "state": state,
            "snippet": snippet,
            "discovery_source": "apify_google_search",
        })
    logger.info(f"Filtered down to {len(result)} unique domains.")
    return result


def get_next_pending_city(db: Session) -> CityQueue | None:
    """Return next city with status PENDING, or None."""
    stmt = select(CityQueue).where(CityQueue.status == "PENDING").order_by(CityQueue.city_name).limit(1)
    return db.execute(stmt).scalar_one_or_none()


def run_discovery_job(city_id: str | None = None) -> dict[str, Any]:
    """
    Run discovery for one city: get next PENDING city (or specific city_id), run Apify, insert orgs, update city.
    Returns summary dict with city_id, city_name, organizations_found, status, error.
    """
    db = SessionLocal()
    city = None
    try:
        if city_id:
            # Fetch specific city by ID
            stmt = select(CityQueue).where(CityQueue.id == city_id)
            city = db.execute(stmt).scalar_one_or_none()
            if not city:
                 return {"status": "error", "error": f"City with id {city_id} not found", "organizations_found": 0}
        else:
            # Default behavior: next PENDING
            city = get_next_pending_city(db)
        
        if not city:
            return {"status": "no_pending_city", "organizations_found": 0}

        city.status = "IN_PROGRESS"
        city.error_message = None
        db.commit()
        db.refresh(city)

        queries = build_search_queries(city.city_name)
        if not queries:
            city.status = "COMPLETED"
            city.organizations_found = 0
            city.last_searched_at = datetime.now(timezone.utc)
            db.commit()
            return {"city_id": str(city.id), "city_name": city.city_name, "organizations_found": 0, "status": "completed"}

        # Apify Google Search Scraper expects 'queries' as a string (newline separated)
        # We join the list of queries into a single string.
        # We also request 100 results per page to maximize yield.
        client = ApifyClient()
        queries_str = "\n".join(queries)
        run_input: dict[str, Any] = {
            "queries": queries_str,
            "resultsPerPage": 100,
            "maxPagesPerQuery": 1,
        }
        
        logger.info(f"Starting Apify Google Search for city: {city.city_name} with {len(queries)} queries (100 results/page)...")
        run = client.run_actor(GOOGLE_SEARCH_ACTOR_ID, run_input)
        dataset_id = run.get("defaultDatasetId")
        if not dataset_id:
            city.status = "FAILED"
            city.error_message = "No defaultDatasetId in run"
            db.commit()
            return {"city_id": str(city.id), "city_name": city.city_name, "status": "failed", "error": city.error_message}

        logger.info(f"Apify run finished for {city.city_name}. Fetching dataset {dataset_id}...")
        items = client.get_dataset(dataset_id)
        logger.info(f"Fetched {len(items)} items from Apify. Parsing results...")
        
        parsed = _parse_search_results(items, city.city_name, city.state or "FL")
        logger.info(f"Parsed {len(parsed)} relevant organizations from search results.")

        inserted = 0
        for p in parsed:
            dedupe_key = generate_dedupe_key(p.get("domain"), p.get("name"), p.get("city"))
            if not dedupe_key or dedupe_key == "||":
                continue
            existing = db.execute(select(Organization).where(Organization.dedupe_key == dedupe_key)).scalar_one_or_none()
            if existing:
                continue
            org = Organization(
                id=uuid.uuid4(),
                name=p.get("name"),
                domain=p.get("domain"),
                normalized_domain=p.get("normalized_domain"),
                city=p.get("city"),
                state=p.get("state"),
                status="DISCOVERED",
                discovery_source=p.get("discovery_source"),
                dedupe_key=dedupe_key,
            )
            db.add(org)
            inserted += 1
        db.commit()

        city.status = "COMPLETED"
        city.organizations_found = inserted
        city.search_count = (city.search_count or 0) + 1
        city.last_searched_at = datetime.now(timezone.utc)
        city.error_message = None
        db.commit()

        logger.info("Discovery completed for city=%s, organizations_found=%s", city.city_name, inserted)
        return {"city_id": str(city.id), "city_name": city.city_name, "organizations_found": inserted, "status": "completed"}
    except Exception as e:
        logger.exception("Discovery job failed: %s", e)
        if city is not None:
            city.status = "FAILED"
            city.error_message = str(e)[:500]
            db.commit()
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()
