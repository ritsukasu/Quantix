"""Connect Quantix to Supabase in one step.

    python scripts/connect_supabase.py

It asks for your database password, finds the working Session pooler address, writes `.env`
(next to rxconfig.py) and copies any accounts, products and orders you already made in the
local quantix.db into Supabase so nothing is lost. After this, every change in the app is
written straight to Supabase.
"""

import getpass
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

REF = "pjtdacacvurmrqhbfxkl"
REGION = "ap-southeast-1"
HOSTS = [f"aws-0-{REGION}.pooler.supabase.com", f"aws-1-{REGION}.pooler.supabase.com"]


def try_connect(password: str):
    """Tries both pooler addresses on the usual port (5432) and the alternative one (6543)."""
    import psycopg

    for port in (5432, 6543):
        for host in HOSTS:
            url = f"postgresql://postgres.{REF}:{quote(password, safe='')}@{host}:{port}/postgres"
            try:
                with psycopg.connect(url, connect_timeout=8, sslmode="require", prepare_threshold=None) as conn:
                    conn.execute("select 1")
                print(f"Connected through {host}:{port}")
                return url
            except Exception as error:  # noqa: BLE001 - show the real reason to the user
                text = " ".join(str(error).split())
                print(f"  {host}:{port} -> {text[:230]}")
    print(
        "\nCould not connect. Read the lines above:\n"
        "  'password authentication failed'  -> the password is wrong (Project Settings > Database > Reset password)\n"
        "  'Tenant or user not found'        -> wrong pooler address; copy the Session pooler string from the Connect button\n"
        "  'timeout' / 'connection failed'   -> your network blocks the database ports; try a phone hotspot"
    )
    return None


def write_env(url: str) -> None:
    path = ROOT / ".env"
    lines = [ln for ln in path.read_text().splitlines()] if path.exists() else []
    lines = [ln for ln in lines if not ln.startswith("QUANTIX_DB_URL=")]
    lines.insert(0, f"QUANTIX_DB_URL={url}")
    path.write_text("\n".join(lines) + "\n")
    print(f"Saved {path}")


def copy_local(url: str) -> None:
    local = ROOT / "quantix.db"
    if not local.exists():
        print("No local quantix.db to copy.")
        return
    from sqlalchemy import create_engine, text
    from sqlalchemy.dialects.postgresql import insert
    from sqlmodel import SQLModel

    from quantix import models  # noqa: F401

    target = create_engine(url.replace("postgresql://", "postgresql+psycopg://", 1))
    SQLModel.metadata.create_all(target)
    source = sqlite3.connect(local)
    source.row_factory = sqlite3.Row
    have = {r[0] for r in source.execute("select name from sqlite_master where type='table'")}
    total = 0
    with target.begin() as conn:
        for table in SQLModel.metadata.sorted_tables:
            if table.name not in have or table.name in ("live_tabs", "user_sessions", "login_attempts"):
                continue
            columns = {c.name: c for c in table.columns}
            rows = []
            for row in source.execute(f'select * from "{table.name}"'):
                item = {}
                for key in row.keys():
                    if key not in columns:
                        continue
                    value = row[key]
                    if value is not None and columns[key].type.python_type is bool:
                        value = bool(value)
                    item[key] = value
                rows.append(item)
            for fk in table.foreign_keys:
                ref = fk.column
                alive = {r[0] for r in conn.execute(text(f'select "{ref.name}" from "{ref.table.name}"'))}
                rows = [r for r in rows if r.get(fk.parent.name) is None or r.get(fk.parent.name) in alive]
            if not rows:
                continue
            for start in range(0, len(rows), 200):
                result = conn.execute(insert(table).values(rows[start : start + 200]).on_conflict_do_nothing())
                total += max(result.rowcount or 0, 0)
            pk = [c.name for c in table.primary_key.columns]
            if len(pk) == 1 and columns[pk[0]].autoincrement is not False and str(columns[pk[0]].type) == "INTEGER":
                conn.execute(
                    text(
                        f"select setval(pg_get_serial_sequence('\"{table.name}\"','{pk[0]}'),"
                        f" greatest((select coalesce(max(\"{pk[0]}\"),1) from \"{table.name}\"),1))"
                    )
                )
    print("Copied your local accounts, products and orders into Supabase (rows already there are left alone).")


def main() -> None:
    if len(sys.argv) > 1:
        password = sys.argv[1]
    else:
        print("Type or paste your password. Nothing shows on screen while you type; press Enter when done.")
        password = getpass.getpass("Supabase database password: ")
    url = try_connect(password)
    if not url:
        sys.exit(1)
    write_env(url)
    copy_local(url)
    print("Done. Restart `reflex run`; the admin sidebar badge will say Supabase.")


if __name__ == "__main__":
    main()
