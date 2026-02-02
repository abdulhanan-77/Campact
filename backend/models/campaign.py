"""Campaign ORM model: Instantly campaign tracking."""

import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON, Uuid
from sqlalchemy.sql import func

from backend.models.base import Base


class Campaign(Base):
    """Campaigns table: Instantly campaign id, name, segment, status, metrics."""

    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    instantly_campaign_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True, unique=True
    )
    campaign_name: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    segment_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="DRAFT")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    leads_added_count: Mapped[int] = mapped_column(default=0)
    sends_count: Mapped[int] = mapped_column(default=0)
    opens_count: Mapped[int] = mapped_column(default=0)
    replies_count: Mapped[int] = mapped_column(default=0)
    bounces_count: Mapped[int] = mapped_column(default=0)
    unsubscribes_count: Mapped[int] = mapped_column(default=0)
    configuration: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON(), nullable=True
    )
