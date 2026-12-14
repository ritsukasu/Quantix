"""Copy every row from the old Supabase project (read from .env) into the new one.

    python scripts/migrate_supabase.py NEW_DATABASE_PASSWORD

The new project must already have the tables (the structure is created for you). This script
finds the new project's pooler address, copies all real data (users, products, orders, reviews,
notifications, stock history ...), skips throw-away tables (sessions, login attempts), fixes the
id counters, compares row counts, and only then points `.env` at the new database. The old
database is never changed, so it stays as a backup.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.dialects.postgresql import insert  # noqa: E402
from sqlmodel import SQLModel  # noqa: E402

import connect_supabase as cs  # noqa: E402
from quantix import models  # noqa: E402,F401

SKIP = {"live_tabs", "user_sessions", "login_attempts", "auth_codes"}


def old_url() -> str:
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("QUANTIX_DB_URL="):
            return line.split("=", 1)[1].strip()
    sys.exit("No QUANTIX_DB_URL in .env, so there is no old database to copy from.")


def engine(url: str):
    return create_engine(url.replace("postgresql://", "postgresql+psycopg://", 1), connect_args={"prepare_threshold": None})


def copy(src_url: str, dst_url: str) -> bool:
    src, dst = engine(src_url), engine(dst_url)
    ok = True
    with src.connect() as s, dst.begin() as d:
        for table in SQLModel.metadata.sorted_tables:
            if table.name in SKIP:
                continue
            rows = [dict(r._mapping) for r in s.execute(table.select())]
            if not rows:
                print(f"  {table.name:<18} 0 rows")
                continue
            d.execute(text(f'delete from "{table.name}"'))
            for i in range(0, len(rows), 200):
                d.execute(insert(table).values(rows[i : i + 200]))
            pk = [c.name for c in table.primary_key.columns]
            if len(pk) == 1 and str(table.c[pk[0]].type) == "INTEGER":
                d.execute(text(
                    f"select setval(pg_get_serial_sequence('\"{table.name}\"','{pk[0]}'),"
                    f" greatest((select coalesce(max(\"{pk[0]}\"),1) from \"{table.name}\"),1))"
                ))
            print(f"  {table.name:<18} {len(rows)} rows")
        version = s.execute(text("select version_num from alembic_version")).scalar()
        d.execute(text("delete from alembic_version"))
        d.execute(text("insert into alembic_version(version_num) values (:v)"), {"v": version})
    print("\nChecking the copy ...")
    with src.connect() as s, dst.connect() as d:
        for table in SQLModel.metadata.sorted_tables:
            if table.name in SKIP:
                continue
            a = s.execute(text(f'select count(*) from "{table.name}"')).scalar()
            b = d.execute(text(f'select count(*) from "{table.name}"')).scalar()
            if a != b:
                ok = False
            print(f"  {'OK ' if a == b else 'BAD'} {table.name:<18} old {a}  new {b}")
    return ok


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python scripts/migrate_supabase.py NEW_DATABASE_PASSWORD")
    old = old_url()
    print(f"Connecting to the new project ({cs.REF}, {cs.REGION}) ...")
    new = cs.try_connect(sys.argv[1])
    if not new:
        sys.exit(1)
    print("\nCopying ...")
    if not copy(old, new):
        sys.exit("\nRow counts differ, so .env was NOT changed. Nothing was lost; the old database is untouched.")
    cs.write_env(new)
    print("\nDone. .env now points to Singapore. Restart `reflex run`. The Tokyo project is still there as a backup.")


if __name__ == "__main__":
    main()
