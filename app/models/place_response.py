from typing import Literal

from pydantic import BaseModel, Field


class PlaceDetail(BaseModel):
    contentId: str

    contentTypeId: str | None = None

    title: str = ""

    addr1: str = ""
    addr2: str = ""

    firstImage: str = ""
    firstImage2: str = ""

    mapX: float | None
    mapY: float | None

    overview: str = ""

    tel: str = ""

    homepage: str = ""


class PlaceResponse(BaseModel):
    success: bool
    place: PlaceDetail


class PlaceBatchRequest(BaseModel):
    content_ids: list[str] = Field(min_length=1, max_length=10)


class PlaceBatchResponse(BaseModel):
    success: bool
    places: list[PlaceDetail] = Field(max_length=10)
    failedContentIds: list[str] = Field(max_length=10)


class EnrichedPlaceDetail(PlaceDetail):
    imageUrls: list[str] = Field(default_factory=list, max_length=102)
    operatingHours: str | None = None
    restDate: str | None = None
    parking: str | None = None
    usageFee: str | None = None


class EnrichedPlaceResponse(BaseModel):
    success: bool
    place: EnrichedPlaceDetail
    failedEnrichments: list[Literal["intro", "images"]] = Field(max_length=2)


class NearbyPlace(BaseModel):
    contentId: str
    title: str
    address: str
    imageUrl: str | None = None
    longitude: float
    latitude: float
    category: Literal["restaurant", "amenity", "attraction", "culture"]
    telephone: str | None = None
    distanceMeters: int | None = None


class NearbyPlacesResponse(BaseModel):
    success: bool
    places: list[NearbyPlace] = Field(max_length=10)
