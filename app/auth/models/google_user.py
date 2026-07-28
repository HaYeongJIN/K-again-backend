from pydantic import BaseModel


class GoogleUser(BaseModel):
    google_id: str
    email: str
    nickname: str
    profile_image: str | None = None