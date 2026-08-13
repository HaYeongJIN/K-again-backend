from collections.abc import Iterable

from app.core.config import TOP_K
from app.db.chroma import get_image_collection, get_text_collection
from app.models.search_response import SearchResult


def search_image_similar(embedding: list[float]) -> list[SearchResult]:
    return _search(get_image_collection(), embedding)


def search_text_similar(embedding: list[float]) -> list[SearchResult]:
    return _search(get_text_collection(), embedding)


def search_image_to_text_similar(embedding: list[float]) -> list[SearchResult]:
    """Search place descriptions using an image embedding.

    SigLIP2 encodes images and text into the same representation space.  The
    text collection contains place descriptions and keywords, which provide
    scene-level signals (for example, forest, coast, or seasonal atmosphere)
    that may be absent from a landmark-focused image match.
    """
    return _search(get_text_collection(), embedding)


def merge_ranked_results(*rankings: Iterable[SearchResult]) -> list[SearchResult]:
    merged: dict[str, SearchResult] = {}
    scores: dict[str, float] = {}
    for ranking in rankings:
        for result in ranking:
            score = 1.0 / (result.rank + 1)
            scores[result.content_id] = scores.get(result.content_id, 0.0) + score
            if result.content_id not in merged:
                merged[result.content_id] = result
    ordered = sorted(merged.values(), key=lambda result: (-scores[result.content_id], result.distance))[:TOP_K]
    return [result.model_copy(update={"rank": index}) for index, result in enumerate(ordered, start=1)]


def _search(collection, embedding: list[float]) -> list[SearchResult]:
    results = collection.query(query_embeddings=[embedding], n_results=TOP_K * 3, include=["metadatas", "distances"])
    unique: dict[str, SearchResult] = {}
    for identifier, metadata, distance in zip(results["ids"][0], results["metadatas"][0], results["distances"][0]):
        content_id = str(metadata.get("contentId") or identifier.split("_")[0])
        if content_id not in unique:
            unique[content_id] = SearchResult(
                rank=len(unique) + 1,
                content_id=content_id,
                title=metadata.get("title", ""),
                address=metadata.get("addr1", ""),
                distance=float(distance),
            )
        if len(unique) == TOP_K:
            break
    return list(unique.values())
