"""Pydantic schemas for organizations API."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class OrganizationBase(BaseModel):
    name: str | None = None
    domain: str | None = None
    city: str | None = None
    state: str | None = None
    status: str | None = None
    org_type: str | None = None
    alignment_decision: str | None = None
    priority_score: float | None = None


class OrganizationCreate(OrganizationBase):
    name: str  # Name is required for creation
    domain: str | None = None
    city: str | None = None
    state: str | None = None


class OrganizationListItem(OrganizationBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrganizationDetail(OrganizationListItem):
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    category: str | None = None
    website_intelligence: dict | None = None
    alignment_evidence: str | None = None
    alignment_score: float | None = None
    personalization_angle: str | None = None
    evidence_snippet: str | None = None
    size_estimation: str | None = None
    event_retreat_signals: dict | None = None
    suppression_reason: str | None = None
    discovery_source: str | None = None
    outcome_status: str | None = None

    class Config:
        from_attributes = True


class OrganizationList(BaseModel):
    items: list[OrganizationListItem]
    total: int
    page: int
    page_size: int
