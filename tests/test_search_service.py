import unittest
from unittest.mock import patch

from app.models.search_response import SearchResult
from app.services.search_service import _search, merge_ranked_results, rerank_image_candidates_with_text


def result(content_id: str, rank: int, distance: float = 0.1) -> SearchResult:
    return SearchResult(
        rank=rank,
        content_id=content_id,
        title=content_id,
        address="",
        distance=distance,
    )


class MergeRankedResultsTest(unittest.TestCase):
    def test_repeated_place_receives_combined_rrf_score(self):
        merged = merge_ranked_results(
            [result("scene-match", 2), result("image-only", 1)],
            [result("scene-match", 2), result("text-only", 1)],
        )

        self.assertEqual([item.content_id for item in merged], ["scene-match", "image-only", "text-only"])
        self.assertEqual(merged[0].distance, 0.1)

    def test_weight_can_prioritize_one_ranking(self):
        merged = merge_ranked_results(
            [result("image-choice", 1), result("text-choice", 2)],
            [result("text-choice", 1), result("image-choice", 2)],
            weights=[0.8, 0.2],
        )

        self.assertEqual([item.content_id for item in merged], ["image-choice", "text-choice"])

    def test_invalid_weights_are_rejected(self):
        with self.assertRaises(ValueError):
            merge_ranked_results([result("a", 1)], weights=[0.5, 0.5])


class SearchResultMetadataTest(unittest.TestCase):
    def test_image_index_is_preserved_from_chroma_metadata(self):
        class Collection:
            def query(self, **_kwargs):
                return {
                    "ids": [["123_4"]],
                    "metadatas": [[{"contentId": "123", "imageIndex": 4, "title": "Test"}]],
                    "distances": [[0.2]],
                }

        results = _search(Collection(), [0.1])
        self.assertEqual(results[0].image_index, 4)


class ImageTextRerankingTest(unittest.TestCase):
    @patch("app.services.search_service.get_text_embeddings")
    def test_text_can_rerank_image_candidates_within_their_set(self, get_text_embeddings):
        get_text_embeddings.return_value = {
            "image-first": [1.0, 0.0],
            "text-helped": [0.0, 1.0],
        }
        results = rerank_image_candidates_with_text(
            [result("image-first", 1, 0.1), result("text-helped", 2, 0.11)],
            [0.0, 1.0],
            image_weight=0.9,
        )

        self.assertEqual([item.content_id for item in results], ["text-helped", "image-first"])


if __name__ == "__main__":
    unittest.main()
