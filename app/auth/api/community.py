from typing import Callable, TypeVar

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.dependencies import get_current_user, get_optional_current_user
from app.auth.models.user_response import UserResponse
from app.auth.models.user_travel import (
    CommentBodyRequest,
    CommentCreateRequest,
    CommentLikeResponse,
    CommentPage,
    CommentResponse,
    CommunitySort,
    PlaceLikeResponse,
    PlaceLikesBatchRequest,
    PublicTravelRecord,
    TravelRecordPage,
    TravelRecordUpdateRequest,
    TravelRouteResponse,
    normalize_content_id,
)
from app.auth.repositories.community_repository import CommunityConflictError, CommunityNotFoundError
from app.auth.services.community_service import CommunityService, InvalidCommunityRequestError


router = APIRouter(tags=["Community"])
T = TypeVar("T")


def _no_store(response: Response) -> None:
    response.headers["Cache-Control"] = "private, no-store"


@router.patch("/users/me/travel-routes/{route_id}/record", response_model=TravelRouteResponse, dependencies=[Depends(_no_store)])
def update_record(route_id: int, request: TravelRecordUpdateRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).update_record(user.id, route_id, request))


@router.get("/users/me/place-likes", response_model=list[PlaceLikeResponse], dependencies=[Depends(_no_store)])
def my_place_likes(user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return CommunityService(db).my_place_likes(user.id)


@router.put("/users/me/place-likes/{content_id}", response_model=PlaceLikeResponse, dependencies=[Depends(_no_store)])
def like_place(content_id: str, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return CommunityService(db).set_place_like(user.id, normalize_content_id(content_id), True)


@router.delete("/users/me/place-likes/{content_id}", response_model=PlaceLikeResponse, dependencies=[Depends(_no_store)])
def unlike_place(content_id: str, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return CommunityService(db).set_place_like(user.id, normalize_content_id(content_id), False)


@router.post("/places/likes/batch", response_model=list[PlaceLikeResponse], dependencies=[Depends(_no_store)])
def place_likes(request: PlaceLikesBatchRequest, user: UserResponse | None = Depends(get_optional_current_user), db: Session = Depends(get_db)):
    return CommunityService(db).place_likes(request.content_ids, user.id if user else None)


@router.get("/community/travel-records", response_model=TravelRecordPage, dependencies=[Depends(_no_store)])
def records(sort: CommunitySort = "recent", cursor: str | None = None, limit: int = 20, db: Session = Depends(get_db)):
    if not 1 <= limit <= 50:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 50.")
    return _operation(lambda: CommunityService(db).records(sort, cursor, limit))


@router.get("/community/travel-records/{route_id}", response_model=PublicTravelRecord, dependencies=[Depends(_no_store)])
def record(route_id: int, db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).record(route_id))


@router.get("/community/travel-records/{route_id}/comments", response_model=CommentPage, dependencies=[Depends(_no_store)])
def comments(route_id: int, cursor: str | None = None, limit: int = 20, user: UserResponse | None = Depends(get_optional_current_user), db: Session = Depends(get_db)):
    if not 1 <= limit <= 50:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 50.")
    return _operation(lambda: CommunityService(db).comments(route_id, user.id if user else None, cursor, limit))


@router.post("/community/travel-records/{route_id}/comments", response_model=CommentResponse, status_code=201, dependencies=[Depends(_no_store)])
def create_comment(route_id: int, request: CommentCreateRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).create_comment(user.id, route_id, request.body, request.client_request_id))


@router.patch("/community/travel-records/{route_id}/comments/{comment_id}", response_model=CommentResponse, dependencies=[Depends(_no_store)])
def edit_comment(route_id: int, comment_id: int, request: CommentBodyRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).edit_comment(user.id, route_id, comment_id, request.body))


@router.delete("/community/travel-records/{route_id}/comments/{comment_id}", status_code=204, dependencies=[Depends(_no_store)])
def delete_comment(route_id: int, comment_id: int, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)) -> Response:
    _operation(lambda: CommunityService(db).delete_comment(user.id, route_id, comment_id))
    return Response(status_code=204, headers={"Cache-Control": "private, no-store"})


@router.put("/community/travel-records/{route_id}/comments/{comment_id}/like", response_model=CommentLikeResponse, dependencies=[Depends(_no_store)])
def like_comment(route_id: int, comment_id: int, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).set_comment_like(user.id, route_id, comment_id, True))


@router.delete("/community/travel-records/{route_id}/comments/{comment_id}/like", response_model=CommentLikeResponse, dependencies=[Depends(_no_store)])
def unlike_comment(route_id: int, comment_id: int, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: CommunityService(db).set_comment_like(user.id, route_id, comment_id, False))


def _operation(operation: Callable[[], T]) -> T:
    try:
        return operation()
    except CommunityNotFoundError as error:
        raise HTTPException(status_code=404, detail="The requested record or comment was not found.") from error
    except CommunityConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (InvalidCommunityRequestError, ValueError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
