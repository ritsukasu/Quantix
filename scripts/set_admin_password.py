"""Set the admin password on the database named in .env (asks for it; nothing is echoed or saved).

    python scripts/set_admin_password.py
"""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlmodel import select  # noqa: E402

from quantix.db import db_session  # noqa: E402
from quantix.models import User, UserSession  # noqa: E402
from quantix.security import hash_password  # noqa: E402


def main() -> int:
    username = input("Admin username [admin]: ").strip() or "admin"
    password = getpass.getpass("New password (min 10 characters): ")
    if len(password) < 10 or password != getpass.getpass("Repeat it: "):
        print("Passwords must match and be at least 10 characters.")
        return 1
    with db_session() as session:
        user = session.exec(select(User).where(User.username == username, User.role == "admin")).first()
        if user is None:
            print(f"No admin named '{username}' found in this database.")
            return 1
        user.password_hash = hash_password(password)
        session.add(user)
        for old in session.exec(select(UserSession).where(UserSession.user_id == user.id)).all():
            session.delete(old)
        session.commit()
    print("Done. Sign in with the new password; old sessions were signed out.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
