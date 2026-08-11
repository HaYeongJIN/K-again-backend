from app.auth.core.user_db import Base, engine

# 엔티티를 import 해야 Base가 User 테이블을 인식합니다.
from app.auth.entities.user import User  # noqa: F401
from app.auth.entities.naver_auth_transaction import (  # noqa: F401
    NaverLoginExchange,
    NaverOAuthState,
)


def init_db():
    Base.metadata.create_all(bind=engine)
