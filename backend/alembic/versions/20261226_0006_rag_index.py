"""Add RAG indexing state and searchable source chunks.

Revision ID: 20261226_0006
Revises: 20261126_0005
"""

from collections.abc import Sequence

import pgvector.sqlalchemy
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261226_0006"
down_revision: str | Sequence[str] | None = "20261126_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("sources", sa.Column("title", sa.String(255), nullable=True))
    op.execute("UPDATE sources SET title = filename WHERE title IS NULL")
    op.alter_column("sources", "title", existing_type=sa.String(255), nullable=False)

    op.add_column(
        "sources",
        sa.Column("kind", sa.String(16), nullable=False, server_default="fact"),
    )
    op.add_column(
        "sources",
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
    )
    op.add_column(
        "sources",
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column("sources", sa.Column("sha256", sa.String(64), nullable=True))
    op.add_column("sources", sa.Column("error", sa.String(500), nullable=True))
    op.add_column(
        "sources",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )

    # Existing library rows predate vector indexing. Mark them retryable instead
    # of leaving them permanently pending without a queued task.
    op.execute(
        "UPDATE sources SET status = 'failed', "
        "error = '升级后请重试索引以生成检索片段' WHERE status = 'pending'"
    )

    op.create_table(
        "source_chunks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "source_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("sources.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("section", sa.String(255), nullable=True),
        sa.Column(
            "context_before", sa.Text(), nullable=False, server_default=""
        ),
        sa.Column("context_after", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "origin", sa.String(16), nullable=False, server_default="document"
        ),
        sa.Column("extraction_model", sa.String(128), nullable=True),
        sa.Column("start_offset", sa.Integer(), nullable=False),
        sa.Column("end_offset", sa.Integer(), nullable=False),
        sa.Column("source_version", sa.Integer(), nullable=False),
        sa.Column("embedding_model", sa.String(128), nullable=False),
        sa.Column(
            "embedding", pgvector.sqlalchemy.Vector(768), nullable=False
        ),
    )
    op.create_index(
        "ix_source_chunks_user_source",
        "source_chunks",
        ["user_id", "source_id"],
    )
    op.create_index(
        "ix_source_chunks_source_ordinal",
        "source_chunks",
        ["source_id", "ordinal"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_source_chunks_source_ordinal", table_name="source_chunks")
    op.drop_index("ix_source_chunks_user_source", table_name="source_chunks")
    op.drop_table("source_chunks")
    op.drop_column("sources", "updated_at")
    op.drop_column("sources", "error")
    op.drop_column("sources", "sha256")
    op.drop_column("sources", "version")
    op.drop_column("sources", "status")
    op.drop_column("sources", "kind")
    op.drop_column("sources", "title")