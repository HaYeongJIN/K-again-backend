import logging

from PIL import Image
from fastapi import HTTPException

from app.services.embedding_service import create_image_embedding, create_text_embedding
from app.services.place_service import fetch_place_detail
from app.services.search_service import (
    rerank_image_candidates_with_text,
    search_image_candidates,
    search_image_similar,
    search_text_similar,
)

logger = logging.getLogger(__name__)


def recommend(image: Image.Image | None = None, text: str | None = None):
    if image is None and not (text and text.strip()):
        raise ValueError("Provide an image, text, or both.")

    has_text = bool(text and text.strip())
    if image is not None and has_text:
        image_candidates = search_image_candidates(create_image_embedding(image))
        results = rerank_image_candidates_with_text(
            image_candidates,
            create_text_embedding(text),
            image_weight=0.9,
        )
    elif image is not None:
        results = search_image_similar(create_image_embedding(image))
    else:
        results = search_text_similar(create_text_embedding(text))
    hydrated_results = []
    for result in results:
        try:
            place = fetch_place_detail(result.content_id)
        except (HTTPException, ValueError, TypeError) as error:
            logger.warning(
                "Skipping place hydration failure during search: content_id=%s error=%s",
                result.content_id,
                type(error).__name__,
            )
            continue
        result.title = place.title
        result.address = place.addr1
        result.address_detail = place.addr2 or None
        result.overview = place.overview
        result.image = place.firstImage or place.firstImage2
        result.homepage = place.homepage
        result.latitude = place.mapY
        result.longitude = place.mapX
        result.content_type_id = place.contentTypeId
        result.telephone = place.tel or None
        hydrated_results.append(result)
    return hydrated_results
