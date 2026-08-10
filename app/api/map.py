from fastapi import APIRouter, HTTPException

from app.services.map_service import MapService, MapServiceError

router = APIRouter(
    prefix="/map",
    tags=["Map"]
)


@router.get("/directions")
def get_directions(
    start: str,
    goal: str,
    option: str = "trafast"
):
    """
    start : 경도,위도
    goal : 경도,위도
    option : trafast / tracomfort / traoptimal ...
    """

    try:
        return MapService.get_directions(
            start=start,
            goal=goal,
            option=option
        )

    except MapServiceError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail=error.detail,
        ) from error
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="경로 조회 중 내부 오류가 발생했습니다.",
        )
