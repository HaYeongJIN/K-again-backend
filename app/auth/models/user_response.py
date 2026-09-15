from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    provider: str
    social_id: str
    nickname: str
    email: str | None
    profile_image: str | None = None
    requires_consent: bool
