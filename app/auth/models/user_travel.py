from datetime import date, datetime, timezone
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


CONTENT_ID_PATTERN = re.compile(r"^[0-9]{1,20}$")
CommunitySort = Literal["recent", "popular", "recommended"]


def normalize_content_id(value: str) -> str:
    normalized = value.strip()
    if not CONTENT_ID_PATTERN.fullmatch(normalized):
        raise ValueError("content_id must contain between 1 and 20 digits.")
    return normalized


class SavedPlaceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    content_id: str
    created_at: datetime


class VisitedPlaceUpsertRequest(BaseModel):
    visited_at: date | None = None
    note: str | None = Field(default=None, max_length=1000)

    @field_validator("note")
    @classmethod
    def normalize_note(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class VisitedPlaceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    content_id: str
    visited_at: date
    note: str | None
    updated_at: datetime


class SearchHistoryCreateRequest(BaseModel):
    result_content_ids: list[str] = Field(min_length=1, max_length=10)
    query_text: str | None = Field(default=None, max_length=1000)
    query_kind: Literal["text", "image", "image-and-text"] | None = None

    @field_validator("result_content_ids")
    @classmethod
    def validate_content_ids(cls, values: list[str]) -> list[str]:
        normalized = [normalize_content_id(value) for value in values]
        if len(normalized) != len(set(normalized)):
            raise ValueError("result_content_ids must not contain duplicates.")
        return normalized

    @field_validator("query_text")
    @classmethod
    def normalize_query_text(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class SearchHistoryResponse(BaseModel):
    id: int
    result_content_ids: list[str]
    created_at: datetime
    query_text: str | None = None
    query_kind: Literal["text", "image", "image-and-text"] | None = None


class TravelRouteFields(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title must not be blank.")
        return value

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        return self


class TravelRouteCreateRequest(TravelRouteFields):
    initial_content_id: str | None = None

    @field_validator("initial_content_id")
    @classmethod
    def validate_initial_content_id(cls, value: str | None) -> str | None:
        return normalize_content_id(value) if value is not None else None


class TravelRouteUpdateRequest(TravelRouteFields):
    is_completed: bool = False


class RouteDestinationUpsertRequest(BaseModel):
    note: str | None = Field(default=None, max_length=1000)
    planned_date: date | None = None

    @field_validator("note")
    @classmethod
    def normalize_note(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class TravelRouteReorderRequest(BaseModel):
    content_ids: list[str]

    @field_validator("content_ids")
    @classmethod
    def validate_content_ids(cls, values: list[str]) -> list[str]:
        normalized = [normalize_content_id(value) for value in values]
        if len(normalized) != len(set(normalized)):
            raise ValueError("content_ids must not contain duplicates.")
        return normalized


class RouteDestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    content_id: str
    position: int
    note: str | None
    planned_date: date | None
    created_at: datetime
    updated_at: datetime


class TravelRouteResponse(BaseModel):
    id: int
    title: str
    start_date: date | None
    end_date: date | None
    is_completed: bool
    destination_count: int
    destinations: list[RouteDestinationResponse]
    created_at: datetime
    updated_at: datetime
    record_body: str | None = None
    visibility: Literal["private", "public"] = "private"
    first_published_at: datetime | None = None
    revision: int = 0


class TravelRecordUpdateRequest(BaseModel):
    record_body: str | None = Field(max_length=5000)
    visibility: Literal["private", "public"]
    expected_revision: int = Field(ge=0, strict=True)

    @field_validator("record_body")
    @classmethod
    def normalize_body(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @model_validator(mode="after")
    def validate_public_body(self):
        if self.visibility == "public" and self.record_body is None:
            raise ValueError("A public record requires a body.")
        return self


class PublicAuthor(BaseModel):
    id: int
    nickname: str
    profile_image: str | None


class PublicTravelRecord(BaseModel):
    id: int
    title: str
    record_body: str
    first_published_at: datetime
    updated_at: datetime
    author: PublicAuthor
    content_ids: list[str]
    comment_count: int

    @field_validator("first_published_at", "updated_at")
    @classmethod
    def explicit_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class TravelRecordPage(BaseModel):
    items: list[PublicTravelRecord]
    next_cursor: str | None


class CommentBodyRequest(BaseModel):
    body: str = Field(min_length=1, max_length=1000)

    @field_validator("body")
    @classmethod
    def normalize_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("The comment must not be blank.")
        return value


class CommentCreateRequest(CommentBodyRequest):
    client_request_id: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")


class CommentResponse(BaseModel):
    id: int
    route_id: int
    author: PublicAuthor
    body: str
    created_at: datetime
    updated_at: datetime
    like_count: int
    liked_by_me: bool

    @field_validator("created_at", "updated_at")
    @classmethod
    def explicit_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class CommentPage(BaseModel):
    items: list[CommentResponse]
    next_cursor: str | None


class CommentLikeResponse(BaseModel):
    comment_id: int
    like_count: int
    liked_by_me: bool


class PlaceLikeResponse(BaseModel):
    content_id: str
    like_count: int
    liked_by_me: bool


class PlaceLikesBatchRequest(BaseModel):
    content_ids: list[str] = Field(min_length=1, max_length=100)

    @field_validator("content_ids")
    @classmethod
    def normalize_ids(cls, values: list[str]) -> list[str]:
        values = [normalize_content_id(value) for value in values]
        if len(values) != len(set(values)):
            raise ValueError("Content IDs must be unique.")
        return values
