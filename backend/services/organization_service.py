"""Organization service: list, get by id, search with server-side filter/pagination."""

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.models.organization import Organization
import uuid
from backend.schemas.organization import OrganizationDetail, OrganizationList, OrganizationListItem, OrganizationCreate


def create_organization(db: Session, org_in: OrganizationCreate) -> Organization:
    """Create new organization."""
    db_obj = Organization(
        id=uuid.uuid4(),
        status="DISCOVERED",  # Default status
        discovery_source="manual",
        **org_in.dict()
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_organization(db: Session, org_id: UUID) -> bool:
    """Delete organization by id."""
    stmt = select(Organization).where(Organization.id == org_id)
    row = db.execute(stmt).scalar_one_or_none()
    if row:
        db.delete(row)
        db.commit()
        return True
    return False


def get_organizations(
    db: Session,
    search: str | None = None,
    status: str | None = None,
    alignment_decision: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> OrganizationList:
    """List organizations with server-side filter and pagination."""
    stmt = select(Organization)
    count_stmt = select(func.count()).select_from(Organization)
    if search:
        q = f"%{search}%"
        stmt = stmt.where(
            or_(
                Organization.name.ilike(q),
                Organization.domain.ilike(q),
                Organization.city.ilike(q),
            )
        )
        count_stmt = count_stmt.where(
            or_(
                Organization.name.ilike(q),
                Organization.domain.ilike(q),
                Organization.city.ilike(q),
            )
        )
    if status:
        stmt = stmt.where(Organization.status == status)
        count_stmt = count_stmt.where(Organization.status == status)
    if alignment_decision:
        stmt = stmt.where(Organization.alignment_decision == alignment_decision)
        count_stmt = count_stmt.where(Organization.alignment_decision == alignment_decision)
    total = db.execute(count_stmt).scalar() or 0
    stmt = stmt.order_by(Organization.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    rows = db.execute(stmt).scalars().all()
    items = [
        OrganizationListItem(
            id=r.id,
            name=r.name,
            domain=r.domain,
            city=r.city,
            state=r.state,
            status=r.status,
            org_type=r.org_type,
            alignment_decision=r.alignment_decision,
            priority_score=r.priority_score,
            created_at=r.created_at,
            updated_at=r.updated_at,
        )
        for r in rows
    ]
    return OrganizationList(items=items, total=total, page=page, page_size=page_size)


def get_organization_by_id(db: Session, org_id: UUID) -> OrganizationDetail | None:
    """Get single organization by id including website_intelligence and AI evidence."""
    stmt = select(Organization).where(Organization.id == org_id)
    row = db.execute(stmt).scalar_one_or_none()
    if not row:
        return None
    return OrganizationDetail(
        id=row.id,
        name=row.name,
        domain=row.domain,
        city=row.city,
        state=row.state,
        status=row.status,
        org_type=row.org_type,
        alignment_decision=row.alignment_decision,
        priority_score=row.priority_score,
        created_at=row.created_at,
        updated_at=row.updated_at,
        address=row.address,
        phone=row.phone,
        email=row.email,
        category=row.category,
        website_intelligence=row.website_intelligence,
        alignment_evidence=row.alignment_evidence,
        alignment_score=row.alignment_score,
        personalization_angle=row.personalization_angle,
        evidence_snippet=row.evidence_snippet,
        size_estimation=row.size_estimation,
        event_retreat_signals=row.event_retreat_signals,
        suppression_reason=row.suppression_reason,
        discovery_source=row.discovery_source,
        outcome_status=row.outcome_status,
    )
