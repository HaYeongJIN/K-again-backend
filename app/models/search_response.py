from pydantic import BaseModel


class SearchResult(BaseModel):
    rank: int
    content_id: str
    title: str
    address: str
    distance: float

    overview: str | None = None
    image: str | None = None
    homepage: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class SearchResponse(BaseModel):
    success: bool
    count: int
    results: list[SearchResult] 