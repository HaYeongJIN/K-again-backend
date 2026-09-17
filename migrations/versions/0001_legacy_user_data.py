"""Adopt the user-data schema used before travel routes and community data."""

from alembic import op
import sqlalchemy as sa


revision = "0001_legacy_user_data"
down_revision = None
branch_labels = None
depends_on = None


def legacy_metadata() -> sa.MetaData:
    metadata = sa.MetaData()
    sa.Table(
        "users", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("provider", sa.String(20), nullable=False),
        sa.Column("social_id", sa.String(100), nullable=False, unique=True),
        sa.Column("email", sa.String(255)),
        sa.Column("nickname", sa.String(50), nullable=False),
        sa.Column("profile_image", sa.String(255)),
        sa.Column("consent_version", sa.String(32)),
        sa.Column("terms_of_service_agreed_at", sa.DateTime),
        sa.Column("privacy_policy_agreed_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )
    sa.Table(
        "naver_oauth_states", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("value", sa.String(128), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime, nullable=False),
    )
    sa.Table(
        "naver_login_exchanges", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String(128), nullable=False, unique=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("expires_at", sa.DateTime, nullable=False),
    )
    sa.Table(
        "saved_places", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content_id", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.UniqueConstraint("user_id", "content_id"),
    )
    sa.Table(
        "visited_places", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content_id", sa.String(32), nullable=False),
        sa.Column("visited_at", sa.Date, nullable=False),
        sa.Column("note", sa.Text),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.UniqueConstraint("user_id", "content_id"),
    )
    sa.Table(
        "search_histories", metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("result_content_ids_json", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )
    return metadata


def upgrade() -> None:
    connection = op.get_bind()
    metadata = legacy_metadata()
    inspector = sa.inspect(connection)
    existing = set(inspector.get_table_names()) - {"alembic_version"}
    if not existing:
        metadata.create_all(connection)
        return

    expected = set(metadata.tables)
    missing = expected - existing
    if missing:
        raise RuntimeError(
            "Legacy schema is incomplete; migration stopped without changing data. "
            f"Missing tables: {', '.join(sorted(missing))}."
        )
    for table_name, table in metadata.tables.items():
        actual_columns = {column["name"] for column in inspector.get_columns(table_name)}
        expected_columns = set(table.c.keys())
        if actual_columns != expected_columns:
            raise RuntimeError(
                f"Unexpected columns in {table_name}; migration stopped without changing data."
            )


def downgrade() -> None:
    raise RuntimeError("Destructive downgrade is disabled. Restore a verified backup instead.")
