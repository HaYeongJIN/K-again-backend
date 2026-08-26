"""Inspect SigLIP2 image/text fusion weights for unlabelled queries.

Example input (JSON list):
[
  {
    "id": "lake-daytime",
    "image_path": "evaluation_images/lake.jpg",
    "text": "잔잔한 호수와 산이 보이는 여행지",
  }
]

Run from the backend root:
    .venv\\Scripts\\python.exe scripts/evaluate_fusion_weights.py evaluation_set.json

The script does not modify ChromaDB or production configuration. It calculates
image and text rankings once per query, then applies every requested weight
pair to those cached rankings. Review the generated Top-K results visually in
the app or with their returned content IDs. ``expected_content_ids`` is optional
and, when supplied for every query, also enables objective metrics.
"""

from __future__ import annotations

import argparse
from io import BytesIO
from html import escape
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.startup import startup
from app.services.embedding_service import create_image_embedding, create_text_embedding
from app.services.search_service import (
    get_text_embeddings,
    search_image_candidates,
    search_text_candidates,
)
from app.services.place_service import fetch_place_search_image_urls


@dataclass(frozen=True)
class EvaluationQuery:
    identifier: str
    image_path: Path | None
    text: str | None
    expected_content_ids: frozenset[str]


@dataclass(frozen=True)
class CachedRankings:
    query: EvaluationQuery
    image_embedding: list[float] | None
    image_ranking: list | None
    text_ranking: list | None
    text_embedding: list[float] | None
    image_candidate_text_embeddings: dict[str, list[float]]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Labelled evaluation JSON file.")
    parser.add_argument(
        "--image-weights",
        default="1,0.95,0.9,0.85",
        help="Comma-separated image weights. Text weight is 1 - image weight.",
    )
    parser.add_argument("--top-k", type=int, default=5, choices=range(1, 6))
    parser.add_argument("--output", type=Path, help="Optional JSON report output path.")
    parser.add_argument(
        "--html-output",
        type=Path,
        default=Path("fusion_report.html"),
        help="Visual report path. Candidate thumbnails are loaded from TourAPI image URLs.",
    )
    parser.add_argument(
        "--skip-place-images",
        action="store_true",
        help="Do not call TourAPI for candidate image URLs or create a visual report.",
    )
    parser.add_argument(
        "--source-image-dir",
        type=Path,
        help="Original dataset images directory (contains <contentId>/<imageIndex>.jpg).",
    )
    return parser.parse_args()


def load_dataset(path: Path) -> list[EvaluationQuery]:
    with path.open(encoding="utf-8") as file:
        raw_items: list[dict[str, Any]] = json.load(file)
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError("The evaluation dataset must be a non-empty JSON list.")

    queries = []
    for index, item in enumerate(raw_items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} must be an object.")
        image_value = str(item.get("image_path") or "").strip()
        text = str(item.get("text") or "").strip() or None
        image_path = (path.parent / image_value).resolve() if image_value else None
        if image_path is not None and not image_path.is_file():
            raise ValueError(f"Item {index} image does not exist: {image_path}")
        if image_path is None and text is None:
            raise ValueError(f"Item {index} requires image_path, text, or both.")

        expected = item.get("expected_content_ids", item.get("expected_content_id"))
        if isinstance(expected, str):
            expected_ids = frozenset([expected.strip()])
        elif isinstance(expected, list):
            expected_ids = frozenset(str(value).strip() for value in expected if str(value).strip())
        else:
            expected_ids = frozenset()
        queries.append(
            EvaluationQuery(
                identifier=str(item.get("id") or index),
                image_path=image_path,
                text=text,
                expected_content_ids=expected_ids,
            )
        )
    return queries


def cache_rankings(queries: list[EvaluationQuery]) -> list[CachedRankings]:
    cached = []
    for index, query in enumerate(queries, start=1):
        print(f"Embedding query {index}/{len(queries)}: {query.identifier}", flush=True)
        image_embedding = None
        image_ranking = None
        if query.image_path is not None:
            with Image.open(query.image_path) as image:
                image_embedding = create_image_embedding(image.convert("RGB"))
                image_ranking = search_image_candidates(image_embedding)
        text_embedding = create_text_embedding(query.text) if query.text else None
        text_ranking = search_text_candidates(text_embedding) if text_embedding is not None else None
        candidate_text_embeddings = (
            get_text_embeddings(result.content_id for result in image_ranking)
            if image_ranking is not None and text_embedding is not None
            else {}
        )
        cached.append(
            CachedRankings(
                query,
                image_embedding,
                image_ranking,
                text_ranking,
                text_embedding,
                candidate_text_embeddings,
            )
        )
    return cached


