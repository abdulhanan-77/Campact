"""
Instantly client: uses INSTANTLY_API_KEY from config only.
No literal API key in this file.
"""

from __future__ import annotations

from typing import Any

import httpx

from backend.core.config import settings


class InstantlyClient:
    """Instantly API client; init from settings (env only)."""

    BASE_URL = "https://api.instantly.ai/api/v1"

    def __init__(self) -> None:
        self._api_key = settings.instantly_api_key

    def _headers(self) -> dict[str, str]:
        if not self._api_key:
            raise ValueError("INSTANTLY_API_KEY not set")
        return {"Content-Type": "application/json", "api_key": self._api_key}

    def get_campaign(self, campaign_id: str) -> dict[str, Any]:
        """Get campaign by id."""
        with httpx.Client() as client:
            r = client.get(
                f"{self.BASE_URL}/campaign/get",
                params={"campaign_id": campaign_id},
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    def create_campaign(self, name: str, **kwargs: Any) -> dict[str, Any]:
        """Create campaign; returns campaign data."""
        with httpx.Client() as client:
            payload = {"name": name, **kwargs}
            r = client.post(
                f"{self.BASE_URL}/campaign/create",
                json=payload,
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    def add_leads_to_campaign(self, campaign_id: str, leads: list[dict[str, Any]]) -> dict[str, Any]:
        """Add leads to campaign."""
        with httpx.Client() as client:
            r = client.post(
                f"{self.BASE_URL}/lead/add",
                json={"campaign_id": campaign_id, "leads": leads},
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    def publish_campaign(self, campaign_id: str) -> dict[str, Any]:
        """Publish campaign."""
        with httpx.Client() as client:
            r = client.post(
                f"{self.BASE_URL}/campaign/launch",
                params={"campaign_id": campaign_id},
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()

    def get_lead_status(self, campaign_id: str, email: str) -> dict[str, Any]:
        """Get lead status in campaign."""
        with httpx.Client() as client:
            r = client.get(
                f"{self.BASE_URL}/lead/status",
                params={"campaign_id": campaign_id, "email": email},
                headers=self._headers(),
            )
            r.raise_for_status()
            return r.json()
