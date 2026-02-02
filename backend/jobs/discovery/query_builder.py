"""
Search query builder: builds Florida city search queries for Christian church/school.
Uses config from backend/config/search_queries.json; no hardcoded credentials.
"""

from __future__ import annotations

import json
from pathlib import Path

from backend.core.config import settings


def _load_templates() -> list[str]:
    """Load query templates from config file."""
    config_path = Path(__file__).resolve().parents[2] / "config" / "search_queries.json"
    if not config_path.exists():
        return [
            "Christian church {city} Florida",
            "Christian school {city} Florida",
            "Baptist church {city} Florida",
        ]
    with open(config_path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("query_templates", [])


def build_search_queries(city_name: str) -> list[str]:
    """
    Build list of search queries for a Florida city.
    Returns queries like "Christian church Miami Florida", "Christian school Miami Florida", etc.
    """
    templates = _load_templates()
    city = (city_name or "").strip()
    if not city:
        return []
    return [t.format(city=city) for t in templates]
