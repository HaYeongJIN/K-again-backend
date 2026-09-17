"""Add search context, travel routes, and social/community data."""

from alembic import op
import sqlalchemy as sa


revision = "0002_travel_community"
down_revision = "0001_legacy_user_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("search_histories", sa.Column("query_text", sa.String(1000), nullable=True))
    op.add_column("search_histories", sa.Column("query_kind", sa.String(20), nullable=True))
    op.create_table(
        "travel_routes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(100), nullable=False),
        sa.Column("start_date", sa.Date),
        sa.Column("end_date", sa.Date),
        sa.Column("is_completed", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("record_body", sa.Text),
        sa.Column("visibility", sa.String(10), nullable=False, server_default="private"),
        sa.Column("first_published_at", sa.DateTime),
        sa.Column("revision", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.CheckConstraint("visibility IN ('private', 'public')", name="ck_route_visibility"),
        sa.CheckConstraint("revision >= 0", name="ck_route_revision"),
    )
    op.create_index("ix_travel_routes_user_id", "travel_routes", ["user_id"])
    op.create_index("ix_routes_publication", "travel_routes", ["visibility", "first_published_at", "id"])
    op.create_table(
        "route_destinations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("travel_route_id", sa.Integer, sa.ForeignKey("travel_routes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_id", sa.String(20), nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("note", sa.Text),
        sa.Column("planned_date", sa.Date),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.UniqueConstraint("travel_route_id", "content_id", name="uq_route_destinations_route_content"),
        sa.UniqueConstraint("travel_route_id", "position", name="uq_route_destinations_route_position"),
    )
    op.create_index("ix_route_destinations_travel_route_id", "route_destinations", ["travel_route_id"])
    op.create_table(
        "place_likes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_id", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.UniqueConstraint("user_id", "content_id", name="uq_place_likes_user_content"),
    )
    op.create_index("ix_place_likes_user_id", "place_likes", ["user_id"])
    op.create_index("ix_place_likes_content", "place_likes", ["content_id"])
    op.create_table(
        "travel_comments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("travel_route_id", sa.Integer, sa.ForeignKey("travel_routes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("body", sa.Text),
        sa.Column("client_request_id", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
        sa.Column("deleted_at", sa.DateTime),
        sa.UniqueConstraint("user_id", "client_request_id", name="uq_comments_user_request"),
    )
    op.create_index("ix_travel_comments_user_id", "travel_comments", ["user_id"])
    op.create_index("ix_comments_route_created", "travel_comments", ["travel_route_id", "created_at", "id"])
    op.create_table(
        "comment_likes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("comment_id", sa.Integer, sa.ForeignKey("travel_comments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.UniqueConstraint("user_id", "comment_id", name="uq_comment_likes_user_comment"),
    )
    op.create_index("ix_comment_likes_user_id", "comment_likes", ["user_id"])
    op.create_index("ix_comment_likes_comment", "comment_likes", ["comment_id"])


def downgrade() -> None:
    raise RuntimeError("This revision contains user records. Restore a verified backup instead.")
