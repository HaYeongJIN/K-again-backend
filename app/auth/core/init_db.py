from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from app.auth.core.user_db import engine


def init_db() -> None:
    """Refuse to start against a schema that has not been migrated.

    Schema changes are deliberately performed with ``alembic upgrade head``
    before deployment. Startup must never mutate an operator's database.
    """
    project_root = Path(__file__).resolve().parents[3]
    config = Config(str(project_root / "alembic.ini"))
    script = ScriptDirectory.from_config(config)
    expected_revision = script.get_current_head()
    with engine.connect() as connection:
        current_revision = MigrationContext.configure(connection).get_current_revision()
    if current_revision != expected_revision:
        raise RuntimeError(
            "Database migration required. Back up the database, then run "
            "`python -m alembic upgrade head` before starting the server."
        )
