from sqlalchemy.orm import Session

from app.auth.core.jwt import create_access_token
from app.auth.models.login_response import LoginResponse
from app.auth.repositories.user_repository import UserRepository
from app.auth.services.naver_service import NaverService


class AuthService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)
        self.naver_service = NaverService()

    async def login(
        self,
        code: str,
        state: str,
    ) -> LoginResponse:
        # 1. Authorization Code → Access Token
        access_token = await self.naver_service.get_access_token(
            code,
            state,
        )

        # 2. Access Token으로 사용자 정보 조회
        naver_user = await self.naver_service.get_user_info(
            access_token
        )

        naver_user = await self.naver_service.get_user_info(
            access_token
        )

        # 2. DB 조회
        user = self.user_repository.find_by_naver_id(
            naver_user.naver_id
        )

        # 3. 신규 회원이면 생성
        if user is None:
            user = self.user_repository.create_user(
                naver_id=naver_user.naver_id,
                nickname=naver_user.nickname,
                profile_image=naver_user.profile_image,
            )

        # 4. JWT 생성
        jwt_token = create_access_token(
            {
                "user_id": user.id,
                "naver_id": user.naver_id,
            }
        )

        # 5. 응답
        return LoginResponse(
            access_token=jwt_token,
            token_type="Bearer",
        )