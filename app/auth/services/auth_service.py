from sqlalchemy.orm import Session

from app.auth.core.jwt import create_access_token
from app.auth.models.login_response import LoginResponse
from app.auth.models.user_response import UserResponse
from app.auth.repositories.auth_transaction_repository import AuthTransactionRepository
from app.auth.repositories.user_repository import UserRepository
from app.auth.services.google_service import GoogleService
from app.auth.services.naver_service import NaverService
from app.core.config import (
    LOGIN_EXCHANGE_EXPIRE_SECONDS,
    NAVER_OAUTH_STATE_EXPIRE_SECONDS,
)

CURRENT_CONSENT_VERSION = "2026-09"


class AuthService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)
        self.auth_transactions = AuthTransactionRepository(db)
        self.naver_service = NaverService()
        self.google_service = GoogleService()

    def create_naver_login_state(self, client: str = "android") -> str:
        return self.auth_transactions.issue_naver_state(
            expires_in_seconds=NAVER_OAUTH_STATE_EXPIRE_SECONDS,
            client=client,
        )

    async def complete_naver_oauth(self, code: str, state: str) -> str:
        if not self.auth_transactions.consume_naver_state(state):
            raise ValueError("Naver OAuth state is invalid or expired.")

        provider_access_token = await self.naver_service.get_access_token(code, state)
        naver_user = await self.naver_service.get_user_info(provider_access_token)
        user = self.user_repository.find_by_provider_and_social_id(
            provider="NAVER",
            social_id=naver_user.naver_id,
        )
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

        return self.auth_transactions.issue_naver_exchange_code(
            user_id=user.id,
            expires_in_seconds=LOGIN_EXCHANGE_EXPIRE_SECONDS,
        )

    async def exchange_naver_login_code(self, code: str) -> LoginResponse:
        user_id = self.auth_transactions.consume_naver_exchange_code(code)
        if user_id is None:
            raise ValueError("Naver login exchange code is invalid or expired.")

        user = self.user_repository.find_by_id(user_id)
        if user is None:
            raise ValueError("Authenticated user was not found.")

        return self._create_login_response(user.id, user.provider, user.social_id)

    async def login_google(self, id_token: str) -> LoginResponse:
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

        return self._create_login_response(user.id, user.provider, user.social_id)

    async def get_current_user(self, user_id: int) -> UserResponse:
        user = self.user_repository.find_by_id(user_id)
        if user is None:
            raise ValueError("Authenticated user was not found.")

        return self._to_user_response(user)

    async def record_required_consents(
        self,
        user_id: int,
    ) -> UserResponse:
        user = self.user_repository.find_by_id(user_id)
        if user is None:
            raise ValueError("Authenticated user was not found.")

        return self._to_user_response(
            self.user_repository.record_required_consents(
                user,
                CURRENT_CONSENT_VERSION,
            ),
        )

    @staticmethod
    def _to_user_response(user) -> UserResponse:
        return UserResponse(
            id=user.id,
            provider=user.provider,
            social_id=user.social_id,
            nickname=user.nickname,
            email=user.email,
            profile_image=user.profile_image,
            requires_consent=(
                user.terms_of_service_agreed_at is None
                or user.privacy_policy_agreed_at is None
                or user.consent_version != CURRENT_CONSENT_VERSION
            ),
        )

    @staticmethod
    def _create_login_response(
        user_id: int,
        provider: str,
        social_id: str,
    ) -> LoginResponse:
        jwt_token = create_access_token(
            {
                "user_id": user_id,
                "provider": provider,
                "social_id": social_id,
            }
        )
        return LoginResponse(access_token=jwt_token, token_type="Bearer")
