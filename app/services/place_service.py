import requests
import re
import logging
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

logger = logging.getLogger(__name__)

def extract_homepage(text: str | None) -> str:
    if not text:
        return ""

    match = re.search(r'https?://[^\s"<]+', text)
    if match:
        return match.group(0)

    return re.sub(r"<[^>]+>", "", text).strip()

def fetch_place_detail(content_id: str) -> PlaceDetail:
    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "AgainKorea",
        "_type": "json",
        "contentId": content_id,
        "numOfRows": 1,
        "pageNo": 1,
    }

    try:
        response = requests.get(
            f"{TOUR_API_BASE_URL}/detailCommon2",
            params=params,
            timeout=10
        )
        response.raise_for_status()
        logger.info(
            "TourAPI detail request completed: endpoint=detailCommon2 status_code=%s",
            response.status_code,
        )
        
    except RequestException as e:
        logger.warning("TourAPI detail request failed: %s", type(e).__name__)
        raise HTTPException(
            status_code=503,
            detail="TourAPI 서버에 연결할 수 없습니다."
        )

    data = response.json()

    header = data.get("response", {}).get("header", {})
    result_code = header.get("resultCode")
    result_msg = header.get("resultMsg", "알 수 없는 오류")

    if result_code != "0000":
        raise HTTPException(
            status_code=502,
            detail=result_msg
        )

    body = data.get("response", {}).get("body", {})
    items = body.get("items", {}).get("item")

    if not items:
        raise HTTPException(
            status_code=404,
            detail=f"contentId '{content_id}'에 해당하는 관광지를 찾을 수 없습니다."
        )

    item = items[0] if isinstance(items, list) else items

    return PlaceDetail(
        contentId=item.get("contentid", ""),
        contentTypeId=item.get("contenttypeid"),

        title=item.get("title", ""),

        addr1=item.get("addr1", ""),
        addr2=item.get("addr2", ""),

        firstImage=item.get("firstimage", ""),
        firstImage2=item.get("firstimage2", ""),

        mapX=float(item["mapx"]) if item.get("mapx") else None,
        mapY=float(item["mapy"]) if item.get("mapy") else None,

        overview=item.get("overview", ""),

        tel=item.get("tel", ""),

        homepage=extract_homepage(item.get("homepage")),
    )


def fetch_place_detail_image_urls(content_id: str) -> list[str]:
    """Return the additional photographs supplied by TourAPI detailImage2."""
    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "AgainKorea",
        "_type": "json",
        "contentId": content_id,
        "imageYN": "Y",
        "numOfRows": 100,
        "pageNo": 1,
    }
    try:
        response = requests.get(
            f"{TOUR_API_BASE_URL}/detailImage2",
            params=params,
            timeout=10,
        )
        response.raise_for_status()
    except RequestException as error:
        logger.warning("TourAPI detail image request failed: %s", type(error).__name__)
        raise HTTPException(status_code=503, detail="TourAPI detail images are unavailable.") from error

    data = response.json()
    header = data.get("response", {}).get("header", {})
    if header.get("resultCode") != "0000":
        raise HTTPException(status_code=502, detail=header.get("resultMsg", "TourAPI request failed."))

    items = data.get("response", {}).get("body", {}).get("items", {}).get("item") or []
    if isinstance(items, dict):
        items = [items]
    return [
        image_url
        for item in items
        if isinstance(item, dict)
        for image_url in [item.get("originimgurl") or item.get("smallimageurl")]
        if image_url
    ]


def fetch_place_search_image_urls(content_id: str) -> list[str]:
    """Rebuild the representative-plus-detailImage2 order used for image vectors."""
    place = fetch_place_detail(content_id)
    image_urls = [place.firstImage, place.firstImage2, *fetch_place_detail_image_urls(content_id)]
    unique_urls: list[str] = []
    for image_url in image_urls:
        if image_url and image_url not in unique_urls:
            unique_urls.append(image_url)
    return unique_urls


def get_place_detail(content_id: str):
    place = fetch_place_detail(content_id)

    return PlaceResponse(
        success=True,
        place=place
    )
