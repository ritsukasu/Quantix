"""Lets an admin suspend an account.

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("users")}
    if "suspended" not in columns:
        op.add_column(
            "users",
            sa.Column(
                "suspended", sa.Boolean(), server_default=sa.false(), nullable=False
            ),
        )


def downgrade() -> None:
    op.drop_column("users", "suspended")
