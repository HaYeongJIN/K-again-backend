import base64
from datetime import datetime
import json

from sqlalchemy.orm import Session

from app.auth.models.user_travel import (
    CommentPage,
    CommentResponse,
    PublicAuthor,
    PublicTravelRecord,
    TravelRecordPage,
    TravelRecordUpdateRequest,
)
from app.auth.repositories.community_repository import CommunityRepository
from app.auth.services.travel_route_service import TravelRouteService


class InvalidCommunityRequestError(ValueError):
    pass


class CommunityService:
    def __init__(self, db: Session):
        self.repository = CommunityRepository(db)
        self.db = db

    def update_record(self, user_id: int, route_id: int, request: TravelRecordUpdateRequest):
        self.repository.update_record(user_id, route_id, request.record_body, request.visibility, request.expected_revision)
        return TravelRouteService(self.db).get_route(user_id, route_id)

    def my_place_likes(self, user_id: int):
        return self.repository.my_place_likes(user_id)

    def place_likes(self, content_ids: list[str], viewer_id: int | None):
        return self.repository.place_likes(content_ids, viewer_id)

    def set_place_like(self, user_id: int, content_id: str, liked: bool):
        return self.repository.set_place_like(user_id, content_id, liked)

    def records(self, sort: str, cursor: str | None, limit: int) -> TravelRecordPage:
        after = _decode_route_cursor(cursor) if cursor else None
        rows = self.repository.public_routes(sort, after, limit + 1)
        selected = rows[:limit]
        next_cursor = None
        if len(rows) > limit:
            last = selected[-1]
            next_cursor = _encode({"published_at": last.first_published_at.isoformat(), "id": last.id})
        return TravelRecordPage(items=self._public_records(selected), next_cursor=next_cursor)

    def record(self, route_id: int) -> PublicTravelRecord:
        return self._public_records([self.repository.public_route(route_id)])[0]

    def comments(self, route_id: int, viewer_id: int | None, cursor: str | None, limit: int) -> CommentPage:
        after = _decode_comment_cursor(cursor, route_id) if cursor else 0
        rows = self.repository.comments(route_id, after, limit + 1)
        selected = rows[:limit]
        next_cursor = _encode({"route_id": route_id, "id": selected[-1].id}) if len(rows) > limit else None
        return CommentPage(items=self._comments(selected, viewer_id), next_cursor=next_cursor)

    def create_comment(self, user_id: int, route_id: int, body: str, request_id: str) -> CommentResponse:
        return self._comments([self.repository.create_comment(user_id, route_id, body, request_id)], user_id)[0]

    def edit_comment(self, user_id: int, route_id: int, comment_id: int, body: str) -> CommentResponse:
        return self._comments([self.repository.edit_comment(user_id, route_id, comment_id, body)], user_id)[0]

    def delete_comment(self, user_id: int, route_id: int, comment_id: int) -> None:
        self.repository.delete_comment(user_id, route_id, comment_id)

    def set_comment_like(self, user_id: int, route_id: int, comment_id: int, liked: bool):
        return self.repository.set_comment_like(user_id, route_id, comment_id, liked)

    def _public_records(self, routes) -> list[PublicTravelRecord]:
        authors, destinations, counts = self.repository.route_related(routes)
        return [PublicTravelRecord(
            id=route.id, title=route.title, record_body=route.record_body or "",
            first_published_at=route.first_published_at, updated_at=route.updated_at,
            author=_author(authors[route.user_id]), content_ids=destinations[route.id],
            comment_count=counts.get(route.id, 0),
        ) for route in routes]

    def _comments(self, comments, viewer_id: int | None) -> list[CommentResponse]:
        authors, counts, liked = self.repository.comment_related(comments, viewer_id)
        return [CommentResponse(
            id=comment.id, route_id=comment.travel_route_id,
            author=_author(authors[comment.user_id]), body=comment.body or "",
            created_at=comment.created_at, updated_at=comment.updated_at,
            like_count=counts.get(comment.id, 0), liked_by_me=comment.id in liked,
        ) for comment in comments]


def _author(user) -> PublicAuthor:
    return PublicAuthor(id=user.id, nickname=user.nickname, profile_image=user.profile_image)


def _encode(value: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode()).decode().rstrip("=")


def _decode(value: str) -> dict:
    try:
        if len(value) > 1024:
            raise ValueError()
        raw = base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_")
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError()
        return result
    except (ValueError, TypeError, UnicodeError, json.JSONDecodeError) as error:
        raise InvalidCommunityRequestError("The cursor is invalid.") from error


def _decode_route_cursor(value: str) -> tuple[datetime, int]:
    data = _decode(value)
    try:
        published_at, route_id = datetime.fromisoformat(data["published_at"]), int(data["id"])
        if published_at.tzinfo is not None or route_id < 1:
            raise ValueError()
        return published_at, route_id
    except (KeyError, TypeError, ValueError) as error:
        raise InvalidCommunityRequestError("The cursor is invalid for this feed.") from error


def _decode_comment_cursor(value: str, route_id: int) -> int:
    data = _decode(value)
    try:
        if int(data["route_id"]) != route_id:
            raise ValueError()
        comment_id = int(data["id"])
        if comment_id < 1:
            raise ValueError()
        return comment_id
    except (KeyError, TypeError, ValueError) as error:
        raise InvalidCommunityRequestError("The comment cursor is invalid.") from error
