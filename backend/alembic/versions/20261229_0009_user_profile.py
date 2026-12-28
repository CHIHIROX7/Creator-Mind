"""Add private user profile fields."""

import sqlalchemy as sa

from alembic import op

revision = "20261229_0009"
down_revision = "20261228_0008"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("display_name", sa.String(60), nullable=True))
    op.add_column("users", sa.Column("avatar_data", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("users", "avatar_data")
    op.drop_column("users", "display_name")
