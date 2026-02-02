"""Organization ORM model: lead data and state machine status."""

import uuid
from datetime import datetime
from typing import Any, Optional

from enum import Enum as PyEnum

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON, Uuid
from sqlalchemy.sql import func

from backend.models.base import Base


class OrgStatusEnum(str, PyEnum):
    DISCOVERED = "DISCOVERED"
    ENRICHED = "ENRICHED"
    QUALIFIED = "QUALIFIED"
    READY_FOR_CAMPAIGN = "READY_FOR_CAMPAIGN"
    ADDED_TO_CAMPAIGN = "ADDED_TO_CAMPAIGN"
    SUPPRESSED = "SUPPRESSED"
    SENT = "SENT"
    REPLIED = "REPLIED"
    BOUNCED = "BOUNCED"
    UNSUBSCRIBED = "UNSUBSCRIBED"


class AlignmentDecisionEnum(str, PyEnum):
    ALIGNED = "ALIGNED"
    NOT_ALIGNED = "NOT_ALIGNED"
    UNCLEAR = "UNCLEAR"


class OrgTypeEnum(str, PyEnum):
    CHURCH = "CHURCH"
    SCHOOL = "SCHOOL"
    FELLOWSHIP = "FELLOWSHIP"
    ACADEMY = "ACADEMY"
    MINISTRY = "MINISTRY"


class SizeEstimationEnum(str, PyEnum):
    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"
    MEGA = "MEGA"


class Organization(Base):
    """Organizations table: lead data and pipeline status."""

    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    name: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    domain: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, index=True)
    normalized_domain: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, index=True
    )
    city: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    website_intelligence: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON(), nullable=True
    )
    alignment_decision: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, index=True
    )
    alignment_evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    alignment_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    priority_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    personalization_angle: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_snippet: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    org_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    size_estimation: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    event_retreat_signals: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON(), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(50), nullable=False, default="DISCOVERED", index=True
    )
    suppression_reason: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    instantly_campaign_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    instantly_contact_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    outcome_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    discovery_source: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    dedupe_key: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, unique=True, index=True
    )

    __table_args__ = (
        Index("ix_organizations_created_at", "created_at"),
    )
