"""Payment gateway checkout session id on orders.

Revision ID: 0005
Revises: 0004
"""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("orders")}
    if "gateway_id" not in columns:
        op.add_column(
            "orders",
            sa.Column("gateway_id", sa.String(), server_default="", nullable=False),
        )


def downgrade() -> None:
    op.drop_column("orders", "gateway_id")
