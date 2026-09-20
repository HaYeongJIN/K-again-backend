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
    EnrichedPlaceDetail,
    EnrichedPlaceResponse,
    NearbyPlace,
    NearbyPlacesResponse,
    PlaceBatchResponse,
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
    items_container = body.get("items", {}) if isinstance(body, dict) else {}
    items = (
        items_container.get("item")
        if isinstance(items_container, dict)
        else None
    )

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


def get_place_details(content_ids: list[str]) -> PlaceBatchResponse:
    places: list[PlaceDetail] = []
    failed_content_ids: list[str] = []
    seen: set[str] = set()

    for content_id in content_ids:
        normalized_id = content_id.strip()
        if not re.fullmatch(r"\d{1,20}", normalized_id) or normalized_id in seen:
            failed_content_ids.append(normalized_id)
            continue
        seen.add(normalized_id)
        try:
            places.append(fetch_place_detail(normalized_id))
        except HTTPException:
            failed_content_ids.append(normalized_id)

    return PlaceBatchResponse(
        success=bool(places),
        places=places,
        failedContentIds=failed_content_ids,
    )


def get_enriched_place_detail(
    content_id: str,
    matched_image_index: int | None = None,
) -> EnrichedPlaceResponse:
    place = fetch_place_detail(content_id)
    failed_enrichments: list[str] = []
    image_urls = [place.firstImage, place.firstImage2]

    try:
        intro = fetch_place_intro(content_id, place.contentTypeId)
    except HTTPException:
        intro = {}
        failed_enrichments.append("intro")

    try:
        image_urls.extend(fetch_place_detail_image_urls(content_id))
    except HTTPException:
        failed_enrichments.append("images")

    unique_image_urls = list(dict.fromkeys(url for url in image_urls if url))
    if matched_image_index is not None and 0 <= matched_image_index < len(unique_image_urls):
        matched_url = unique_image_urls.pop(matched_image_index)
        unique_image_urls.insert(0, matched_url)

    return EnrichedPlaceResponse(
        success=True,
        place=EnrichedPlaceDetail(
            **place.model_dump(),
            imageUrls=unique_image_urls,
            operatingHours=intro.get("operatingHours"),
            restDate=intro.get("restDate"),
            parking=intro.get("parking"),
            usageFee=intro.get("usageFee"),
        ),
        failedEnrichments=failed_enrichments,
    )


def fetch_place_intro(content_id: str, content_type_id: str | None) -> dict[str, str | None]:
    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "AgainKorea",
        "_type": "json",
        "contentId": content_id,
        "contentTypeId": content_type_id or "12",
        "numOfRows": 1,
        "pageNo": 1,
    }
    try:
        response = requests.get(f"{TOUR_API_BASE_URL}/detailIntro2", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (RequestException, ValueError) as error:
        raise HTTPException(status_code=503, detail="TourAPI introduction is unavailable.") from error

    header = data.get("response", {}).get("header", {})
    if header.get("resultCode") != "0000":
        raise HTTPException(status_code=502, detail="TourAPI introduction request failed.")
    items = data.get("response", {}).get("body", {}).get("items", {}).get("item") or []
    item = items[0] if isinstance(items, list) else items
    return {
        "operatingHours": " / ".join(
            value for value in [
                item.get("usetime"), item.get("usetimeculture"), item.get("usetimefestival"),
                item.get("usetimeleports"),
            ] if value
        ) or None,
        "restDate": item.get("restdate") or item.get("restdateshopping") or item.get("restdateleports"),
        "parking": item.get("parking") or item.get("parkingleports"),
        "usageFee": item.get("usefee") or item.get("usefeeLeports") or item.get("usefeeCulture"),
    }


def get_nearby_places(
    content_id: str,
    category: str,
    longitude: float,
    latitude: float,
) -> NearbyPlacesResponse:
    category_types = {
        "restaurant": "39",
        "amenity": "38",
        "attraction": "12",
        "culture": "14",
    }
    if category not in category_types:
        raise HTTPException(status_code=400, detail="Unsupported nearby category.")
    params = {
        "serviceKey": TOUR_API_KEY,
        "MobileOS": "ETC",
        "MobileApp": "AgainKorea",
        "_type": "json",
        "mapX": longitude,
        "mapY": latitude,
        "radius": 5000,
        "contentTypeId": category_types[category],
        "numOfRows": 10,
        "pageNo": 1,
        "arrange": "E",
    }
    try:
        response = requests.get(f"{TOUR_API_BASE_URL}/locationBasedList2", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (RequestException, ValueError) as error:
        raise HTTPException(status_code=503, detail="Nearby places are unavailable.") from error
    header = data.get("response", {}).get("header", {})
    if header.get("resultCode") != "0000":
        raise HTTPException(status_code=502, detail="TourAPI nearby request failed.")
    items = data.get("response", {}).get("body", {}).get("items", {}).get("item") or []
    if isinstance(items, dict):
        items = [items]
    places = []
    for item in items:
        item_id = str(item.get("contentid", "")).strip()
        try:
            item_longitude = float(item.get("mapx"))
            item_latitude = float(item.get("mapy"))
        except (TypeError, ValueError):
            continue
        if not re.fullmatch(r"\d{1,20}", item_id) or item_id == content_id:
            continue
        places.append(NearbyPlace(
            contentId=item_id,
            title=item.get("title", ""),
            address=item.get("addr1", ""),
            imageUrl=item.get("firstimage") or None,
            longitude=item_longitude,
            latitude=item_latitude,
            category=category,
            telephone=item.get("tel") or None,
            distanceMeters=_to_int(item.get("dist")),
        ))
    return NearbyPlacesResponse(success=bool(places), places=places[:10])


def _to_int(value: object) -> int | None:
    try:
        return max(0, int(float(str(value))))
    except (TypeError, ValueError):
        return None
