from PIL import Image

from app.services.embedding_service import create_image_embedding, create_text_embedding
from app.services.place_service import fetch_place_detail
from app.services.search_service import (
    merge_ranked_results,
    search_image_similar,
    search_image_to_text_similar,
    search_text_similar,
)


def recommend(image: Image.Image | None = None, text: str | None = None):
    if image is None and not (text and text.strip()):
        raise ValueError("Provide an image, text, or both.")

    rankings = []
    if image is not None:
        image_embedding = create_image_embedding(image)
        rankings.append(search_image_similar(image_embedding))
        rankings.append(search_image_to_text_similar(image_embedding))
    if text and text.strip():
        rankings.append(search_text_similar(create_text_embedding(text)))

    results = merge_ranked_results(*rankings)
    for result in results:
        place = fetch_place_detail(result.content_id)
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
    return results
