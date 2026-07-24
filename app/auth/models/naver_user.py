from pydantic import BaseModel

class NaverUser(BaseModel):
    naver_id: str
    nickname: str
    profile_image: str | None = None