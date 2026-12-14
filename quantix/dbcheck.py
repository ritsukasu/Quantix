from sqlalchemy import func
from sqlmodel import SQLModel, select

from . import models  # noqa: F401
from .db import IS_SQLITE, db_session, engine


def main() -> None:
    host = engine.url.host or "local file"
    print(f"Database: {'SQLite' if IS_SQLITE else 'PostgreSQL'} @ {host}")
    with db_session() as session:
        for table in SQLModel.metadata.sorted_tables:
            count = session.exec(select(func.count()).select_from(table)).one()
            print(f"  {table.name:<16} {count} rows")


if __name__ == "__main__":
    main()
