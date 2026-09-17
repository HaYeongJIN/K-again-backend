from sqlalchemy.orm import Session

from app.auth.models.user_travel import (
    RouteDestinationUpsertRequest,
    TravelRouteCreateRequest,
    TravelRouteResponse,
    TravelRouteUpdateRequest,
    normalize_content_id,
)
from app.auth.repositories.travel_route_repository import TravelRouteRecord, TravelRouteRepository


class TravelRouteNotFoundError(LookupError):
    pass


class InvalidTravelRouteOrderError(ValueError):
    pass


class TravelRouteService:
    def __init__(self, db: Session):
        self.repository = TravelRouteRepository(db)

    def list_routes(self, user_id: int) -> list[TravelRouteResponse]:
        return [self._response(record) for record in self.repository.list_routes(user_id)]

    def get_route(self, user_id: int, route_id: int) -> TravelRouteResponse:
        return self._response(self._require(user_id, route_id))

    def create_route(self, user_id: int, request: TravelRouteCreateRequest) -> TravelRouteResponse:
        return self._response(self.repository.create_route(
            user_id, request.title, request.start_date, request.end_date, request.initial_content_id,
        ))

    def update_route(self, user_id: int, route_id: int, request: TravelRouteUpdateRequest) -> TravelRouteResponse:
        record = self.repository.update_route(
            user_id, route_id, request.title, request.start_date, request.end_date, request.is_completed,
        )
        if record is None:
            raise TravelRouteNotFoundError()
        return self._response(record)

    def delete_route(self, user_id: int, route_id: int) -> None:
        if not self.repository.delete_route(user_id, route_id):
            raise TravelRouteNotFoundError()

    def upsert_destination(self, user_id: int, route_id: int, content_id: str, request: RouteDestinationUpsertRequest) -> TravelRouteResponse:
        record = self.repository.upsert_destination(
            user_id, route_id, normalize_content_id(content_id), request.note, request.planned_date,
            "note" in request.model_fields_set, "planned_date" in request.model_fields_set,
        )
        if record is None:
            raise TravelRouteNotFoundError()
        return self._response(record)

    def remove_destination(self, user_id: int, route_id: int, content_id: str) -> TravelRouteResponse:
        record = self.repository.remove_destination(user_id, route_id, normalize_content_id(content_id))
        if record is None:
            raise TravelRouteNotFoundError()
        return self._response(record)

    def reorder(self, user_id: int, route_id: int, content_ids: list[str]) -> TravelRouteResponse:
        try:
            record = self.repository.reorder(user_id, route_id, [normalize_content_id(item) for item in content_ids])
        except ValueError as error:
            raise InvalidTravelRouteOrderError() from error
        if record is None:
            raise TravelRouteNotFoundError()
        return self._response(record)

    def _require(self, user_id: int, route_id: int) -> TravelRouteRecord:
        record = self.repository.get_route(user_id, route_id)
        if record is None:
            raise TravelRouteNotFoundError()
        return record

    @staticmethod
    def _response(record: TravelRouteRecord) -> TravelRouteResponse:
        route = record.route
        return TravelRouteResponse(
            id=route.id, title=route.title, start_date=route.start_date, end_date=route.end_date,
            is_completed=route.is_completed, destination_count=len(record.destinations),
            destinations=record.destinations, created_at=route.created_at, updated_at=route.updated_at,
            record_body=route.record_body, visibility=route.visibility,
            first_published_at=route.first_published_at, revision=route.revision,
        )
