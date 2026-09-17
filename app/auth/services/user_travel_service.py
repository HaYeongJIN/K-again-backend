from datetime import date
import json

from sqlalchemy.orm import Session

from app.auth.entities.user_travel import SearchHistory, SavedPlace, VisitedPlace
from app.auth.models.user_travel import (
    SavedPlaceResponse,
    SearchHistoryResponse,
    VisitedPlaceResponse,
)
from app.auth.repositories.user_travel_repository import UserTravelRepository


class UserTravelService:
    def __init__(self, db: Session):
        self.repository = UserTravelRepository(db)

    def list_saved_places(self, user_id: int) -> list[SavedPlaceResponse]:
        return [self._saved_response(place) for place in self.repository.list_saved_places(user_id)]

    def save_place(self, user_id: int, content_id: str) -> SavedPlaceResponse:
        return self._saved_response(
            self.repository.save_place(user_id, self._validated_content_id(content_id))
        )

    def delete_saved_place(self, user_id: int, content_id: str) -> bool:
        return self.repository.delete_saved_place(user_id, self._validated_content_id(content_id))

    def list_visited_places(self, user_id: int) -> list[VisitedPlaceResponse]:
        return [
            self._visited_response(place)
            for place in self.repository.list_visited_places(user_id)
        ]

    def upsert_visited_place(
        self,
        user_id: int,
        content_id: str,
        visited_at: date | None,
        note: str | None,
    ) -> VisitedPlaceResponse:
        normalized_note = note.strip() if note is not None else None
        if normalized_note == "":
            normalized_note = None
        if normalized_note is not None and len(normalized_note) > 500:
            raise ValueError("Visit note must not exceed 500 characters.")
        place = self.repository.upsert_visited_place(
            user_id=user_id,
            content_id=self._validated_content_id(content_id),
            visited_at=visited_at or date.today(),
            note=normalized_note,
        )
        return self._visited_response(place)

    def delete_visited_place(self, user_id: int, content_id: str) -> bool:
        return self.repository.delete_visited_place(user_id, self._validated_content_id(content_id))

    def list_search_histories(self, user_id: int) -> list[SearchHistoryResponse]:
        return [
            self._history_response(history)
            for history in self.repository.list_search_histories(user_id)
        ]

    def create_search_history(
        self,
        user_id: int,
        result_content_ids: list[str],
        query_text: str | None = None,
        query_kind: str | None = None,
    ) -> SearchHistoryResponse:
        normalized_ids = [self._validated_content_id(content_id) for content_id in result_content_ids]
        if not normalized_ids:
            raise ValueError("Search history must contain at least one result content ID.")
        if len(normalized_ids) > 10:
            raise ValueError("Search history supports at most 10 result content IDs.")
        if len(set(normalized_ids)) != len(normalized_ids):
            raise ValueError("Search history result content IDs must be unique.")
        return self._history_response(
            self.repository.create_search_history(
                user_id,
                normalized_ids,
                query_text,
                query_kind,
            )
        )

    def delete_search_histories(self, user_id: int) -> None:
        self.repository.delete_search_histories(user_id)

    @staticmethod
    def _validated_content_id(content_id: str) -> str:
        normalized_id = content_id.strip()
        if not normalized_id or len(normalized_id) > 32:
            raise ValueError("Content ID must be between 1 and 32 characters.")
        return normalized_id

    @staticmethod
    def _saved_response(place: SavedPlace) -> SavedPlaceResponse:
        return SavedPlaceResponse(content_id=place.content_id, created_at=place.created_at)

    @staticmethod
    def _visited_response(place: VisitedPlace) -> VisitedPlaceResponse:
        return VisitedPlaceResponse(
            content_id=place.content_id,
            visited_at=place.visited_at,
            note=place.note,
            updated_at=place.updated_at,
        )

    @staticmethod
    def _history_response(history: SearchHistory) -> SearchHistoryResponse:
        return SearchHistoryResponse(
            id=history.id,
            result_content_ids=json.loads(history.result_content_ids_json),
            created_at=history.created_at,
            query_text=history.query_text,
            query_kind=history.query_kind,
        )
