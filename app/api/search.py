from io import BytesIO

from fastapi import APIRouter, UploadFile, File
from PIL import Image

from app.services.recommendation_service import recommend

router = APIRouter()


@router.post("/search")
async def search_image(file: UploadFile = File(...)):
    image_bytes = await file.read()

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    results = recommend(image)

    return {
        
        "results": results
    }