from sqlalchemy.orm import Session

from app.auth.entities.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_naver_id(self, naver_id: str) -> User | None:
        """네이버 ID로 사용자 조회"""
        return (
            self.db.query(User)
            .filter(User.naver_id == naver_id)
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
        naver_id: str,
        nickname: str,
        profile_image: str | None,
    ) -> User:
        """새 사용자 생성"""

        user = User(
            naver_id=naver_id,
            nickname=nickname,
            profile_image=profile_image,
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user