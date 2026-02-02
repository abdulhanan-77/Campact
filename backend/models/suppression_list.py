"""Suppression list ORM model: domains/emails to never contact."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid
from sqlalchemy.sql import func

from backend.models.base import Base


class SuppressionList(Base):
    """Suppression list: BOUNCED, UNSUBSCRIBED, NOT_ALIGNED, MANUAL_SUPPRESSION, etc."""

    __tablename__ = "suppression_list"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    domain: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), nullable=True
    )
    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    suppressed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    suppressed_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("domain", name="uq_suppression_list_domain"),
        UniqueConstraint("email", name="uq_suppression_list_email"),
    )