def fused_results(
    cached: CachedRankings,
    image_weight: float,
    place_images: dict[str, list[str]] | None = None,
    source_image_dir: Path | None = None,
    image_similarity_cache: dict[tuple[str, str], float] | None = None,
) -> list[dict[str, Any]]:
    """Re-rank image candidates with their own stored text vectors.

    Text can only re-rank the top 100 image candidates, preventing unrelated
    text-only places from entering the results. Unlike a Top-100 intersection,
    every image candidate receives a text score when it has a stored vector.
    """
    image_by_id = {result.content_id: result for result in cached.image_ranking or []}
    text_by_id = {result.content_id: result for result in cached.text_ranking or []}
    if cached.image_ranking is not None and cached.text_ranking is not None:
        candidates = list(cached.image_ranking)
    elif cached.image_ranking is not None:
        candidates = list(cached.image_ranking)
    else:
        candidates = list(cached.text_ranking or [])

    result_rows = []
    for result in candidates:
        image_result = image_by_id.get(result.content_id)
        text_result = text_by_id.get(result.content_id)
        score = 0.0
        text_similarity = None
        if image_result is not None:
            image_similarity = 1.0 - image_result.distance
            score += image_similarity * (image_weight if cached.text_embedding is not None else 1.0)
        if cached.text_embedding is not None and image_result is not None:
            place_text_embedding = cached.image_candidate_text_embeddings.get(result.content_id)
            if place_text_embedding is not None:
                text_similarity = cosine_similarity(cached.text_embedding, place_text_embedding)
                score += text_similarity * (1.0 - image_weight)
        elif text_result is not None:
            text_similarity = 1.0 - text_result.distance
            score += text_similarity
        matched_image_index = image_result.image_index if image_result is not None else None
        candidate_images = (place_images or {}).get(result.content_id, [])
        image_url = find_local_matched_image_url(
            source_image_dir,
            result.content_id,
            matched_image_index,
        ) or (
            candidate_images[matched_image_index]
            if matched_image_index is not None and 0 <= matched_image_index < len(candidate_images)
            else (candidate_images[0] if candidate_images else None)
        )
        display_images = order_place_images(
            candidate_images,
            cached,
            image_similarity_cache,
            image_url,
        )
        result_rows.append(
            {
                "content_id": result.content_id,
                "title": result.title,
                "address": result.address,
                "fusion_score": round(score, 6),
                "image_rank": image_result.rank if image_result else None,
                "text_rank": None,
                "text_global_rank": text_result.rank if text_result else None,
                "image_distance": image_result.distance if image_result else None,
                "text_distance": (
                    1.0 - text_similarity
                    if text_similarity is not None
                    else (text_result.distance if text_result else None)
                ),
                "text_similarity": text_similarity,
                "matched_image_index": matched_image_index,
                "image_url": display_images[0] if display_images else None,
                "image_urls": display_images,
            }
        )
    text_rows = sorted(
        (row for row in result_rows if row["text_similarity"] is not None),
        key=lambda row: row["text_similarity"],
        reverse=True,
    )
    for text_rank, row in enumerate(text_rows, start=1):
        row["text_rank"] = text_rank
    result_rows.sort(key=lambda row: (-row["fusion_score"], row["image_distance"] or row["text_distance"] or 1.0))
    return [row | {"rank": rank} for rank, row in enumerate(result_rows[:5], start=1)]


def cosine_similarity(first: list[float], second: list[float]) -> float:
    denominator = math.sqrt(sum(value * value for value in first)) * math.sqrt(sum(value * value for value in second))
    if not denominator:
        return 0.0
    return sum(first_value * second_value for first_value, second_value in zip(first, second)) / denominator


def order_place_images(
    image_urls: list[str],
    cached: CachedRankings,
    similarity_cache: dict[tuple[str, str], float] | None,
    fallback_image_url: str | None,
) -> list[str]:
    unique_urls = list(dict.fromkeys(url for url in image_urls if url))
    if cached.image_embedding is not None and similarity_cache is not None:
        return sorted(
            unique_urls,
            key=lambda image_url: similarity_cache.get((cached.query.identifier, image_url), float("-inf")),
            reverse=True,
        )
    return ([fallback_image_url] if fallback_image_url else []) + [
        image_url for image_url in unique_urls if image_url != fallback_image_url
    ]


