"""
Lead assignment job: get QUALIFIED orgs; check suppression; map to Instantly lead;
add to campaign; update org ADDED_TO_CAMPAIGN and instantly_campaign_id.
Uses config from env only.
"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.integrations.instantly_client import InstantlyClient
from backend.jobs.campaigns.campaign_builder import get_or_create_campaign_for_segment
from backend.models.organization import Organization
from backend.services.suppression_service import check_suppression

logger = logging.getLogger(__name__)

LIMIT = 100


def _segment_from_priority_score(priority_score: float | None) -> str:
    """Map priority_score to segment: HOT (80-100), WARM (60-79), COLD (0-59)."""
    if priority_score is None:
        return "COLD"
    if priority_score >= 80:
        return "HOT"
    if priority_score >= 60:
        return "WARM"
    return "COLD"


def _map_org_to_lead(org: Organization) -> dict[str, Any]:
    """Map organization to Instantly lead format: email, first_name, company_name, custom fields."""
    first_name = "Pastor"
    if org.name:
        parts = (org.name or "").strip().split()
        if parts:
            first_name = parts[0][:50]
    return {
        "email": org.email or f"contact@{org.domain}" if org.domain else "",
        "first_name": first_name,
        "last_name": "",
        "company_name": (org.name or "")[:255],
        "personalization_angle": (org.personalization_angle or "")[:500],
        "website": org.domain or "",
    }


def get_qualified_orgs_for_campaign(db: Session, limit: int = LIMIT) -> list[Organization]:
    """Return organizations with status QUALIFIED, not already in campaign, with email or domain."""
    stmt = (
        select(Organization)
        .where(
            Organization.status == "QUALIFIED",
            Organization.instantly_campaign_id.is_(None),
        )
        .limit(limit)
    )
    return list(db.execute(stmt).scalars().all())


def run_lead_assignment_job(limit: int = LIMIT) -> dict[str, Any]:
    """
    Get QUALIFIED orgs; for each: check suppression; determine segment; get/create campaign;
    add lead to Instantly; update org ADDED_TO_CAMPAIGN and instantly_campaign_id.
    Returns added_count, skipped_suppression, errors.
    """
    db = SessionLocal()
    added_count = 0
    skipped_suppression = 0
    errors: list[str] = []
    try:
        orgs = get_qualified_orgs_for_campaign(db, limit=limit)
        client = InstantlyClient()
        for org in orgs:
            if check_suppression(db, domain=org.domain, email=org.email):
                skipped_suppression += 1
                continue
            lead = _map_org_to_lead(org)
            if not lead.get("email"):
                continue
            segment = _segment_from_priority_score(org.priority_score)
            try:
                campaign = get_or_create_campaign_for_segment(db, segment)
                if not campaign or not campaign.instantly_campaign_id:
                    errors.append(f"no campaign for segment {segment}")
                    continue
                client.add_leads_to_campaign(campaign.instantly_campaign_id, [lead])
                org.status = "ADDED_TO_CAMPAIGN"
                org.instantly_campaign_id = campaign.instantly_campaign_id
                campaign.leads_added_count = (campaign.leads_added_count or 0) + 1
                db.commit()
                added_count += 1
            except Exception as e:
                errors.append(f"{org.id}: {str(e)[:150]}")
                db.rollback()
        return {"added_count": added_count, "skipped_suppression": skipped_suppression, "errors": errors[:20]}
    finally:
        db.close()
