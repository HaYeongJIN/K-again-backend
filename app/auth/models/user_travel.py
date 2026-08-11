from datetime import date, datetime

from pydantic import BaseModel


class SavedPlaceResponse(BaseModel):
    content_id: str
    created_at: datetime


class VisitedPlaceUpsertRequest(BaseModel):
    visited_at: date | None = None
    note: str | None = None


class VisitedPlaceResponse(BaseModel):
    content_id: str
    visited_at: date
    note: str | None
    updated_at: datetime


class SearchHistoryCreateRequest(BaseModel):
    result_content_ids: list[str]


class SearchHistoryResponse(BaseModel):
    id: int
    result_content_ids: list[str]
    created_at: datetime
