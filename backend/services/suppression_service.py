"""Suppression service: check and add to suppression list."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.organization import Organization
from backend.models.suppression_list import SuppressionList


def check_suppression(db: Session, domain: str | None = None, email: str | None = None) -> bool:
    """Return True if domain or email is suppressed."""
    if domain:
        stmt = select(SuppressionList).where(SuppressionList.domain == domain)
        if db.execute(stmt).scalar_one_or_none():
            return True
    if email:
        stmt = select(SuppressionList).where(SuppressionList.email == email)
        if db.execute(stmt).scalar_one_or_none():
            return True
    return False


def add_to_suppression_list(
    db: Session,
    reason: str,
    notes: str = "",
    domain: str | None = None,
    email: str | None = None,
    organization_id: UUID | None = None,
    suppressed_by: str | None = None,
) -> SuppressionList:
    """Add domain/email to suppression list; update org status if org_id given."""
    if organization_id:
        org = db.execute(select(Organization).where(Organization.id == organization_id)).scalar_one_or_none()
        if org:
            domain = domain or org.domain
            email = email or org.email
            org.status = "SUPPRESSED"
            org.suppression_reason = reason
    if check_suppression(db, domain=domain, email=email):
        raise ValueError("Domain or email already suppressed")
    entry = SuppressionList(
        domain=domain,
        email=email,
        organization_id=organization_id,
        reason=reason,
        notes=notes,
        suppressed_by=suppressed_by,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
