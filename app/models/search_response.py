from pydantic import BaseModel


class SearchResult(BaseModel):
    rank: int
    content_id: str
    title: str
    address: str
    distance: float


class SearchResponse(BaseModel):
    success: bool
    count: int
    results: list[SearchResult]