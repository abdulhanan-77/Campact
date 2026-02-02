"""Pydantic schemas for city queue API."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CityQueueItem(BaseModel):
    id: UUID
    city_name: str
    state: str
    status: str
    last_searched_at: datetime | None
    search_count: int
    organizations_found: int
    created_at: datetime

    class Config:
        from_attributes = True


class CityQueueList(BaseModel):
    items: list[CityQueueItem]
    total: int
