from collections.abc import Iterable, Sequence
import math

from app.core.config import SEARCH_CANDIDATE_K, TOP_K
from app.db.chroma import get_image_collection, get_text_collection
from app.models.search_response import SearchResult


def search_image_similar(embedding: list[float]) -> list[SearchResult]:
    return _search(get_image_collection(), embedding)


def search_text_similar(embedding: list[float]) -> list[SearchResult]:
    return _search(get_text_collection(), embedding)


def search_image_candidates(embedding: list[float]) -> list[SearchResult]:
    """Return the best image match for up to 100 distinct tourist spots."""
    return _search(get_image_collection(), embedding, result_limit=SEARCH_CANDIDATE_K)


def search_text_candidates(embedding: list[float]) -> list[SearchResult]:
    """Return up to 100 text candidates for offline fusion evaluation."""
    return _search(get_text_collection(), embedding, result_limit=SEARCH_CANDIDATE_K)


def get_text_embeddings(content_ids: Iterable[str]) -> dict[str, list[float]]:
    """Load stored text vectors for a known set of tourist spots."""
    unique_ids = list(dict.fromkeys(str(content_id) for content_id in content_ids))
    if not unique_ids:
        return {}
    records = get_text_collection().get(ids=unique_ids, include=["embeddings"])
    return {
        str(content_id): [float(value) for value in embedding]
        for content_id, embedding in zip(records["ids"], records["embeddings"])
    }


def rerank_image_candidates_with_text(
    image_candidates: Iterable[SearchResult],
    text_embedding: list[float],
    image_weight: float = 0.9,
) -> list[SearchResult]:
    """Use text only to re-rank image candidates with compatible similarity scores."""
    if not 0.0 <= image_weight <= 1.0:
        raise ValueError("Image weight must be between 0 and 1.")

    candidates = list(image_candidates)
    place_text_embeddings = get_text_embeddings(result.content_id for result in candidates)
    text_weight = 1.0 - image_weight
    scored: list[tuple[float, SearchResult]] = []
    for result in candidates:
        image_similarity = 1.0 - result.distance
        place_text_embedding = place_text_embeddings.get(result.content_id)
        if place_text_embedding is None:
            score = image_similarity
        else:
            score = (
                image_similarity * image_weight
                + cosine_similarity(text_embedding, place_text_embedding) * text_weight
            )
        scored.append((score, result))

    scored.sort(key=lambda item: (-item[0], item[1].distance))
    return [
        result.model_copy(update={"rank": rank})
        for rank, (_, result) in enumerate(scored[:TOP_K], start=1)
    ]


def cosine_similarity(first: list[float], second: list[float]) -> float:
    denominator = math.sqrt(sum(value * value for value in first)) * math.sqrt(sum(value * value for value in second))
    if not denominator:
        return 0.0
    return sum(first_value * second_value for first_value, second_value in zip(first, second)) / denominator


def merge_ranked_results(
    *rankings: Iterable[SearchResult],
    weights: Sequence[float] | None = None,
) -> list[SearchResult]:
    """Combine ranked lists with weighted reciprocal-rank fusion.

    Omitting ``weights`` preserves the production 1:1 image/text behavior.
    Weights are intentionally applied to ranks rather than raw Chroma
    distances, because the two collections can have different distance
    distributions.
    """
    if weights is None:
        weights = [1.0] * len(rankings)
    if len(weights) != len(rankings):
        raise ValueError("The number of fusion weights must match the rankings.")
    if any(weight < 0 for weight in weights):
        raise ValueError("Fusion weights must not be negative.")
    if not any(weights):
        raise ValueError("At least one fusion weight must be positive.")

    merged: dict[str, SearchResult] = {}
    scores: dict[str, float] = {}
    for ranking, weight in zip(rankings, weights):
        for result in ranking:
            score = weight / (result.rank + 1)
            scores[result.content_id] = scores.get(result.content_id, 0.0) + score
            if result.content_id not in merged:
                merged[result.content_id] = result
    ordered = sorted(merged.values(), key=lambda result: (-scores[result.content_id], result.distance))[:TOP_K]
    return [result.model_copy(update={"rank": index}) for index, result in enumerate(ordered, start=1)]


def _search(collection, embedding: list[float], result_limit: int = TOP_K) -> list[SearchResult]:
    results = collection.query(
        query_embeddings=[embedding],
        n_results=SEARCH_CANDIDATE_K,
        include=["metadatas", "distances"],
    )
    unique: dict[str, SearchResult] = {}
    for identifier, metadata, distance in zip(results["ids"][0], results["metadatas"][0], results["distances"][0]):
        content_id = str(metadata.get("contentId") or identifier.split("_")[0])
        if content_id not in unique:
            raw_image_index = metadata.get("imageIndex")
            try:
                image_index = int(raw_image_index) if raw_image_index is not None else None
            except (TypeError, ValueError):
                image_index = None
            unique[content_id] = SearchResult(
                rank=len(unique) + 1,
                content_id=content_id,
                title=metadata.get("title", ""),
                address=metadata.get("addr1", ""),
                distance=float(distance),
                image_index=image_index,
            )
        if len(unique) == result_limit:
            break
    return list(unique.values())
