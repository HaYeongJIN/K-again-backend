from datetime import date
import json

from sqlalchemy.orm import Session

from app.auth.entities.user_travel import SearchHistory, SavedPlace, VisitedPlace


class UserTravelRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_saved_places(self, user_id: int) -> list[SavedPlace]:
        return (
            self.db.query(SavedPlace)
            .filter(SavedPlace.user_id == user_id)
            .order_by(SavedPlace.created_at.desc())
            .all()
        )

    def save_place(self, user_id: int, content_id: str) -> SavedPlace:
        place = (
            self.db.query(SavedPlace)
            .filter(
                SavedPlace.user_id == user_id,
                SavedPlace.content_id == content_id,
            )
            .first()
        )
        if place is None:
            place = SavedPlace(user_id=user_id, content_id=content_id)
            self.db.add(place)
            self.db.commit()
            self.db.refresh(place)
        return place

    def delete_saved_place(self, user_id: int, content_id: str) -> bool:
        place = (
            self.db.query(SavedPlace)
            .filter(
                SavedPlace.user_id == user_id,
                SavedPlace.content_id == content_id,
            )
            .first()
        )
        if place is None:
            return False
        self.db.delete(place)
        self.db.commit()
        return True

    def list_visited_places(self, user_id: int) -> list[VisitedPlace]:
        return (
            self.db.query(VisitedPlace)
            .filter(VisitedPlace.user_id == user_id)
            .order_by(VisitedPlace.visited_at.desc(), VisitedPlace.updated_at.desc())
            .all()
        )

    def upsert_visited_place(
        self,
        user_id: int,
        content_id: str,
        visited_at: date,
        note: str | None,
    ) -> VisitedPlace:
        place = (
            self.db.query(VisitedPlace)
            .filter(
                VisitedPlace.user_id == user_id,
                VisitedPlace.content_id == content_id,
            )
            .first()
        )
        if place is None:
            place = VisitedPlace(
                user_id=user_id,
                content_id=content_id,
                visited_at=visited_at,
                note=note,
            )
            self.db.add(place)
        else:
            place.visited_at = visited_at
            place.note = note
        self.db.commit()
        self.db.refresh(place)
        return place

    def delete_visited_place(self, user_id: int, content_id: str) -> bool:
        place = (
            self.db.query(VisitedPlace)
            .filter(
                VisitedPlace.user_id == user_id,
                VisitedPlace.content_id == content_id,
            )
            .first()
        )
        if place is None:
            return False
        self.db.delete(place)
        self.db.commit()
        return True

    def list_search_histories(self, user_id: int) -> list[SearchHistory]:
        return (
            self.db.query(SearchHistory)
            .filter(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.created_at.desc())
            .all()
        )

    def create_search_history(
        self,
        user_id: int,
        result_content_ids: list[str],
        query_text: str | None = None,
        query_kind: str | None = None,
    ) -> SearchHistory:
        history = SearchHistory(
            user_id=user_id,
            result_content_ids_json=json.dumps(result_content_ids),
            query_text=query_text,
            query_kind=query_kind,
        )
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history

    def delete_search_histories(self, user_id: int) -> None:
        self.db.query(SearchHistory).filter(SearchHistory.user_id == user_id).delete()
        self.db.commit()
