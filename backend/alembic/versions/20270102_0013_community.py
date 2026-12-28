"""Add public community posts, reactions, comments, and direct messages."""

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision = "20270102_0013"
down_revision = "20270101_0012"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "community_posts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("author_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("work_id", sa.Uuid(), sa.ForeignKey("works.id", ondelete="CASCADE")),
        sa.Column("source_id", sa.Uuid(), sa.ForeignKey("sources.id", ondelete="CASCADE")),
        sa.Column("work_kind", sa.String(16)),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("data", JSONB()),
        sa.Column("allow_download", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("kind IN ('work', 'material')", name="ck_community_posts_kind"),
        sa.CheckConstraint(
            "(kind = 'work' AND work_id IS NOT NULL AND source_id IS NULL) OR "
            "(kind = 'material' AND source_id IS NOT NULL AND work_id IS NULL)",
            name="ck_community_posts_asset",
        ),
    )
    op.create_index("ix_community_posts_created_at", "community_posts", ["created_at"])
    op.create_index("ix_community_posts_author_created", "community_posts", ["author_id", "created_at"])
    op.create_table(
        "community_comments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("post_id", sa.Uuid(), sa.ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_community_comments_post_created", "community_comments", ["post_id", "created_at"])
    for table in ("community_likes", "community_favorites"):
        op.create_table(
            table,
            sa.Column("id", sa.Uuid(), primary_key=True),
            sa.Column("post_id", sa.Uuid(), sa.ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )
        op.create_index(f"uq_{table}_post_user", table, ["post_id", "user_id"], unique=True)
    op.create_table(
        "direct_messages",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("sender_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recipient_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_direct_messages_thread_created", "direct_messages", ["sender_id", "recipient_id", "created_at"]
    )


def downgrade():
    op.drop_table("direct_messages")
    op.drop_table("community_favorites")
    op.drop_table("community_likes")
    op.drop_table("community_comments")
    op.drop_table("community_posts")
