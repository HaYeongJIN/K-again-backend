from datetime import datetime, timedelta

from sqlalchemy import and_, delete, distinct, func, or_, select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.entities.user import User
from app.auth.entities.user_travel import CommentLike, PlaceLike, RouteDestination, TravelComment, TravelRoute, utc_now


class CommunityNotFoundError(LookupError):
    pass


class CommunityConflictError(ValueError):
    pass


class CommunityRepository:
    def __init__(self, db: Session):
        self.db = db

    def update_record(self, user_id: int, route_id: int, body: str | None, visibility: str, expected_revision: int) -> TravelRoute:
        route = self.db.query(TravelRoute).filter_by(id=route_id, user_id=user_id).first()
        if route is None:
            raise CommunityNotFoundError()
        if route.revision != expected_revision:
            raise CommunityConflictError("The record was changed. Reload it before saving.")
        if visibility == "public" and not self.db.query(RouteDestination.id).filter_by(travel_route_id=route.id).first():
            raise ValueError("A public record needs at least one destination.")
        route.record_body, route.visibility = body, visibility
        if visibility == "public" and route.first_published_at is None:
            route.first_published_at = utc_now()
        route.revision += 1
        route.updated_at = utc_now()
        self.db.commit()
        self.db.refresh(route)
        return route

    def set_place_like(self, user_id: int, content_id: str, liked: bool) -> dict:
        query = self.db.query(PlaceLike).filter_by(user_id=user_id, content_id=content_id)
        current = query.first()
        if liked and current is None:
            self.db.add(PlaceLike(user_id=user_id, content_id=content_id))
        elif not liked and current is not None:
            self.db.delete(current)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
        return self.place_likes([content_id], user_id)[0]

    def my_place_likes(self, user_id: int) -> list[dict]:
        ids = [row[0] for row in self.db.query(PlaceLike.content_id).filter_by(user_id=user_id).order_by(
            PlaceLike.created_at.desc(), PlaceLike.id.desc(),
        ).all()]
        return self.place_likes(ids, user_id)

    def place_likes(self, content_ids: list[str], viewer_id: int | None) -> list[dict]:
        if not content_ids:
            return []
        counts = dict(self.db.query(PlaceLike.content_id, func.count()).filter(
            PlaceLike.content_id.in_(content_ids),
        ).group_by(PlaceLike.content_id).all())
        liked: set[str] = set()
        if viewer_id:
            liked = {row[0] for row in self.db.query(PlaceLike.content_id).filter(
                PlaceLike.content_id.in_(content_ids), PlaceLike.user_id == viewer_id,
            ).all()}
        return [{"content_id": item, "like_count": counts.get(item, 0), "liked_by_me": item in liked} for item in content_ids]

    def public_route(self, route_id: int) -> TravelRoute:
        route = self.db.query(TravelRoute).filter_by(id=route_id, visibility="public").first()
        if route is None:
            raise CommunityNotFoundError()
        return route

    def public_routes(self, sort: str, cursor: tuple[datetime, int] | None, limit: int) -> list[TravelRoute]:
        query = self.db.query(TravelRoute).filter_by(visibility="public")
        if cursor:
            published_at, route_id = cursor
            query = query.filter(or_(
                TravelRoute.first_published_at < published_at,
                and_(TravelRoute.first_published_at == published_at, TravelRoute.id < route_id),
            ))
        if sort == "recent":
            return query.order_by(TravelRoute.first_published_at.desc(), TravelRoute.id.desc()).limit(limit).all()
        comment_count = select(func.count(TravelComment.id)).where(
            TravelComment.travel_route_id == TravelRoute.id,
            TravelComment.deleted_at.is_(None),
        ).scalar_subquery()
        # Popular/recommended retain deterministic ordering without exposing private data.
        return query.order_by(comment_count.desc(), TravelRoute.first_published_at.desc(), TravelRoute.id.desc()).limit(limit).all()

    def route_related(self, routes: list[TravelRoute]) -> tuple[dict[int, User], dict[int, list[str]], dict[int, int]]:
        if not routes:
            return {}, {}, {}
        route_ids = [route.id for route in routes]
        authors = {user.id: user for user in self.db.query(User).filter(User.id.in_({route.user_id for route in routes})).all()}
        destinations = {route_id: [] for route_id in route_ids}
        for item in self.db.query(RouteDestination).filter(RouteDestination.travel_route_id.in_(route_ids)).order_by(RouteDestination.position).all():
            destinations[item.travel_route_id].append(item.content_id)
        counts = dict(self.db.query(TravelComment.travel_route_id, func.count()).filter(
            TravelComment.travel_route_id.in_(route_ids), TravelComment.deleted_at.is_(None),
        ).group_by(TravelComment.travel_route_id).all())
        return authors, destinations, counts

    def comments(self, route_id: int, after_id: int, limit: int) -> list[TravelComment]:
        self.public_route(route_id)
        return self.db.query(TravelComment).filter(
            TravelComment.travel_route_id == route_id,
            TravelComment.deleted_at.is_(None),
            TravelComment.id > after_id,
        ).order_by(TravelComment.id).limit(limit).all()

    def create_comment(self, user_id: int, route_id: int, body: str, request_id: str) -> TravelComment:
        self.public_route(route_id)
        existing = self.db.query(TravelComment).filter_by(user_id=user_id, client_request_id=request_id).first()
        if existing:
            if existing.travel_route_id != route_id or existing.body != body or existing.deleted_at is not None:
                raise CommunityConflictError("The request ID has already been used.")
            return existing
        comment = TravelComment(user_id=user_id, travel_route_id=route_id, body=body, client_request_id=request_id)
        self.db.add(comment)
        try:
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise CommunityConflictError("The request ID has already been used.") from error
        self.db.refresh(comment)
        return comment

    def edit_comment(self, user_id: int, route_id: int, comment_id: int, body: str) -> TravelComment:
        self.public_route(route_id)
        comment = self._comment(route_id, comment_id, user_id)
        comment.body, comment.updated_at = body, utc_now()
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def delete_comment(self, user_id: int, route_id: int, comment_id: int) -> None:
        self.public_route(route_id)
        comment = self._comment(route_id, comment_id, user_id)
        comment.body, comment.deleted_at = None, utc_now()
        self.db.query(CommentLike).filter_by(comment_id=comment.id).delete(synchronize_session=False)
        self.db.commit()

    def set_comment_like(self, user_id: int, route_id: int, comment_id: int, liked: bool) -> dict:
        self.public_route(route_id)
        self._comment(route_id, comment_id)
        current = self.db.query(CommentLike).filter_by(user_id=user_id, comment_id=comment_id).first()
        if liked and current is None:
            self.db.add(CommentLike(user_id=user_id, comment_id=comment_id))
        elif not liked and current is not None:
            self.db.delete(current)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
        count = self.db.query(func.count(CommentLike.id)).filter_by(comment_id=comment_id).scalar()
        return {"comment_id": comment_id, "like_count": count, "liked_by_me": liked}

    def comment_related(self, comments: list[TravelComment], viewer_id: int | None) -> tuple[dict[int, User], dict[int, int], set[int]]:
        if not comments:
            return {}, {}, set()
        ids = [comment.id for comment in comments]
        authors = {user.id: user for user in self.db.query(User).filter(User.id.in_({comment.user_id for comment in comments})).all()}
        counts = dict(self.db.query(CommentLike.comment_id, func.count()).filter(CommentLike.comment_id.in_(ids)).group_by(CommentLike.comment_id).all())
        liked = set()
        if viewer_id:
            liked = {row[0] for row in self.db.query(CommentLike.comment_id).filter(
                CommentLike.comment_id.in_(ids), CommentLike.user_id == viewer_id,
            ).all()}
        return authors, counts, liked

    def _comment(self, route_id: int, comment_id: int, owner_id: int | None = None) -> TravelComment:
        query = self.db.query(TravelComment).filter_by(
            id=comment_id, travel_route_id=route_id, deleted_at=None,
        )
        if owner_id is not None:
            query = query.filter_by(user_id=owner_id)
        comment = query.first()
        if comment is None:
            raise CommunityNotFoundError()
        return comment
