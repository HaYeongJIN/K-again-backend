from google.auth.transport import requests
from google.oauth2 import id_token

from app.auth.models.google_user import GoogleUser
from app.core.config import GOOGLE_CLIENT_ID


class GoogleService:

    async def verify_id_token(
        self,
        token: str,
    ) -> GoogleUser:

        id_info = id_token.verify_oauth2_token(
            token,
            requests.Request(),
            GOOGLE_CLIENT_ID,
        )

        return GoogleUser(
            google_id=id_info["sub"],
            email=id_info["email"],
            nickname=id_info.get("name", ""),
            profile_image=id_info.get("picture"),
        )