"""Seed Florida cities into city_queue.

Revision ID: 002
Revises: 001
Create Date: Seed data

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

FLORIDA_CITIES = [
    "Jacksonville", "Miami", "Tampa", "Orlando", "St. Petersburg",
    "Hialeah", "Tallahassee", "Fort Lauderdale", "Port St. Lucie", "Cape Coral",
    "Pembroke Pines", "Hollywood", "Gainesville", "Miramar", "Coral Springs",
    "Miami Gardens", "Clearwater", "Palm Bay", "Pompano Beach", "West Palm Beach",
    "Lakeland", "Davie", "Miami Beach", "Sunrise", "Boca Raton",
    "Deltona", "Plantation", "Fort Myers", "Deerfield Beach", "Melbourne",
    "Largo", "Palm Coast", "Delray Beach", "Wesley Chapel", "North Port",
    "Sanford", "Port Orange", "Margate", "Oakland Park", "Fort Pierce",
    "Kissimmee", "Coconut Creek", "Stuart", "Tamarac", "Pensacola",
    "Bradenton", "Palm Beach Gardens", "Pinellas Park", "Coral Gables", "Doral",
    "Bonita Springs", "Apopka", "Titusville", "North Miami", "Wellington",
]


def upgrade() -> None:
    import uuid
    conn = op.get_bind()
    for city in FLORIDA_CITIES:
        conn.execute(
            sa.text(
                "INSERT INTO city_queue (id, city_name, state, status, search_count, organizations_found) "
                "VALUES (:id, :city_name, 'FL', 'PENDING', 0, 0)"
            ),
            {"id": str(uuid.uuid4()), "city_name": city},
        )


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("DELETE FROM city_queue WHERE state = 'FL'"))
