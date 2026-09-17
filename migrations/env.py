from alembic import context
from sqlalchemy import create_engine, event

from app.auth.core.user_db import Base, enable_sqlite_foreign_keys
from app.auth.entities.naver_auth_transaction import NaverLoginExchange, NaverOAuthState  # noqa: F401
from app.auth.entities.user import User  # noqa: F401
from app.auth.entities.user_travel import (  # noqa: F401
    CommentLike,
    PlaceLike,
    RouteDestination,
    SavedPlace,
    SearchHistory,
    TravelComment,
    TravelRoute,
    VisitedPlace,
)


def run(connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


provided_connection = context.config.attributes.get("connection")
if provided_connection is not None:
    run(provided_connection)
else:
    from app.core.config import DATABASE_URL

    migration_engine = create_engine(DATABASE_URL)
    if migration_engine.dialect.name == "sqlite":
        event.listen(migration_engine, "connect", enable_sqlite_foreign_keys)
    with migration_engine.begin() as connection:
        run(connection)
