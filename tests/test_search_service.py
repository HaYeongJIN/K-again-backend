import unittest

from app.models.search_response import SearchResult
from app.services.search_service import merge_ranked_results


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


if __name__ == "__main__":
    unittest.main()
