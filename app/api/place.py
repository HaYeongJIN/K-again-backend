from fastapi import APIRouter, Query

from app.models.place_response import (
    EnrichedPlaceResponse,
    NearbyPlacesResponse,
    PlaceBatchRequest,
    PlaceBatchResponse,
    PlaceResponse,
)
from app.services.place_service import (
    get_enriched_place_detail,
    get_nearby_places,
    get_place_detail,
    get_place_details,
)

router = APIRouter(prefix="/places", tags=["Place"])


@router.post("/batch", response_model=PlaceBatchResponse)
def get_places(request: PlaceBatchRequest) -> PlaceBatchResponse:
    return get_place_details(request.content_ids)


@router.get("/{content_id}/detail", response_model=EnrichedPlaceResponse)
def get_enriched_place(
    content_id: str,
    matched_image_index: int | None = Query(default=None, ge=0),
) -> EnrichedPlaceResponse:
    return get_enriched_place_detail(content_id, matched_image_index)


@router.get("/{content_id}/nearby", response_model=NearbyPlacesResponse)
def get_nearby_place_list(
    content_id: str,
    category: str = Query(pattern="^(restaurant|amenity|attraction|culture)$"),
    longitude: float = Query(ge=-180, le=180),
    latitude: float = Query(ge=-90, le=90),
) -> NearbyPlacesResponse:
    return get_nearby_places(content_id, category, longitude, latitude)


@router.get(
    "/{content_id}",
    response_model=PlaceResponse,
    summary="관광지 상세 조회",
    description="contentId를 이용하여 관광지 상세 정보를 조회합니다.",
    responses={
        200: {
            "description": "조회 성공"
        },
        404: {
            "description": "관광지를 찾을 수 없습니다."
        },
        502: {
            "description": "TourAPI에서 오류를 반환했습니다."
        },
        503: {
            "description": "TourAPI 서버에 연결할 수 없습니다."
        }
    }
)
def get_place(content_id: str):
    return get_place_detail(content_id)
