"""Dashboard service: pipeline stats (counts by status, city queue summary)."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models.city_queue import CityQueue
from backend.models.organization import Organization


def get_pipeline_stats(db: Session) -> dict:
    """
    Return pipeline statistics: organization counts by status and city queue counts.
    Thin aggregation; no credentials.
    """
    org_counts = (
        db.execute(
            select(Organization.status, func.count(Organization.id))
            .group_by(Organization.status)
        )
    ).all()
    by_status = {row[0]: row[1] for row in org_counts}
    total = sum(by_status.values())

    city_statuses = (
        db.execute(
            select(CityQueue.status, func.count(CityQueue.id)).group_by(CityQueue.status)
        )
    ).all()
    city_by_status = {row[0]: row[1] for row in city_statuses}
    return {
        "total_organizations": total,
        "by_status": by_status,
        "city_queue_pending": city_by_status.get("PENDING", 0),
        "city_queue_in_progress": city_by_status.get("IN_PROGRESS", 0),
        "city_queue_completed": city_by_status.get("COMPLETED", 0),
        "city_queue_failed": city_by_status.get("FAILED", 0),
    }
