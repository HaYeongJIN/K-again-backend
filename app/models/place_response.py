from pydantic import BaseModel


from pydantic import BaseModel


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