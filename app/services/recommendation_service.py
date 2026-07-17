from PIL import Image

from app.services.embedding_service import create_embedding
from app.services.search_service import search_similar


def recommend(image: Image.Image):
    """
    이미지를 입력받아
    추천 결과를 반환한다.
    """

    embedding = create_embedding(image)

    results = search_similar(embedding)

    return results