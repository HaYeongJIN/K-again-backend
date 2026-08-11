from PIL import Image

from app.services.embedding_service import create_embedding
from app.services.place_service import fetch_place_detail
from app.services.search_service import search_similar


def recommend(image: Image.Image):
    """
    이미지를 입력받아
    추천 결과를 반환한다.
    """

    embedding = create_embedding(image)

    results = search_similar(embedding)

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
