"""Store the material indexing queue and searchable chunks.

Revision ID: 20261130_0006
Revises: 20261126_0005
"""

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

from alembic import op

revision = "20261130_0006"
down_revision = "20261126_0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "sources",
        sa.Column("index_status", sa.String(16), nullable=False, server_default="pending"),
    )
    op.add_column("sources", sa.Column("index_error", sa.String(200), nullable=True))
    op.add_column(
        "sources", sa.Column("index_attempts", sa.Integer(), nullable=False, server_default="0")
    )
    op.add_column(
        "sources",
        sa.Column(
            "next_index_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_check_constraint(
        "ck_sources_index_status", "sources", "index_status IN ('pending', 'ready', 'failed')"
    )
    op.create_index("ix_sources_index_queue", "sources", ["index_status", "next_index_at", "id"])
    op.create_table(
        "source_chunks",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "source_id", sa.Uuid(), sa.ForeignKey("sources.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("section", sa.String(255), nullable=True),
        sa.Column("context_before", sa.Text(), nullable=False),
        sa.Column("context_after", sa.Text(), nullable=False),
        sa.Column("start_offset", sa.Integer(), nullable=False),
        sa.Column("end_offset", sa.Integer(), nullable=False),
        sa.Column("embedding_model", sa.String(128), nullable=False),
        sa.Column("embedding", Vector(768), nullable=False),
        sa.UniqueConstraint("source_id", "ordinal", name="uq_source_chunks_ordinal"),
    )


def downgrade() -> None:
    op.drop_table("source_chunks")
    op.drop_index("ix_sources_index_queue", table_name="sources")
    op.drop_constraint("ck_sources_index_status", "sources", type_="check")
    op.drop_column("sources", "next_index_at")
    op.drop_column("sources", "index_attempts")
    op.drop_column("sources", "index_error")
    op.drop_column("sources", "index_status")
