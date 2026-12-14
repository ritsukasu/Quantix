"""Account management for admins. Every change checks who is acting and keeps at least one working admin."""

import logging
import secrets
import string
from datetime import timedelta

from sqlalchemy import func, or_
from sqlmodel import col, delete, select

from ..db import db_session
from ..health import stale_ok
from ..models import Order, User, UserSession
from ..schemas import UserAdminView, UserStats
from ..security import hash_password
from . import auth
from .cache import invalidate
from .common import money, now, relative

log = logging.getLogger("quantix.users")
ROLES = ("user", "admin")
LIMIT = 200
SALES = ("cancelled", "to_pay")
_ALPHABET = (
    string.ascii_letters.replace("l", "").replace("I", "").replace("O", "") + "23456789"
)


def _view(user: User, orders: int, spent: float, seen) -> UserAdminView:
    name = user.full_name or user.username
    return UserAdminView(
        id=user.id,
        username=user.username,
        name=name,
        initial=name[:1].upper(),
        avatar_url=user.avatar_url,
        email=user.email,
        phone=user.phone,
        address=", ".join(p for p in (user.address, user.city, user.province) if p),
        role=user.role,
        suspended=user.suspended,
        verified=user.email_verified,
        orders=int(orders or 0),
        spent=money(float(spent or 0)),
        joined=user.created_at.strftime("%b %d, %Y").replace(" 0", " "),
        last_active=relative(seen) if seen else "Never",
    )


def _rows(session, *where):
    totals = (
        select(
            Order.user_id.label("uid"),
            func.count().label("n"),
            func.coalesce(func.sum(Order.total), 0.0).label("spent"),
        )
        .where(col(Order.status).notin_(SALES))
        .group_by(Order.user_id)
        .subquery()
    )
    seen = (
        select(
            UserSession.user_id.label("uid"),
            func.max(UserSession.last_seen).label("seen"),
        )
        .group_by(UserSession.user_id)
        .subquery()
    )
    return (
        select(User, totals.c.n, totals.c.spent, seen.c.seen)
        .join(totals, totals.c.uid == col(User.id), isouter=True)
        .join(seen, seen.c.uid == col(User.id), isouter=True)
        .where(*where)
    )


@stale_ok
def list_users(
    query: str = "", role: str = "", status: str = ""
) -> list[UserAdminView]:
    where = []
    if text := query.strip().lower()[:60]:
        like = f"%{text}%"
        where.append(
            or_(
                func.lower(User.username).like(like),
                func.lower(User.full_name).like(like),
                func.lower(User.email).like(like),
            )
        )
    if role in ROLES:
        where.append(User.role == role)
    if status == "suspended":
        where.append(col(User.suspended).is_(True))
    elif status == "active":
        where.append(col(User.suspended).is_(False))
    with db_session() as session:
        found = session.exec(
            _rows(session, *where)
            .order_by(col(User.created_at).desc(), col(User.id).desc())
            .limit(LIMIT)
        ).all()
    return [_view(u, n, spent, seen) for u, n, spent, seen in found]


@stale_ok
def stats() -> UserStats:
    week = now() - timedelta(days=7)
    with db_session() as session:
        total, admins, suspended, fresh = session.exec(
            select(
                func.count(),
                func.count().filter(User.role == "admin"),
                func.count().filter(col(User.suspended).is_(True)),
                func.count().filter(col(User.created_at) >= week),
            )
        ).one()
    return UserStats(
        int(total), int(total - admins), int(admins), int(suspended), int(fresh)
    )


def recent_orders(user_id: int, limit: int = 5) -> list[dict]:
    with db_session() as session:
        rows = session.exec(
            select(Order.code, Order.status, Order.total, Order.created_at)
            .where(Order.user_id == user_id)
            .order_by(col(Order.created_at).desc())
            .limit(limit)
        ).all()
    return [
        {"code": c, "status": s, "total": money(t), "when": relative(w)}
        for c, s, t, w in rows
    ]


def _active_admins(session, excluding: int = 0) -> int:
    return session.exec(
        select(func.count()).where(
            User.role == "admin", col(User.suspended).is_(False), User.id != excluding
        )
    ).one()


def _target(session, actor_id: int, user_id: int) -> User | str:
    acting = session.get(User, actor_id)
    if acting is None or acting.role != "admin" or acting.suspended:
        return "Only an active admin can do this."
    user = session.get(User, user_id)
    return user if user else "That account no longer exists."


def set_role(actor_id: int, user_id: int, role: str) -> str:
    if role not in ROLES:
        return "Choose a valid role."
    with db_session() as session:
        user = _target(session, actor_id, user_id)
        if isinstance(user, str):
            return user
        if user.id == actor_id:
            return "You can't change your own role."
        if (
            user.role == "admin"
            and role != "admin"
            and _active_admins(session, user.id) < 1
        ):
            return "Keep at least one active admin."
        user.role = role
        session.add(user)
        session.commit()
        who = user.username
    invalidate("users")
    log.info("role changed", extra={"actor": actor_id, "user": who, "role": role})
    return ""


def set_suspended(actor_id: int, user_id: int, suspended: bool) -> str:
    with db_session() as session:
        user = _target(session, actor_id, user_id)
        if isinstance(user, str):
            return user
        if user.id == actor_id:
            return "You can't suspend your own account."
        if suspended and user.role == "admin" and _active_admins(session, user.id) < 1:
            return "Keep at least one active admin."
        user.suspended = suspended
        session.add(user)
        if suspended:
            session.exec(delete(UserSession).where(UserSession.user_id == user.id))
        session.commit()
        who = user.username
    invalidate("users")
    log.warning(
        "account suspended" if suspended else "account reactivated",
        extra={"actor": actor_id, "user": who},
    )
    return ""


def sign_out_everywhere(actor_id: int, user_id: int) -> str:
    if user_id == actor_id:
        return "Manage your own account from Profile."
    with db_session() as session:
        user = _target(session, actor_id, user_id)
        if isinstance(user, str):
            return user
        session.exec(delete(UserSession).where(UserSession.user_id == user.id))
        session.commit()
        who = user.username
    invalidate("users")
    log.info("sessions revoked", extra={"actor": actor_id, "user": who})
    return ""


def reset_password(actor_id: int, user_id: int) -> tuple[str, str]:
    """Returns (error, temporary password). The password is shown to the admin once and never stored in plain text."""
    if user_id == actor_id:
        return "Manage your own account from Profile.", ""
    temporary = "".join(secrets.choice(_ALPHABET) for _ in range(10))
    with db_session() as session:
        user = _target(session, actor_id, user_id)
        if isinstance(user, str):
            return user, ""
        user.password_hash = hash_password(temporary)
        session.add(user)
        session.exec(delete(UserSession).where(UserSession.user_id == user.id))
        session.commit()
        who = user.username
    auth.THROTTLE.reset(who)
    invalidate("users")
    log.warning("password reset by admin", extra={"actor": actor_id, "user": who})
    return "", temporary


def add_user(
    actor_id: int, username: str, password: str, name: str, email: str, role: str
) -> str:
    if role not in ROLES:
        return "Choose a valid role."
    if email.strip() and not auth.valid_email(email):
        return "Enter a valid email address."
    with db_session() as session:
        acting = session.get(User, actor_id)
        if acting is None or acting.role != "admin" or acting.suspended:
            return "Only an active admin can do this."
    error = auth.create_account(username, password, name, email, role)
    if not error:
        invalidate("users")
        log.info(
            "account created by admin",
            extra={"actor": actor_id, "user": username.strip().lower(), "role": role},
        )
    return error
