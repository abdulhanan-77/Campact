"""City queue service: query city queue for dashboard."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models.city_queue import CityQueue
from backend.schemas.city_queue import CityQueueItem, CityQueueList



def get_city_queue_list(
    db: Session,
    search: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = 50
) -> CityQueueList:
    """Return city queue items with filter and pagination."""
    stmt = select(CityQueue)

    if search:
        stmt = stmt.where(CityQueue.city_name.ilike(f"%{search}%"))
    if status:
        stmt = stmt.where(CityQueue.status == status)

    # Count total matching
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar() or 0

    # Apply pagination and order
    stmt = stmt.order_by(CityQueue.city_name)
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)

    rows = db.execute(stmt).scalars().all()
    
    items = [
        CityQueueItem(
            id=r.id,
            city_name=r.city_name,
            state=r.state,
            status=r.status,
            last_searched_at=r.last_searched_at,
            search_count=r.search_count,
            organizations_found=r.organizations_found,
            created_at=r.created_at,
        )
        for r in rows
    ]
    return CityQueueList(items=items, total=total)
