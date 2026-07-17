from fastapi import APIRouter

from app.models.place_response import PlaceResponse
from app.services.place_service import get_place_detail

router = APIRouter(prefix="/places", tags=["Place"])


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