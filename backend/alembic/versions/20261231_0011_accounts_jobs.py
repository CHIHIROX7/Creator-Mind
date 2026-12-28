"""Add roles and persisted creation jobs."""

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision = "20261231_0011"
down_revision = "20261230_0010"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("role", sa.String(10), nullable=False, server_default="user"))
    # The old CLI only initialized a single local account.
    op.execute("UPDATE users SET role='admin' WHERE (SELECT count(*) FROM users)=1")
    op.create_table(
        "creation_jobs",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column(
            "user_id", sa.Uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("request_id", sa.Uuid, nullable=False),
        sa.Column("payload", JSONB, nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("current_step", sa.String(32), nullable=False),
        sa.Column("attempt", sa.Integer, nullable=False),
        sa.Column("result", JSONB),
        sa.Column("error_message", sa.String),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("user_id", "request_id", name="uq_job_request"),
    )


def downgrade():
    op.drop_table("creation_jobs")
    op.drop_column("users", "role")
