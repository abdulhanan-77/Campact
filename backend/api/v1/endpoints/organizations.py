"""Organizations API: thin endpoints, server-side filter/pagination."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas.organization import OrganizationDetail, OrganizationList, OrganizationListItem
import backend.schemas.organization
from backend.services import organization_service

router = APIRouter()


@router.get("", response_model=OrganizationList, summary="List organizations with filter and pagination")
def list_organizations(
    db: Session = Depends(get_db),
    search: str | None = Query(None),
    status: str | None = Query(None),
    alignment_decision: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
) -> OrganizationList:
    """List organizations; server-side sort/filter."""
    return organization_service.get_organizations(
        db, search=search, status=status, alignment_decision=alignment_decision, page=page, page_size=page_size
    )


@router.get("/{org_id}", response_model=OrganizationDetail, summary="Get organization by id")
def get_organization(org_id: UUID, db: Session = Depends(get_db)) -> OrganizationDetail:
    """Return single organization including website_intelligence and AI evidence."""
    org = organization_service.get_organization_by_id(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.post("", response_model=OrganizationListItem, summary="Create new organization manually")
def create_organization(
    org_in: backend.schemas.organization.OrganizationCreate,
    db: Session = Depends(get_db)
) -> OrganizationListItem:
    """Create a new organization."""
    return organization_service.create_organization(db, org_in)


@router.delete("/{org_id}", summary="Delete organization")
def delete_organization(org_id: UUID, db: Session = Depends(get_db)):
    """Delete organization by ID."""
    success = organization_service.delete_organization(db, org_id)
    if not success:
        raise HTTPException(status_code=404, detail="Organization not found")
    return {"status": "deleted"}
