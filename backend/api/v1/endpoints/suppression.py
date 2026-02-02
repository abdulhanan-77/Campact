"""Manual suppression API: thin endpoint, logic in service."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas.suppression import ManualSuppressionRequest, ManualSuppressionResponse
from backend.services import suppression_service

router = APIRouter()


@router.post("/manual", response_model=ManualSuppressionResponse, summary="Manually suppress domain/org")
def manual_suppression(
    body: ManualSuppressionRequest,
    db: Session = Depends(get_db),
) -> ManualSuppressionResponse:
    """Add domain or org to suppression list; thin endpoint, service does the work."""
    if not body.org_id and not body.domain and not body.email:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one of org_id, domain, or email",
        )
    try:
        suppression_service.add_to_suppression_list(
            db,
            reason=body.reason,
            notes=body.notes,
            domain=body.domain,
            email=body.email,
            organization_id=body.org_id,
        )
        return ManualSuppressionResponse(success=True, message="Suppression added")
    except Exception as e:
        raise HTTPException(status_code=409, detail=str(e))
