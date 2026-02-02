"""
Campaign builder: idempotent check for segment campaign; create from template if missing;
store campaign_id in campaigns table. Naming: [Segment]_[MonthYear]_[Template].
Config from env only.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.integrations.instantly_client import InstantlyClient
from backend.models.campaign import Campaign
from backend.services.template_manager import load_template, list_templates


def build_campaign_name(segment: str, template_name: str) -> str:
    """Build campaign name: Segment_MonthYear_Template (e.g. HOT_202502_default)."""
    now = datetime.utcnow()
    month_year = now.strftime("%Y%m")
    return f"{segment}_{month_year}_{template_name}"


def get_or_create_campaign_for_segment(
    db: Session,
    segment: str,
    template_name: str = "default",
) -> Campaign:
    """
    Idempotent: return existing campaign for segment if one exists this month;
    otherwise create in Instantly from template and store in campaigns table.
    """
    now = datetime.utcnow()
    month_year = now.strftime("%Y%m")
    name_pattern = f"{segment}_{month_year}_"
    stmt = select(Campaign).where(
        Campaign.segment_type == segment,
        Campaign.campaign_name.isnot(None),
        Campaign.campaign_name.like(f"%{month_year}%"),
    ).limit(1)
    existing = db.execute(stmt).scalar_one_or_none()
    if existing and existing.instantly_campaign_id:
        return existing

    template = load_template(template_name)
    campaign_name = build_campaign_name(segment, template_name)
    client = InstantlyClient()
    try:
        created = client.create_campaign(name=campaign_name)
        instantly_id = created.get("id") or created.get("campaign_id") or str(created.get("campaignId", ""))
        if not instantly_id:
            instantly_id = campaign_name
        campaign = Campaign(
            instantly_campaign_id=instantly_id,
            campaign_name=campaign_name,
            segment_type=segment,
            status="DRAFT",
            configuration=template,
        )
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        return campaign
    except Exception as e:
        db.rollback()
        raise RuntimeError(f"Campaign create failed: {e}") from e


def get_campaign_for_segment(db: Session, segment: str) -> Campaign | None:
    """Return existing campaign for segment (this month) or None."""
    now = datetime.utcnow()
    month_year = now.strftime("%Y%m")
    stmt = select(Campaign).where(
        Campaign.segment_type == segment,
        Campaign.campaign_name.like(f"%{month_year}%"),
    ).limit(1)
    return db.execute(stmt).scalar_one_or_none()
