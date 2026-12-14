import hashlib
import os
import secrets
from datetime import timedelta

from sqlmodel import col, delete, select

from ..db import db_session
from ..models import User, UserSession
from .common import now

SESSION_HOURS = float(os.getenv("QUANTIX_SESSION_HOURS", "12"))


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    moment = now()
    with db_session() as session:
        session.exec(delete(UserSession).where(col(UserSession.expires_at) < moment))
        session.add(
            UserSession(
                token_hash=_hash(token),
                user_id=user_id,
                created_at=moment,
                last_seen=moment,
                expires_at=moment + timedelta(hours=SESSION_HOURS),
            )
        )
        session.commit()
    return token


def validate_session(token: str) -> tuple[int, str, str, str] | None:
    """Returns (id, username, role, display name) while the token is live, else None."""
    if not token:
        return None
    with db_session() as session:
        found = session.exec(
            select(UserSession, User)
            .join(User, col(User.id) == col(UserSession.user_id))
            .where(UserSession.token_hash == _hash(token))
        ).first()
        if found is None or found[0].expires_at <= now():
            return None
        row, user = found
        if user.suspended:
            return None
        if (now() - row.last_seen).total_seconds() > 60:
            row.last_seen = now()
            session.add(row)
            session.commit()
        return user.id, user.username, user.role, user.full_name or user.username


def revoke_session(token: str) -> None:
    if token:
        with db_session() as session:
            session.exec(
                delete(UserSession).where(UserSession.token_hash == _hash(token))
            )
            session.commit()


def revoke_others(user_id: int, keep_token: str) -> None:
    with db_session() as session:
        session.exec(
            delete(UserSession).where(
                UserSession.user_id == user_id,
                UserSession.token_hash != _hash(keep_token),
            )
        )
        session.commit()
