from sqlalchemy.orm import Session

from app.auth.services.google_service import GoogleService
from app.auth.core.jwt import create_access_token
from app.auth.models.login_response import LoginResponse
from app.auth.repositories.user_repository import UserRepository
from app.auth.services.naver_service import NaverService
from app.auth.models.user_response import UserResponse

class AuthService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)
        self.naver_service = NaverService()
        self.google_service = GoogleService()
        
    async def login_naver(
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

        # 3. DB 조회
        user = self.user_repository.find_by_provider_and_social_id(
            provider="NAVER",
            social_id=naver_user.naver_id,
        )

        # 4. 신규 회원이면 생성
        if user is None:
            user = self.user_repository.create_user(
                provider="NAVER",
                social_id=naver_user.naver_id,
                email=naver_user.email,
                nickname=naver_user.nickname,
                profile_image=naver_user.profile_image,
            )
        else:

            user = self.user_repository.update_user(
                user=user,
                email=naver_user.email,
                nickname=naver_user.nickname,
                profile_image=naver_user.profile_image,
            )
            
        # 5. JWT 생성
        jwt_token = create_access_token(
            {
                "user_id": user.id,
                "provider": user.provider,
                "social_id": user.social_id,
            }
        )

        # 6. 응답
        return LoginResponse(
            access_token=jwt_token,
            token_type="Bearer",
        )

    async def login_google(
        self,
        id_token: str,
    ) -> LoginResponse:

        google_user = await self.google_service.verify_id_token(id_token)

        user = self.user_repository.find_by_provider_and_social_id(
            provider="GOOGLE",
            social_id=google_user.google_id,
        )

        if user is None:
            user = self.user_repository.create_user(
                provider="GOOGLE",
                social_id=google_user.google_id,
                email=google_user.email,
                nickname=google_user.nickname,
                profile_image=google_user.profile_image,
            )

        jwt_token = create_access_token(
            {
                "user_id": user.id,
                "provider": user.provider,
                "social_id": user.social_id,
            }
        )

        return LoginResponse(
            access_token=jwt_token,
            token_type="Bearer",
        )

    async def get_current_user(
        self,
        user_id: int,
    ) -> UserResponse:

        user = self.user_repository.find_by_id(user_id)

        if user is None:
            raise ValueError("사용자를 찾을 수 없습니다.")

        return UserResponse(
            id=user.id,
            provider=user.provider,
            social_id=user.social_id,
            nickname=user.nickname,
            email=user.email,
            profile_image=user.profile_image,
        )