"""
Deduplication: normalize domain, name, city and generate dedupe_key.
Used when inserting organizations; catch unique constraint violations and log as duplicate.
"""

from __future__ import annotations

import re


def normalize_domain(domain: str | None) -> str:
    """Lowercase, remove www, extract root domain."""
    if not domain or not isinstance(domain, str):
        return ""
    s = domain.strip().lower()
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"^www\.", "", s)
    s = s.split("/")[0]
    return s


def normalize_text(text: str | None) -> str:
    """Lowercase, trim, collapse whitespace."""
    if not text or not isinstance(text, str):
        return ""
    return " ".join(text.strip().lower().split())


def generate_dedupe_key(domain: str | None, name: str | None, city: str | None) -> str:
    """Generate unique key: normalized_domain|normalized_name|normalized_city."""
    d = normalize_domain(domain)
    n = normalize_text(name)
    c = normalize_text(city)
    return f"{d}|{n}|{c}"
