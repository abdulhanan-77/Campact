"""Create organizations, suppression_list, city_queue, campaigns.

Revision ID: 001
Revises:
Create Date: Initial schema

Supports both SQLite (JSON, String(36) for UUIDs) and PostgreSQL (JSONB, UUID).
"""
from typing import Any, Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _uuid_type() -> Any:
    """UUID column type: native UUID on PostgreSQL, String(36) on SQLite."""
    if op.get_bind().dialect.name == "postgresql":
        return postgresql.UUID(as_uuid=True)
    return sa.String(36)


def _json_type() -> Any:
    """JSON column type: JSONB on PostgreSQL, JSON on SQLite."""
    if op.get_bind().dialect.name == "postgresql":
        return postgresql.JSONB()
    return sa.JSON()


def upgrade() -> None:
    uuid_col = _uuid_type()
    json_col = _json_type()

    op.create_table(
        "organizations",
        sa.Column("id", uuid_col, primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("name", sa.String(500), nullable=True),
        sa.Column("domain", sa.String(500), nullable=True),
        sa.Column("normalized_domain", sa.String(500), nullable=True),
        sa.Column("city", sa.String(255), nullable=True),
        sa.Column("state", sa.String(100), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("phone", sa.String(100), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("category", sa.String(255), nullable=True),
        sa.Column("website_intelligence", json_col, nullable=True),
        sa.Column("alignment_decision", sa.String(50), nullable=True),
        sa.Column("alignment_evidence", sa.Text(), nullable=True),
        sa.Column("alignment_score", sa.Float(), nullable=True),
        sa.Column("priority_score", sa.Float(), nullable=True),
        sa.Column("personalization_angle", sa.Text(), nullable=True),
        sa.Column("evidence_snippet", sa.Text(), nullable=True),
        sa.Column("org_type", sa.String(50), nullable=True),
        sa.Column("size_estimation", sa.String(50), nullable=True),
        sa.Column("event_retreat_signals", json_col, nullable=True),
        sa.Column("status", sa.String(50), nullable=False, server_default="DISCOVERED"),
        sa.Column("suppression_reason", sa.String(100), nullable=True),
        sa.Column("instantly_campaign_id", sa.String(255), nullable=True),
        sa.Column("instantly_contact_id", sa.String(255), nullable=True),
        sa.Column("outcome_status", sa.String(100), nullable=True),
        sa.Column("discovery_source", sa.String(255), nullable=True),
        sa.Column("dedupe_key", sa.String(500), nullable=True),
    )
    op.create_index("ix_organizations_domain", "organizations", ["domain"])
    op.create_index("ix_organizations_normalized_domain", "organizations", ["normalized_domain"])
    op.create_index("ix_organizations_city", "organizations", ["city"])
    op.create_index("ix_organizations_status", "organizations", ["status"])
    op.create_index("ix_organizations_alignment_decision", "organizations", ["alignment_decision"])
    op.create_index("ix_organizations_created_at", "organizations", ["created_at"])
    op.create_index("ix_organizations_dedupe_key", "organizations", ["dedupe_key"], unique=True)

    op.create_table(
        "suppression_list",
        sa.Column("id", uuid_col, primary_key=True),
        sa.Column("domain", sa.String(500), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("organization_id", uuid_col, nullable=True),
        sa.Column("reason", sa.String(50), nullable=False),
        sa.Column("suppressed_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("suppressed_by", sa.String(255), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_suppression_list_domain", "suppression_list", ["domain"], unique=True)
    op.create_index("ix_suppression_list_email", "suppression_list", ["email"], unique=True)

    op.create_table(
        "city_queue",
        sa.Column("id", uuid_col, primary_key=True),
        sa.Column("city_name", sa.String(255), nullable=False),
        sa.Column("state", sa.String(10), nullable=False, server_default="FL"),
        sa.Column("status", sa.String(50), nullable=False, server_default="PENDING"),
        sa.Column("last_searched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("search_count", sa.Integer(), server_default="0"),
        sa.Column("organizations_found", sa.Integer(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.UniqueConstraint("city_name", "state", name="uq_city_queue_city_state"),
    )
    op.create_index("ix_city_queue_status", "city_queue", ["status"])

    op.create_table(
        "campaigns",
        sa.Column("id", uuid_col, primary_key=True),
        sa.Column("instantly_campaign_id", sa.String(255), nullable=True),
        sa.Column("campaign_name", sa.String(500), nullable=True),
        sa.Column("segment_type", sa.String(100), nullable=True),
        sa.Column("status", sa.String(50), nullable=False, server_default="DRAFT"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("leads_added_count", sa.Integer(), server_default="0"),
        sa.Column("sends_count", sa.Integer(), server_default="0"),
        sa.Column("opens_count", sa.Integer(), server_default="0"),
        sa.Column("replies_count", sa.Integer(), server_default="0"),
        sa.Column("bounces_count", sa.Integer(), server_default="0"),
        sa.Column("unsubscribes_count", sa.Integer(), server_default="0"),
        sa.Column("configuration", json_col, nullable=True),
    )
    op.create_index("ix_campaigns_instantly_campaign_id", "campaigns", ["instantly_campaign_id"], unique=True)


def downgrade() -> None:
    op.drop_table("campaigns")
    op.drop_table("city_queue")
    op.drop_table("suppression_list")
    op.drop_table("organizations")
