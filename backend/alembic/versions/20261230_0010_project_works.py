"""Group articles, diagrams and guides into private projects."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "20261230_0010"
down_revision = "20261229_0009"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("title", sa.String(100), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_projects_user_id", "projects", ["user_id"])
    op.add_column(
        "works",
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="RESTRICT"),
            nullable=True,
        ),
    )
    op.create_index("ix_works_project_id", "works", ["project_id"])
    op.add_column(
        "works", sa.Column("kind", sa.String(16), server_default="article", nullable=False)
    )
    op.add_column("works", sa.Column("data", postgresql.JSONB(), nullable=True))


def downgrade():
    op.drop_column("works", "data")
    op.drop_column("works", "kind")
    op.drop_index("ix_works_project_id", table_name="works")
    op.drop_column("works", "project_id")
    op.drop_table("projects")
