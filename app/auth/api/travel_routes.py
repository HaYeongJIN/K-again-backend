from typing import Callable, TypeVar

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.dependencies import get_current_user
from app.auth.models.user_response import UserResponse
from app.auth.models.user_travel import (
    RouteDestinationUpsertRequest,
    TravelRouteCreateRequest,
    TravelRouteReorderRequest,
    TravelRouteResponse,
    TravelRouteUpdateRequest,
)
from app.auth.services.travel_route_service import (
    InvalidTravelRouteOrderError,
    TravelRouteNotFoundError,
    TravelRouteService,
)


router = APIRouter(prefix="/users/me/travel-routes", tags=["Travel routes"])
T = TypeVar("T")


@router.get("", response_model=list[TravelRouteResponse])
def list_routes(user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return TravelRouteService(db).list_routes(user.id)


@router.post("", response_model=TravelRouteResponse, status_code=status.HTTP_201_CREATED)
def create_route(request: TravelRouteCreateRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return TravelRouteService(db).create_route(user.id, request)


@router.get("/{route_id}", response_model=TravelRouteResponse)
def get_route(route_id: int, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: TravelRouteService(db).get_route(user.id, route_id))


@router.put("/{route_id}", response_model=TravelRouteResponse)
def update_route(route_id: int, request: TravelRouteUpdateRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: TravelRouteService(db).update_route(user.id, route_id, request))


@router.delete("/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_route(route_id: int, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)) -> Response:
    _operation(lambda: TravelRouteService(db).delete_route(user.id, route_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{route_id}/destinations/order", response_model=TravelRouteResponse)
def reorder_destinations(route_id: int, request: TravelRouteReorderRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: TravelRouteService(db).reorder(user.id, route_id, request.content_ids))


@router.put("/{route_id}/destinations/{content_id}", response_model=TravelRouteResponse)
def upsert_destination(route_id: int, content_id: str, request: RouteDestinationUpsertRequest, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: TravelRouteService(db).upsert_destination(user.id, route_id, content_id, request))


@router.delete("/{route_id}/destinations/{content_id}", response_model=TravelRouteResponse)
def remove_destination(route_id: int, content_id: str, user: UserResponse = Depends(get_current_user), db: Session = Depends(get_db)):
    return _operation(lambda: TravelRouteService(db).remove_destination(user.id, route_id, content_id))


def _operation(operation: Callable[[], T]) -> T:
    try:
        return operation()
    except TravelRouteNotFoundError as error:
        raise HTTPException(status_code=404, detail="Travel route not found.") from error
    except InvalidTravelRouteOrderError as error:
        raise HTTPException(status_code=409, detail="Destination order does not match the current route.") from error
