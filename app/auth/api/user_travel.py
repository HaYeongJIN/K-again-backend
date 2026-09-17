from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.dependencies import get_current_user
from app.auth.models.user_response import UserResponse
from app.auth.models.user_travel import (
    SavedPlaceResponse,
    SearchHistoryCreateRequest,
    SearchHistoryResponse,
    VisitedPlaceResponse,
    VisitedPlaceUpsertRequest,
)
from app.auth.services.user_travel_service import UserTravelService

router = APIRouter(prefix="/users/me", tags=["User travel data"])


def _service(db: Session) -> UserTravelService:
    return UserTravelService(db)


@router.get("/saved-places", response_model=list[SavedPlaceResponse])
def list_saved_places(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SavedPlaceResponse]:
    return _service(db).list_saved_places(current_user.id)


@router.put("/saved-places/{content_id}", response_model=SavedPlaceResponse)
def save_place(
    content_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedPlaceResponse:
    try:
        return _service(db).save_place(current_user.id, content_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.delete("/saved-places/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_saved_place(
    content_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    try:
        deleted = _service(db).delete_saved_place(current_user.id, content_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved place was not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/visited-places", response_model=list[VisitedPlaceResponse])
def list_visited_places(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[VisitedPlaceResponse]:
    return _service(db).list_visited_places(current_user.id)


@router.put("/visited-places/{content_id}", response_model=VisitedPlaceResponse)
def upsert_visited_place(
    content_id: str,
    request: VisitedPlaceUpsertRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VisitedPlaceResponse:
    try:
        return _service(db).upsert_visited_place(
            user_id=current_user.id,
            content_id=content_id,
            visited_at=request.visited_at,
            note=request.note,
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.delete("/visited-places/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_visited_place(
    content_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    try:
        deleted = _service(db).delete_visited_place(current_user.id, content_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Visited place was not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/search-histories", response_model=list[SearchHistoryResponse])
def list_search_histories(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SearchHistoryResponse]:
    return _service(db).list_search_histories(current_user.id)


@router.post(
    "/search-histories",
    response_model=SearchHistoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_search_history(
    request: SearchHistoryCreateRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SearchHistoryResponse:
    try:
        return _service(db).create_search_history(
            current_user.id,
            request.result_content_ids,
            request.query_text,
            request.query_kind,
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.delete("/search-histories", status_code=status.HTTP_204_NO_CONTENT)
def delete_search_histories(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    _service(db).delete_search_histories(current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
