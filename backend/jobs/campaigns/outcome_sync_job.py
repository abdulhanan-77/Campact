"""
Outcome sync job: pull replied, bounced, unsubscribed from Instantly for orgs in campaigns;
update organizations.outcome_status; on BOUNCED/UNSUBSCRIBED add to suppression_list and set org SUPPRESSED.
Config from env only.
"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.integrations.instantly_client import InstantlyClient
from backend.models.campaign import Campaign
from backend.models.organization import Organization
from backend.services.suppression_service import add_to_suppression_list

logger = logging.getLogger(__name__)


def get_orgs_in_active_campaigns(db: Session) -> list[Organization]:
    """Return organizations with status ADDED_TO_CAMPAIGN or SENT and non-null instantly_campaign_id."""
    stmt = select(Organization).where(
        Organization.status.in_(["ADDED_TO_CAMPAIGN", "SENT"]),
        Organization.instantly_campaign_id.isnot(None),
        Organization.email.isnot(None),
    )
    return list(db.execute(stmt).scalars().all())


def run_outcome_sync_job() -> dict[str, Any]:
    """
    For each org in active campaigns, fetch lead status from Instantly;
    update outcome_status; on BOUNCED/UNSUBSCRIBED add to suppression and set SUPPRESSED.
    Returns updated_count, suppressed_count, errors.
    """
    db = SessionLocal()
    updated_count = 0
    suppressed_count = 0
    errors: list[str] = []
    client = InstantlyClient()
    try:
        orgs = get_orgs_in_active_campaigns(db)
        for org in orgs:
            if not org.instantly_campaign_id or not org.email:
                continue
            try:
                status_data = client.get_lead_status(org.instantly_campaign_id, org.email)
                status = (status_data.get("status") or status_data.get("lead_status") or "").upper()
                if not status:
                    continue
                org.outcome_status = status
                if status in ("BOUNCED", "UNSUBSCRIBED"):
                    org.status = "SUPPRESSED"
                    org.suppression_reason = status
                    add_to_suppression_list(
                        db,
                        reason=status,
                        domain=org.domain,
                        email=org.email,
                        organization_id=org.id,
                    )
                    suppressed_count += 1
                elif status == "REPLIED":
                    org.status = "REPLIED"
                updated_count += 1
                db.commit()
            except Exception as e:
                errors.append(f"{org.id}: {str(e)[:150]}")
                db.rollback()
        return {"updated_count": updated_count, "suppressed_count": suppressed_count, "errors": errors[:20]}
    finally:
        db.close()
