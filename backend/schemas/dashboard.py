"""Pydantic schemas for dashboard / pipeline-stats API."""

from pydantic import BaseModel


class PipelineStats(BaseModel):
    """Pipeline statistics: organization counts by status and city queue summary."""

    total_organizations: int = 0
    by_status: dict[str, int] = {}
    city_queue_pending: int = 0
    city_queue_in_progress: int = 0
    city_queue_completed: int = 0
    city_queue_failed: int = 0
