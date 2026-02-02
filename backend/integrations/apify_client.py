"""
Apify client: uses APIFY_API_KEY from config only.
No literal API key in this file.
"""

from __future__ import annotations

from typing import Any

from backend.core.config import settings


class ApifyClient:
    """Wrapper for Apify API; init from settings (env only)."""

    def __init__(self) -> None:
        self._api_key = settings.apify_api_key

    def run_actor(self, actor_id: str, run_input: dict[str, Any]) -> dict[str, Any]:
        """Run Apify actor; returns run dict with id and defaultDatasetId. Raises if api_key missing."""
        if not self._api_key:
            raise ValueError("APIFY_API_KEY not set")
        try:
            from apify_client import ApifyClient as _ApifyClient
            client = _ApifyClient(self._api_key)
            run = client.actor(actor_id).call(run_input=run_input)
            return run
        except Exception as e:
            raise RuntimeError(f"Apify run failed: {e}") from e

    def get_dataset(self, dataset_id: str) -> list[dict[str, Any]]:
        """Fetch dataset items from Apify."""
        if not self._api_key:
            raise ValueError("APIFY_API_KEY not set")
        try:
            from apify_client import ApifyClient as _ApifyClient
            client = _ApifyClient(self._api_key)
            return list(client.dataset(dataset_id).iterate_items())
        except Exception as e:
            raise RuntimeError(f"Apify get_dataset failed: {e}") from e
