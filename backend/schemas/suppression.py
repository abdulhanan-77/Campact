"""Pydantic schemas for suppression API."""

from uuid import UUID

from pydantic import BaseModel


class ManualSuppressionRequest(BaseModel):
    org_id: UUID | None = None
    domain: str | None = None
    email: str | None = None
    reason: str = "MANUAL_SUPPRESSION"
    notes: str = ""


class ManualSuppressionResponse(BaseModel):
    success: bool
    message: str
