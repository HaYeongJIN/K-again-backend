from pydantic import BaseModel


class PlaceDetail(BaseModel):
    content_id: str
    title: str
    overview: str | None = None
    address: str | None = None
    image: str | None = None
    homepage: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class PlaceResponse(BaseModel):
    success: bool
    place: PlaceDetail