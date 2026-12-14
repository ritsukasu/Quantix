"""Email verification flag, one-time codes, live admin tabs and shared login throttle.

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op
from sqlmodel import SQLModel

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

NEW = ("auth_codes", "live_tabs", "login_attempts")


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "email_verified" not in {c["name"] for c in inspector.get_columns("users")}:
        op.add_column(
            "users",
            sa.Column(
                "email_verified",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            ),
        )
    # accounts that existed before verification count as verified (the baseline may already have added the column)
    op.execute(sa.text("UPDATE users SET email_verified = TRUE"))
    tables = [t for t in SQLModel.metadata.sorted_tables if t.name in NEW]
    SQLModel.metadata.create_all(bind, tables=tables, checkfirst=True)
    if bind.dialect.name == "postgresql":
        for name in ("auth_codes", "live_tabs", "login_attempts"):
            op.execute(sa.text(f'ALTER TABLE "{name}" ENABLE ROW LEVEL SECURITY'))


def downgrade() -> None:
    for name in NEW:
        op.drop_table(name)
    op.drop_column("users", "email_verified")
