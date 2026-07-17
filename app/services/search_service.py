from app.core.config import TOP_K
from app.db.chroma import get_collection
from app.models.search_response import SearchResult

def search_similar(embedding: list[float]):
    """
    임베딩으로 유사 관광지를 검색한다.
    """

    collection = get_collection()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=TOP_K,
        include=[
            "metadatas",
            "distances"
        ]
    )

    search_results = []

    metadatas = results["metadatas"][0]
    distances = results["distances"][0]
    ids = results["ids"][0]

    for i in range(len(ids)):
        search_results.append(
        SearchResult(
            rank=i + 1,
            content_id=ids[i],
            title=metadatas[i]["title"],
            address=metadatas[i]["addr1"],
            distance=distances[i]
        )
    )

    return search_results