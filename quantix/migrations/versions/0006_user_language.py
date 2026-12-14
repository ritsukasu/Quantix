"""Interface language saved per account.

Revision ID: 0006
Revises: 0005
"""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("users")}
    if "language" not in columns:
        op.add_column(
            "users",
            sa.Column("language", sa.String(), server_default="", nullable=False),
        )


def downgrade() -> None:
    op.drop_column("users", "language")
