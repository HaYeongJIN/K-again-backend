import requests
from fastapi import HTTPException
from requests.exceptions import RequestException

from app.core.config import (
    TOUR_API_BASE_URL,
    TOUR_API_KEY,
)

from app.models.place_response import (
    PlaceDetail,
    PlaceResponse,
)


def get_place_detail(content_id: str):
    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "AgainKorea",
        "_type": "json",
        "contentId": content_id,
        "numOfRows": 1,
        "pageNo": 1,
    }

    # TourAPI 호출
    try:
        response = requests.get(
            f"{TOUR_API_BASE_URL}/detailCommon2",
            params=params,
            timeout=10
        )
        response.raise_for_status()

    except RequestException as e:
        print(f"TourAPI Request Error: {e}")

        raise HTTPException(
            status_code=503,
            detail="TourAPI 서버에 연결할 수 없습니다."
        )

    data = response.json()

    # 응답 헤더 확인
    header = data.get("response", {}).get("header", {})

    result_code = header.get("resultCode")
    result_msg = header.get("resultMsg", "알 수 없는 오류")

    if result_code != "0000":
        raise HTTPException(
            status_code=502,
            detail=result_msg
        )

    # 관광지 데이터 확인
    body = data.get("response", {}).get("body", {})
    items = body.get("items", {}).get("item")

    if not items:
        raise HTTPException(
            status_code=404,
            detail=f"contentId '{content_id}'에 해당하는 관광지를 찾을 수 없습니다."
        )

    # item이 리스트인지 단일 객체인지 확인
    if isinstance(items, list):
        item = items[0]
    else:
        item = items

    # 응답 생성
    return PlaceResponse(
        success=True,
        place=PlaceDetail(
            content_id=item.get("contentid"),
            title=item.get("title"),
            overview=item.get("overview"),
            address=item.get("addr1"),
            image=item.get("firstimage"),
            homepage=item.get("homepage"),
            latitude=float(item["mapy"]) if item.get("mapy") else None,
            longitude=float(item["mapx"]) if item.get("mapx") else None,
        )
    )