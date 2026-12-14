"""Voucher usage limits: uses per customer, total quota and per-customer grants.

Revision ID: 0004
Revises: 0003
"""

import sqlalchemy as sa
from alembic import op
from sqlmodel import SQLModel

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

SEED_LIMITS = {
    "WELCOME100": 1,
    "FREESHIP": 5,
    "SAVE10": 3,
    "GAMER500": 2,
    "PAYDAY15": 2,
}


def upgrade() -> None:
    bind = op.get_bind()
    columns = {c["name"] for c in sa.inspect(bind).get_columns("vouchers")}
    if "per_user_limit" not in columns:
        op.add_column(
            "vouchers",
            sa.Column(
                "per_user_limit", sa.Integer(), server_default="1", nullable=False
            ),
        )
    if "quota" not in columns:
        op.add_column(
            "vouchers",
            sa.Column("quota", sa.Integer(), server_default="0", nullable=False),
        )
    for code, uses in SEED_LIMITS.items():
        op.execute(
            sa.text(
                "UPDATE vouchers SET per_user_limit = :n WHERE code = :c"
            ).bindparams(n=uses, c=code)
        )
    tables = [t for t in SQLModel.metadata.sorted_tables if t.name == "voucher_grants"]
    SQLModel.metadata.create_all(bind, tables=tables, checkfirst=True)
    if bind.dialect.name == "postgresql":
        op.execute(sa.text('ALTER TABLE "voucher_grants" ENABLE ROW LEVEL SECURITY'))


def downgrade() -> None:
    op.drop_table("voucher_grants")
    op.drop_column("vouchers", "quota")
    op.drop_column("vouchers", "per_user_limit")
