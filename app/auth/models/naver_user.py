from pydantic import BaseModel

class NaverUser(BaseModel):
    naver_id: str
    email: str | None = None
    nickname: str
    profile_image: str | None = None