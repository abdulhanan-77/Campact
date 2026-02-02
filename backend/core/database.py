"""
Database session: uses database_url from config (env only).
No literal connection strings in this file.

Supports two ways to create tables:
- Alembic migrations (recommended for production): reversible, versioned.
- create_all_tables() (build engine): creates all tables from ORM models; use for quick setup / Supabase.
"""

from collections.abc import Generator
import uuid

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from backend.core.config import settings
from backend.models.base import Base

# Use DATABASE_URL from env; MUST be set for Supabase/Postgres
database_url = settings.database_url
if not database_url:
    raise ValueError("DATABASE_URL is not set. Please add it to your .env file to connect to Supabase.")

connect_args = {}
engine = create_engine(database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Florida cities to seed (same list as Alembic 002); used by seed_city_queue_if_empty()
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


def get_db() -> Generator[Session, None, None]:
    """Dependency that yields a DB session; close after request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_all_tables() -> None:
    """
    Create all tables from ORM models (Base.metadata.create_all).
    Use when you want to 'build engine' and get tables without running Alembic
    (e.g. quick Supabase setup). Ensures all models are loaded so they register with Base.
    """
    # Import all models so they register with Base.metadata
    from backend.models import Campaign, CityQueue, Organization, SuppressionList  # noqa: F401
    Base.metadata.create_all(bind=engine)


def seed_city_queue_if_empty(db: Session) -> int:
    """
    If city_queue has no rows, insert Florida cities (same as migration 002).
    Returns number of rows inserted.
    """
    from backend.models.city_queue import CityQueue
    n = db.execute(select(func.count()).select_from(CityQueue)).scalar() or 0
    if n > 0:
        return 0
    for city_name in FLORIDA_CITIES:
        db.add(CityQueue(
            id=uuid.uuid4(),
            city_name=city_name,
            state="FL",
            status="PENDING",
            search_count=0,
            organizations_found=0,
        ))
    db.commit()
    return len(FLORIDA_CITIES)
