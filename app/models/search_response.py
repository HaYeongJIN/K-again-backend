from pydantic import BaseModel


class SearchResult(BaseModel):
    rank: int
    content_id: str
    title: str
    address: str
    distance: float
    # Image collection results retain the matched source-image position.
    image_index: int | None = None

    overview: str | None = None
    image: str | None = None
    homepage: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    content_type_id: str | None = None
    address_detail: str | None = None
    telephone: str | None = None


class SearchResponse(BaseModel):
    success: bool
    count: int
    results: list[SearchResult]
