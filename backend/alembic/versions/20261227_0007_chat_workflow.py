"""Persist chat request identifiers and workflow evidence alongside messages."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "20261227_0007"
down_revision = "20261226_0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("messages", sa.Column("request_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("messages", sa.Column("workflow_result", postgresql.JSONB(), nullable=True))
    op.create_unique_constraint(
        "uq_messages_chat_request", "messages", ["conversation_id", "request_id", "role"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_messages_chat_request", "messages", type_="unique")
    op.drop_column("messages", "workflow_result")
    op.drop_column("messages", "request_id")
