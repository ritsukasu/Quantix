"""Baseline: every table the app had before accounts, and a catch-up for databases made before Alembic.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op
from sqlmodel import SQLModel

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

LATER = {"auth_codes", "live_tabs", "login_attempts"}  # created by 0002


def _default(column) -> str | None:
    default = (
        getattr(column.default, "arg", None) if column.default is not None else None
    )
    if isinstance(default, bool):
        return "TRUE" if default else "FALSE"
    if isinstance(default, (int, float)):
        return str(default)
    if isinstance(default, str):
        return "'" + default.replace("'", "''") + "'"
    return None


def upgrade() -> None:
    bind = op.get_bind()
    tables = [t for t in SQLModel.metadata.sorted_tables if t.name not in LATER]
    SQLModel.metadata.create_all(bind, tables=tables, checkfirst=True)
    # databases created by earlier versions may lack newer columns: add them
    inspector = sa.inspect(bind)
    for table in tables:
        existing = {c["name"] for c in inspector.get_columns(table.name)}
        for column in table.columns:
            if column.name in existing:
                continue
            ddl = f'ALTER TABLE "{table.name}" ADD COLUMN "{column.name}" {column.type.compile(bind.dialect)}'
            if (default := _default(column)) is not None:
                ddl += f" DEFAULT {default}"
            op.execute(sa.text(ddl))


def downgrade() -> None:
    raise NotImplementedError("The baseline cannot be undone.")
