from io import BytesIO

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image

from app.models.search_response import SearchResponse
from app.services.recommendation_service import recommend

router = APIRouter()


@router.post(
    "/search",
    response_model=SearchResponse
)
async def search_image(file: UploadFile | None = File(default=None), text: str | None = Form(default=None)):
    if file is None and not (text and text.strip()):
        raise HTTPException(status_code=422, detail="Provide an image file, text, or both.")
    image = None
    if file is not None:
        try:
            image = Image.open(BytesIO(await file.read())).convert("RGB")
        except Exception as error:
            raise HTTPException(status_code=422, detail="The uploaded file is not a valid image.") from error

    results = recommend(image=image, text=text)

    return SearchResponse(
        success=True,
        count=len(results),
        results=results
    )
