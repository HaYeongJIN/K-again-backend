from sqlalchemy import inspect, text

from app.auth.core.user_db import Base, engine

# 엔티티를 import 해야 Base가 User 테이블을 인식합니다.
from app.auth.entities.user import User  # noqa: F401
from app.auth.entities.naver_auth_transaction import (  # noqa: F401
    NaverLoginExchange,
    NaverOAuthState,
)
from app.auth.entities.user_travel import (  # noqa: F401
    SavedPlace,
    SearchHistory,
    VisitedPlace,
)


def init_db():
    Base.metadata.create_all(bind=engine)
    _migrate_user_consent_columns()


def _migrate_user_consent_columns() -> None:
    columns = {column["name"] for column in inspect(engine).get_columns("users")}
    additions = {
        "consent_version": "VARCHAR(32)",
        "terms_of_service_agreed_at": "DATETIME",
        "privacy_policy_agreed_at": "DATETIME",
    }
    with engine.begin() as connection:
        for name, definition in additions.items():
            if name not in columns:
                connection.execute(
                    text(f"ALTER TABLE users ADD COLUMN {name} {definition}"),
                )
