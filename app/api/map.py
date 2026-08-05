from fastapi import APIRouter, HTTPException

from app.services.map_service import MapService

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

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )