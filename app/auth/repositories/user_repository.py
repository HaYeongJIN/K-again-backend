from datetime import datetime

from sqlalchemy.orm import Session

from app.auth.entities.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_provider_and_social_id(
        self,
        provider: str,
        social_id: str,
    ) -> User | None:
        """Provider와 Social ID로 사용자 조회"""

        return (
            self.db.query(User)
            .filter(
                User.provider == provider,
                User.social_id == social_id,
            )
            .first()
        )

    def find_by_id(self, user_id: int) -> User | None:
        """PK로 사용자 조회"""
        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    def create_user(
        self,
        provider: str,
        social_id: str,
        email: str | None,
        nickname: str,
        profile_image: str | None,
    ) -> User:
        """새 사용자 생성"""

        user = User(
            provider=provider,
            social_id=social_id,
            email=email,
            nickname=nickname,
            profile_image=profile_image,
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def update_user(
        self,
        user: User,
        email: str | None,
        nickname: str,
        profile_image: str | None,
    ) -> User:

        user.email = email
        user.nickname = nickname
        user.profile_image = profile_image

        self.db.commit()
        self.db.refresh(user)

        return user

    def record_required_consents(
        self,
        user: User,
        consent_version: str,
    ) -> User:
        agreed_at = datetime.utcnow()
        user.consent_version = consent_version
        user.terms_of_service_agreed_at = agreed_at
        user.privacy_policy_agreed_at = agreed_at

        self.db.commit()
        self.db.refresh(user)
        return user
