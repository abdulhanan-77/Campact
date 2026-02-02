"""API v1 router: include all endpoint modules."""

from fastapi import APIRouter

from backend.api.v1.endpoints import cities, dashboard, organizations, suppression, jobs

api_router = APIRouter()
api_router.include_router(cities.router, prefix="/cities", tags=["cities"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(suppression.router, prefix="/suppression", tags=["suppression"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
