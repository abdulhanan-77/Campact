"""
Batch qualification job: select ENRICHED orgs, invoke qualification agent per org,
ALIGNED → QUALIFIED and store data; NOT_ALIGNED → SUPPRESSED and add to suppression_list;
UNCLEAR → leave ENRICHED and log. Concurrency limit; config from env only.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.ai.agents.qualification_agent import qualify_organization
from backend.core.database import SessionLocal
from backend.models.organization import Organization
from backend.models.suppression_list import SuppressionList
from backend.services.suppression_service import add_to_suppression_list

logger = logging.getLogger(__name__)

CONCURRENCY_LIMIT = 5
BATCH_SIZE = 100


def get_orgs_for_qualification(db: Session, batch_size: int = BATCH_SIZE) -> list[Organization]:
    """Return organizations with status ENRICHED and non-empty website_intelligence."""
    stmt = (
        select(Organization)
        .where(
            Organization.status == "ENRICHED",
            Organization.website_intelligence.isnot(None),
        )
        .limit(batch_size)
    )
    return list(db.execute(stmt).scalars().all())


def run_qualification_batch(batch_size: int = BATCH_SIZE) -> dict[str, Any]:
    """
    Run qualification for a batch of ENRICHED orgs.
    Returns summary: aligned_count, not_aligned_count, unclear_count, error_count, errors.
    """
    db = SessionLocal()
    aligned_count = 0
    not_aligned_count = 0
    unclear_count = 0
    error_count = 0
    errors: list[str] = []
    try:
        orgs = get_orgs_for_qualification(db, batch_size=batch_size)
        for org in orgs:
            try:
                result = qualify_organization(
                    org_name=org.name or "",
                    domain=org.domain or "",
                    website_intelligence=org.website_intelligence or {},
                )
                if result.alignment_decision == "ALIGNED":
                    org.alignment_decision = result.alignment_decision
                    org.alignment_evidence = result.alignment_evidence
                    org.alignment_score = result.alignment_score
                    org.org_type = result.org_type
                    org.size_estimation = result.size_estimation
                    org.priority_score = result.priority_score
                    org.personalization_angle = result.personalization_angle
                    org.evidence_snippet = result.evidence_snippet
                    org.status = "QUALIFIED"
                    db.commit()
                    aligned_count += 1
                elif result.alignment_decision == "NOT_ALIGNED":
                    org.status = "SUPPRESSED"
                    org.suppression_reason = "NOT_ALIGNED"
                    org.alignment_decision = result.alignment_decision
                    org.alignment_evidence = result.alignment_evidence
                    db.commit()
                    try:
                        add_to_suppression_list(
                            db,
                            reason="NOT_ALIGNED",
                            notes=result.alignment_evidence[:500],
                            domain=org.domain,
                            email=org.email,
                            organization_id=org.id,
                        )
                    except ValueError:
                        logger.debug("Suppression already exists for org %s", org.id)
                    not_aligned_count += 1
                else:
                    unclear_count += 1
                    logger.info("UNCLEAR org_id=%s domain=%s", org.id, org.domain)
            except Exception as e:
                error_count += 1
                errors.append(f"{org.id}: {str(e)[:200]}")
                db.rollback()
                logger.exception("Qualification failed for org %s: %s", org.id, e)
        return {
            "aligned_count": aligned_count,
            "not_aligned_count": not_aligned_count,
            "unclear_count": unclear_count,
            "error_count": error_count,
            "errors": errors[:20],
        }
    finally:
        db.close()
