import httpx

from app.auth.models.naver_user import NaverUser
from app.core.config import (
    NAVER_CLIENT_ID,
    NAVER_CLIENT_SECRET,
    NAVER_REDIRECT_URI,
)


class NaverService:
    USER_INFO_URL = "https://openapi.naver.com/v1/nid/me"
    TOKEN_URL = "https://nid.naver.com/oauth2.0/token"

    async def get_user_info(
        self,
        access_token: str,
    ) -> NaverUser:

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.USER_INFO_URL,
                headers=headers,
            )

        response.raise_for_status()

        data = response.json()

        if data.get("resultcode") != "00":
            raise ValueError(
                "네이버 사용자 정보를 가져오지 못했습니다."
            )

        profile = data["response"]

        return NaverUser(
            naver_id=profile["id"],
            email=profile.get("email"),
            nickname=profile["nickname"],
            profile_image=profile.get("profile_image"),
        )

    async def get_access_token(
        self,
        code: str,
        state: str,
    ) -> str:

        params = {
            "grant_type": "authorization_code",
            "client_id": NAVER_CLIENT_ID,
            "client_secret": NAVER_CLIENT_SECRET,
            "code": code,
            "state": state,
            "redirect_uri": NAVER_REDIRECT_URI,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_URL,
                params=params,
            )

        response.raise_for_status()

        data = response.json()

        access_token = data.get("access_token")

        if access_token is None:
            raise ValueError(
                "네이버 Access Token 발급에 실패했습니다."
            )

        return access_token