from sqlalchemy import func, insert, update
from sqlmodel import col, select

from ..db import db_session
from ..health import stale_ok
from ..models import Notification, User
from ..schemas import NotificationView
from .cache import cached_for
from .common import now, relative


def notify(user_id: int, kind: str, title: str, body: str = "", link: str = "") -> None:
    with db_session() as session:
        session.add(
            Notification(user_id=user_id, kind=kind, title=title, body=body, link=link)
        )
        session.commit()


def admin_ids(session) -> list[int]:
    """Admins rarely change, so the list is remembered instead of asked for on every order."""
    return cached_for(
        "admin_ids",
        300.0,
        lambda: list(session.exec(select(User.id).where(User.role == "admin"))),
    )


def notify_admins(kind: str, title: str, body: str = "", link: str = "") -> None:
    with db_session() as session:
        for user_id in session.exec(select(User.id).where(User.role == "admin")):
            session.add(
                Notification(
                    user_id=user_id, kind=kind, title=title, body=body, link=link
                )
            )
        session.commit()


def notify_customers(kind: str, title: str, body: str = "", link: str = "") -> None:
    with db_session() as session:
        ids = list(session.exec(select(User.id).where(User.role == "user")))
        if ids:
            session.execute(
                insert(Notification),
                [
                    {
                        "user_id": uid,
                        "kind": kind,
                        "title": title,
                        "body": body,
                        "link": link,
                        "is_read": False,
                        "created_at": now(),
                    }
                    for uid in ids
                ],
            )
        session.commit()


def _view(n: Notification) -> NotificationView:
    return NotificationView(
        id=n.id,
        kind=n.kind,
        title=n.title,
        body=n.body,
        link=n.link,
        is_read=n.is_read,
        when=relative(n.created_at),
    )


@stale_ok
def list_notifications(user_id: int, limit: int = 60) -> list[NotificationView]:
    with db_session() as session:
        rows = session.exec(
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(col(Notification.id).desc())
            .limit(limit)
        ).all()
    return [_view(n) for n in rows]


def unread_count(user_id: int) -> int:
    with db_session() as session:
        return session.exec(
            select(func.count())
            .select_from(Notification)
            .where(
                Notification.user_id == user_id, col(Notification.is_read).is_(False)
            )
        ).one()


def latest_notification(user_id: int) -> NotificationView | None:
    with db_session() as session:
        row = session.exec(
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(col(Notification.id).desc())
        ).first()
    return _view(row) if row else None


def mark_read(user_id: int, notification_id: int) -> None:
    with db_session() as session:
        session.exec(
            update(Notification)
            .where(Notification.id == notification_id, Notification.user_id == user_id)
            .values(is_read=True)
        )
        session.commit()


def mark_all_read(user_id: int) -> None:
    with db_session() as session:
        session.exec(
            update(Notification)
            .where(
                Notification.user_id == user_id, col(Notification.is_read).is_(False)
            )
            .values(is_read=True)
        )
        session.commit()


@stale_ok
def notification_snapshot(
    user_id: int, limit: int = 60
) -> tuple[list[NotificationView], int]:
    """The list and the unread badge in one connection (one trip instead of two checkouts)."""
    with db_session() as session:
        rows = session.exec(
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(col(Notification.id).desc())
            .limit(limit)
        ).all()
        unread = session.exec(
            select(func.count())
            .select_from(Notification)
            .where(
                Notification.user_id == user_id, col(Notification.is_read).is_(False)
            )
        ).one()
    return [_view(n) for n in rows], unread
