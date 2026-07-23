from io import BytesIO

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from app.models.search_response import SearchResponse
from app.services.place_service import fetch_place_detail
from app.services.recommendation_service import recommend

router = APIRouter()


@router.post(
    "/search",
    response_model=SearchResponse
)
async def search_image(file: UploadFile = File(...)):
    image_bytes = await file.read()

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    results = recommend(image)

    for result in results:
        place = fetch_place_detail(result.content_id)

        result.title = place.title
        result.address = f"{place.addr1} {place.addr2}".strip()
        result.overview = place.overview
        result.image = place.firstImage or place.firstImage2
        result.homepage = place.homepage
        result.latitude = float(place.mapY) if place.mapY else None
        result.longitude = float(place.mapX) if place.mapX else None

    return SearchResponse(
        success=True,
        count=len(results),
        results=results
    )