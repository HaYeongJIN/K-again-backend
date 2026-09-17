from dataclasses import dataclass
from datetime import date

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.entities.user_travel import RouteDestination, TravelRoute, utc_now


@dataclass(frozen=True)
class TravelRouteRecord:
    route: TravelRoute
    destinations: list[RouteDestination]


class TravelRouteRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_routes(self, user_id: int) -> list[TravelRouteRecord]:
        routes = self.db.query(TravelRoute).filter_by(user_id=user_id).order_by(
            TravelRoute.updated_at.desc(), TravelRoute.id.desc(),
        ).all()
        return self._records(routes)

    def get_route(self, user_id: int, route_id: int) -> TravelRouteRecord | None:
        route = self._owned_route(user_id, route_id)
        return self._record(route) if route else None

    def create_route(
        self, user_id: int, title: str, start_date: date | None,
        end_date: date | None, initial_content_id: str | None,
    ) -> TravelRouteRecord:
        route = TravelRoute(
            user_id=user_id, title=title, start_date=start_date, end_date=end_date,
        )
        self.db.add(route)
        self.db.flush()
        if initial_content_id:
            self.db.add(RouteDestination(
                travel_route_id=route.id, content_id=initial_content_id, position=1,
            ))
        self.db.commit()
        self.db.refresh(route)
        return self._record(route)

    def update_route(
        self, user_id: int, route_id: int, title: str, start_date: date | None,
        end_date: date | None, is_completed: bool,
    ) -> TravelRouteRecord | None:
        route = self._owned_route(user_id, route_id)
        if route is None:
            return None
        route.title, route.start_date, route.end_date = title, start_date, end_date
        route.is_completed, route.updated_at = is_completed, utc_now()
        self.db.commit()
        self.db.refresh(route)
        return self._record(route)

    def delete_route(self, user_id: int, route_id: int) -> bool:
        route = self._owned_route(user_id, route_id)
        if route is None:
            return False
        self.db.delete(route)
        self.db.commit()
        return True

    def upsert_destination(
        self, user_id: int, route_id: int, content_id: str, note: str | None,
        planned_date: date | None, update_note: bool, update_planned_date: bool,
    ) -> TravelRouteRecord | None:
        route = self._owned_route(user_id, route_id)
        if route is None:
            return None
        destination = self.db.query(RouteDestination).filter_by(
            travel_route_id=route.id, content_id=content_id,
        ).first()
        if destination is None:
            position = self.db.query(func.max(RouteDestination.position)).filter_by(
                travel_route_id=route.id,
            ).scalar() or 0
            destination = RouteDestination(
                travel_route_id=route.id, content_id=content_id, position=position + 1,
                note=note, planned_date=planned_date,
            )
            self.db.add(destination)
        else:
            if update_note:
                destination.note = note
            if update_planned_date:
                destination.planned_date = planned_date
            destination.updated_at = utc_now()
        route.updated_at = utc_now()
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return self._record(self._owned_route(user_id, route_id))
        self.db.refresh(route)
        return self._record(route)

    def remove_destination(self, user_id: int, route_id: int, content_id: str) -> TravelRouteRecord | None:
        route = self._owned_route(user_id, route_id)
        if route is None:
            return None
        destination = self.db.query(RouteDestination).filter_by(
            travel_route_id=route.id, content_id=content_id,
        ).first()
        if destination is not None:
            self.db.delete(destination)
            self.db.flush()
            self._reindex(route.id)
            route.updated_at = utc_now()
            self.db.commit()
            self.db.refresh(route)
        return self._record(route)

    def reorder(self, user_id: int, route_id: int, content_ids: list[str]) -> TravelRouteRecord | None:
        route = self._owned_route(user_id, route_id)
        if route is None:
            return None
        destinations = self._destinations(route.id)
        if len(destinations) != len(content_ids) or {d.content_id for d in destinations} != set(content_ids):
            raise ValueError("Destination order does not match the current route.")
        by_content_id = {item.content_id: item for item in destinations}
        # Make the unique (route, position) constraint safe during a swap.
        for item in destinations:
            item.position = -item.id
        self.db.flush()
        for position, content_id in enumerate(content_ids, start=1):
            by_content_id[content_id].position = position
        route.updated_at = utc_now()
        self.db.commit()
        self.db.refresh(route)
        return self._record(route)

    def _owned_route(self, user_id: int, route_id: int) -> TravelRoute | None:
        return self.db.query(TravelRoute).filter_by(id=route_id, user_id=user_id).first()

    def _record(self, route: TravelRoute) -> TravelRouteRecord:
        return TravelRouteRecord(route=route, destinations=self._destinations(route.id))

    def _records(self, routes: list[TravelRoute]) -> list[TravelRouteRecord]:
        if not routes:
            return []
        destination_rows = self.db.query(RouteDestination).filter(
            RouteDestination.travel_route_id.in_([route.id for route in routes]),
        ).order_by(RouteDestination.travel_route_id, RouteDestination.position, RouteDestination.id).all()
        by_route = {route.id: [] for route in routes}
        for destination in destination_rows:
            by_route[destination.travel_route_id].append(destination)
        return [TravelRouteRecord(route, by_route[route.id]) for route in routes]

    def _destinations(self, route_id: int) -> list[RouteDestination]:
        return self.db.query(RouteDestination).filter_by(travel_route_id=route_id).order_by(
            RouteDestination.position, RouteDestination.id,
        ).all()

    def _reindex(self, route_id: int) -> None:
        items = self._destinations(route_id)
        for item in items:
            item.position = -item.id
        self.db.flush()
        for index, item in enumerate(items, start=1):
            item.position = index
