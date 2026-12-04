"""Stock movement history.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op
from sqlmodel import SQLModel

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    tables = [t for t in SQLModel.metadata.sorted_tables if t.name == "stock_movements"]
    SQLModel.metadata.create_all(bind, tables=tables, checkfirst=True)
    if bind.dialect.name == "postgresql":
        op.execute(sa.text('ALTER TABLE "stock_movements" ENABLE ROW LEVEL SECURITY'))


def downgrade() -> None:
    op.drop_table("stock_movements")
