from io import BytesIO

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from app.models.search_response import SearchResponse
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

    return SearchResponse(
        success=True,
        count=len(results),
        results=results
    )
