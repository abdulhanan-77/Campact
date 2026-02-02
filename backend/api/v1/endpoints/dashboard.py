"""Dashboard API: pipeline stats. Thin endpoint; logic in service."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas.dashboard import PipelineStats
from backend.services import dashboard_service

router = APIRouter()


@router.get("/pipeline-stats", response_model=PipelineStats, summary="Get pipeline statistics")
def get_pipeline_stats(db: Session = Depends(get_db)) -> PipelineStats:
    """Return organization counts by status and city queue summary."""
    data = dashboard_service.get_pipeline_stats(db)
    return PipelineStats(**data)