def cache_display_image_similarities(
    cached_rankings: list[CachedRankings],
    weights: list[float],
    place_images: dict[str, list[str]],
) -> dict[tuple[str, str], float]:
    """Score every displayed TourAPI image once for its query image."""
    similarity_cache: dict[tuple[str, str], float] = {}
    pending: list[tuple[CachedRankings, str]] = []
    seen: set[tuple[str, str]] = set()
    for cached in cached_rankings:
        if cached.image_embedding is None:
            continue
        for weight in weights:
            for result in fused_results(cached, weight):
                for image_url in place_images.get(result["content_id"], []):
                    key = (cached.query.identifier, image_url)
                    if key not in seen:
                        seen.add(key)
                        pending.append((cached, image_url))

    for index, (cached, image_url) in enumerate(pending, start=1):
        print(f"Ranking candidate images {index}/{len(pending)}", flush=True)
        try:
            response = requests.get(image_url, timeout=15)
            response.raise_for_status()
            with Image.open(BytesIO(response.content)) as image:
                image_embedding = create_image_embedding(image.convert("RGB"))
            similarity_cache[(cached.query.identifier, image_url)] = cosine_similarity(
                cached.image_embedding,
                image_embedding,
            )
        except (requests.RequestException, OSError, ValueError):
            similarity_cache[(cached.query.identifier, image_url)] = float("-inf")
    return similarity_cache


def find_local_matched_image_url(
    source_image_dir: Path | None,
    content_id: str,
    image_index: int | None,
) -> str | None:
    """Use the original indexed file when available, exactly like the Colab code."""
    if source_image_dir is None or image_index is None:
        return None
    for extension in (".jpg", ".jpeg", ".png", ".webp"):
        image_path = source_image_dir / content_id / f"{image_index}{extension}"
        if image_path.is_file():
            return image_path.resolve().as_uri()
    return None


def metrics(cached_rankings: list[CachedRankings], image_weight: float, top_k: int) -> dict[str, float]:
    top_1_hits = 0
    top_k_hits = 0
    reciprocal_rank_total = 0.0
    for cached in cached_rankings:
        results = fused_results(cached, image_weight)
        rank = next(
            (row["rank"] for row in results if row["content_id"] in cached.query.expected_content_ids),
            None,
        )
        if rank == 1:
            top_1_hits += 1
        if rank is not None and rank <= top_k:
            top_k_hits += 1
        if rank is not None:
            reciprocal_rank_total += 1.0 / rank

    count = len(cached_rankings)
    return {
        "image_weight": image_weight,
        "text_weight": 1.0 - image_weight,
        "top_1_accuracy": top_1_hits / count,
        f"recall_at_{top_k}": top_k_hits / count,
        "mrr": reciprocal_rank_total / count,
    }


def inspection_report(
    cached_rankings: list[CachedRankings],
    image_weight: float,
    place_images: dict[str, list[str]] | None = None,
    source_image_dir: Path | None = None,
    image_similarity_cache: dict[tuple[str, str], float] | None = None,
) -> dict[str, Any]:
    return {
        "image_weight": image_weight,
        "text_weight": 1.0 - image_weight,
        "queries": [
            {
                "id": cached.query.identifier,
                "image_path": str(cached.query.image_path) if cached.query.image_path else None,
                "text": cached.query.text,
                "results": fused_results(
                    cached,
                    image_weight,
                    place_images,
                    source_image_dir,
                    image_similarity_cache,
                ),
            }
            for cached in cached_rankings
        ],
    }


def fetch_candidate_images(content_ids: set[str]) -> dict[str, list[str]]:
    """Fetch source image lists once per place for matched-image thumbnails.

    Chroma preserves ``imageIndex`` but not its URL. Reconstructing the same
    representative-plus-detailImage2 list lets the report display the photo
    that actually produced the image-vector match.
    """
    images: dict[str, list[str]] = {}
    ordered_content_ids = sorted(content_ids)
    for index, content_id in enumerate(ordered_content_ids, start=1):
        print(f"Fetching TourAPI images {index}/{len(ordered_content_ids)}: {content_id}", flush=True)
        try:
            images[content_id] = fetch_place_search_image_urls(content_id)
        except Exception:
            images[content_id] = []
    return images


