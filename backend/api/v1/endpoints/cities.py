"""Cities / Geo-Queue API: thin endpoints, logic in services."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas.city_queue import CityQueueList
from backend.services import city_queue_service

router = APIRouter()


@router.get("/queue", response_model=CityQueueList, summary="Get city queue for Geo-Queue dashboard")
def get_city_queue(
    db: Session = Depends(get_db),
    search: str | None = Query(None, description="Search by city name"),
    status: str | None = Query(None, description="Filter by status (PENDING, COMPLETED, etc.)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> CityQueueList:
    """Return city queue list (city_name, status, last_searched_at, organizations_found)."""
    return city_queue_service.get_city_queue_list(
        db, search=search, status=status, page=page, page_size=page_size
    )
