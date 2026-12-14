import os
from pathlib import Path

from dotenv import load_dotenv
from sqlmodel import Session, create_engine

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


def _normalize(url: str) -> str:
    if url.startswith("postgres://"):
        url = "postgresql://" + url.removeprefix("postgres://")
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url.removeprefix("postgresql://")
    if url.startswith("postgresql") and "sslmode" not in url:
        host = url.split("@")[-1].split("/")[0].split(":")[0]
        if host not in LOCAL_HOSTS:
            url += ("&" if "?" in url else "?") + "sslmode=require"
    return url


_configured = os.getenv("QUANTIX_DB_URL") or os.getenv("DATABASE_URL")
if not _configured and os.getenv("QUANTIX_ALLOW_SQLITE") != "1":
    raise SystemExit(
        "\nQuantix stores everything in your Supabase project, and no database is configured.\n"
        "Run:  python scripts/connect_supabase.py   (asks for your database password, writes .env)\n"
        "Then start again with:  reflex run\n"
        "(For a throw-away local file instead, set QUANTIX_ALLOW_SQLITE=1.)\n"
    )
DB_URL = _normalize(_configured or "sqlite:///quantix.db")
IS_SQLITE = DB_URL.startswith("sqlite")
_HOST = DB_URL.split("@")[-1].split("/")[0].split(":")[0] if not IS_SQLITE else ""
IS_SUPABASE = "supabase" in _HOST
IS_REMOTE = not IS_SQLITE and _HOST not in LOCAL_HOSTS
DB_LABEL = (
    "Supabase"
    if IS_SUPABASE
    else ("Local SQLite file" if IS_SQLITE else f"PostgreSQL ({_HOST})")
)
print(
    f"[quantix] Database: {DB_LABEL}"
    + (
        "  <-- NOT Supabase. Set QUANTIX_DB_URL in .env to use Supabase."
        if IS_SQLITE
        else ""
    )
)

if os.getenv("QUANTIX_REQUIRE_SUPABASE") == "1" and not IS_SUPABASE:
    raise SystemExit(
        "QUANTIX_REQUIRE_SUPABASE=1 but QUANTIX_DB_URL is not a Supabase address. Run: python scripts/connect_supabase.py"
    )

engine = create_engine(
    DB_URL,
    connect_args={"check_same_thread": False}
    if IS_SQLITE
    else {
        **({"prepare_threshold": None} if ":6543/" in DB_URL else {}),
        **(
            {"keepalives": 1, "keepalives_idle": 30, "keepalives_interval": 10}
            if IS_REMOTE
            else {}
        ),
    },
    **(
        {}
        if IS_SQLITE
        else {
            "pool_size": int(os.getenv("QUANTIX_POOL", "6")),
            "max_overflow": int(os.getenv("QUANTIX_POOL_OVERFLOW", "4")),
            "pool_timeout": 15,
            "pool_pre_ping": not IS_REMOTE,
            "pool_recycle": 240 if IS_REMOTE else 1800,
        }
    ),
)


def warm_pool(count: int = 4) -> None:
    """Opens a few connections up front. The first connection to a far-away database takes about a
    second (TLS and login), and a customer should never be the one who pays for it."""
    if IS_SQLITE:
        return
    import threading

    def open_many() -> None:
        from sqlalchemy import text

        conns = []
        try:
            for _ in range(count):
                conns.append(engine.connect())
            for c in conns:
                c.execute(text("select 1"))
        except Exception:  # noqa: BLE001 - warming is best effort
            pass
        finally:
            for c in conns:
                c.close()

    threading.Thread(target=open_many, daemon=True).start()


def db_session() -> Session:
    return Session(engine)


if os.getenv("QUANTIX_SIM_LATENCY_MS"):
    import time as _time

    from sqlalchemy import event as _event

    _lag = float(os.environ["QUANTIX_SIM_LATENCY_MS"]) / 1000
    _event.listen(engine, "before_cursor_execute", lambda *_a: _time.sleep(_lag))

if os.getenv("QUANTIX_LOG_SQL"):
    import time as _t2

    from sqlalchemy import event as _ev2

    @_ev2.listens_for(engine, "before_cursor_execute")
    def _sql_start(conn, cur, stmt, params, ctx, many):  # noqa: ANN001
        conn.info["_t"] = _t2.perf_counter()

    @_ev2.listens_for(engine, "after_cursor_execute")
    def _sql_end(conn, cur, stmt, params, ctx, many):  # noqa: ANN001
        ms = (_t2.perf_counter() - conn.info.get("_t", _t2.perf_counter())) * 1000
        print(f"[sql] {ms:6.1f}ms {' '.join(stmt.split())[:90]}", flush=True)