def render_html(report: dict[str, Any], output_path: Path) -> None:
    cards = []
    for profile in report["weight_profiles"]:
        cards.append(
            f"<h2>이미지 {profile['image_weight']:.0%} / 텍스트 {profile['text_weight']:.0%}</h2>"
        )
        for query in profile["queries"]:
            input_image = ""
            if query["image_path"]:
                input_image = f'<img class="query-image" src="{Path(query["image_path"]).as_uri()}" alt="입력 이미지">'
            cards.append(
                "<section>"
                f"<h3>{escape(query['id'])}</h3>{input_image}"
                f"<p>{escape(query['text'] or '')}</p><div class=\"results\">"
            )
            for result in query["results"]:
                image = result["image_url"]
                all_images_markup = "".join(
                    f'<img src="{escape(image_url, quote=True)}" alt="{escape(result["title"])}">'
                    for image_url in result["image_urls"]
                )
                thumbnail = (
                    f'<img src="{escape(image, quote=True)}" alt="{escape(result["title"])}">'
                    if image
                    else '<div class="missing">이미지 없음</div>'
                )
                cards.append(
                    "<article>"
                    f'<div class="place-images">{all_images_markup or thumbnail}</div>'
                    f"<strong>#{result['rank']} {escape(result['title'])}</strong>"
                    f"<small>{escape(result['content_id'])} · 융합 점수 {result['fusion_score']}</small>"
                    f"<small>이미지 순위: {result['image_rank'] or '-'} / 텍스트 순위: {result['text_rank'] or '-'}</small>"
                    "</article>"
                )
            cards.append("</div></section>")

    output_path.write_text(
        """<!doctype html><html lang=\"ko\"><meta charset=\"utf-8\"><title>SigLIP2 Fusion Report</title>
<style>
body{font-family:system-ui,sans-serif;margin:24px;background:#f6f7f8;color:#202124}h2{margin-top:42px}section{background:white;border-radius:12px;padding:18px;margin:16px 0}.query-image{width:160px;height:110px;object-fit:cover;border-radius:8px}.results{display:flex;flex-wrap:wrap;gap:12px}article{width:280px;display:grid;gap:6px}.place-images{display:flex;flex-wrap:wrap;gap:4px;max-height:270px;overflow:auto}.place-images img,.missing{height:84px;width:132px;object-fit:cover;border-radius:6px;background:#e8eaed}.missing{display:grid;place-items:center;color:#5f6368;width:100%;height:130px}small{color:#5f6368}
</style><body><h1>SigLIP2 이미지·텍스트 가중치 비교</h1>"""
        + "\n".join(cards)
        + "</body></html>",
        encoding="utf-8",
    )


def main() -> None:
    args = parse_arguments()
    weights = [float(value.strip()) for value in args.image_weights.split(",")]
    if any(weight < 0.0 or weight > 1.0 for weight in weights):
        raise ValueError("Each image weight must be between 0 and 1.")

    queries = load_dataset(args.dataset.resolve())
    source_image_dir = args.source_image_dir.resolve() if args.source_image_dir else None
    if source_image_dir is not None and not source_image_dir.is_dir():
        raise ValueError(f"Source image directory does not exist: {source_image_dir}")
    print("Loading ChromaDB and SigLIP2 model...", flush=True)
    startup()
    print("Model ready.", flush=True)
    cached_rankings = cache_rankings(queries)
    print("Calculating fusion profiles...", flush=True)
    content_ids = {
        row["content_id"]
        for weight in weights
        for cached in cached_rankings
        for row in fused_results(cached, weight)
    }
    place_images = {} if args.skip_place_images else fetch_candidate_images(content_ids)
    image_similarity_cache = (
        {} if args.skip_place_images else cache_display_image_similarities(cached_rankings, weights, place_images)
    )
    labelled = all(query.expected_content_ids for query in queries)
    report: dict[str, Any] = {
        "query_count": len(queries),
        "top_k": args.top_k,
        "weight_profiles": [
            inspection_report(cached_rankings, weight, place_images, source_image_dir, image_similarity_cache)
            for weight in weights
        ],
    }
    if labelled:
        report["metrics"] = [metrics(cached_rankings, weight, args.top_k) for weight in weights]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.skip_place_images:
        render_html(report, args.html_output)
        print(f"Visual report: {args.html_output.resolve()}")


if __name__ == "__main__":
    main()
