"""
Campaign publisher job: find campaigns with min leads (default 15), publish via Instantly API,
update campaigns status PUBLISHED and published_at. Config from env only.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.integrations.instantly_client import InstantlyClient
from backend.models.campaign import Campaign


MIN_LEADS_TO_PUBLISH = 15


def get_campaigns_ready_for_publishing(db: Session, min_leads: int = MIN_LEADS_TO_PUBLISH) -> list[Campaign]:
    """Return campaigns with status DRAFT and leads_added_count >= min_leads."""
    stmt = select(Campaign).where(
        Campaign.status == "DRAFT",
        Campaign.instantly_campaign_id.isnot(None),
        Campaign.leads_added_count >= min_leads,
    )
    return list(db.execute(stmt).scalars().all())


def run_campaign_publisher_job(min_leads: int = MIN_LEADS_TO_PUBLISH) -> dict[str, Any]:
    """
    Publish campaigns that have at least min_leads; update status PUBLISHED and published_at.
    Returns published_count, errors.
    """
    db = SessionLocal()
    published_count = 0
    errors = []
    try:
        campaigns = get_campaigns_ready_for_publishing(db, min_leads=min_leads)
        client = InstantlyClient()
        for campaign in campaigns:
            if not campaign.instantly_campaign_id:
                continue
            try:
                client.publish_campaign(campaign.instantly_campaign_id)
                campaign.status = "PUBLISHED"
                campaign.published_at = datetime.now(timezone.utc)
                db.commit()
                published_count += 1
            except Exception as e:
                errors.append(f"{campaign.id}: {str(e)[:150]}")
                db.rollback()
        return {"published_count": published_count, "errors": errors}
    finally:
        db.close()
