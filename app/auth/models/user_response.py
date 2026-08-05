from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    provider: str
    social_id: str
    nickname: str
    email: str
    profile_image: str | None = None