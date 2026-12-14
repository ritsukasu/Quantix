"""Customer service: tickets with a message thread, answered by the admin team."""

from datetime import timedelta

from sqlalchemy import func
from sqlmodel import col, select

from ..db import db_session
from ..models import SupportMessage, SupportTicket, User
from ..schemas import TicketMessage, TicketView
from .common import now, stamp
from .notifications import notify, notify_admins

CATEGORIES = (
    "Order issue",
    "Payment or refund",
    "Delivery problem",
    "Product question",
    "Report a review or user",
    "Other",
)
MAX_BODY = 1500
MAX_NEW_PER_HOUR = 8
MAX_MESSAGES = 300


def _views(session, tickets: list[SupportTicket]) -> list[TicketView]:
    ids = [t.id for t in tickets]
    by_ticket: dict[int, list[SupportMessage]] = {}
    if ids:
        for m in session.exec(
            select(SupportMessage)
            .where(col(SupportMessage.ticket_id).in_(ids))
            .order_by(col(SupportMessage.id))
        ):
            by_ticket.setdefault(m.ticket_id, []).append(m)
    out = []
    for t in tickets:
        msgs = by_ticket.get(t.id, [])
        out.append(
            TicketView(
                id=t.id,
                code=f"CS-{t.id:05d}",
                customer=t.customer,
                category=t.category,
                order_code=t.order_code,
                subject=t.subject,
                status=t.status,
                updated=stamp(t.updated_at),
                preview=(msgs[-1].body[:80] if msgs else ""),
                messages=[
                    TicketMessage(
                        m.from_admin,
                        m.body,
                        stamp(m.created_at),
                        "Quantix support" if m.from_admin else t.customer,
                    )
                    for m in msgs
                ],
            )
        )
    return out


def list_tickets(user_id: int | None = None) -> list[TicketView]:
    with db_session() as session:
        query = (
            select(SupportTicket)
            .order_by(col(SupportTicket.updated_at).desc())
            .limit(200)
        )
        if user_id is not None:
            query = query.where(SupportTicket.user_id == user_id)
        views = _views(session, list(session.exec(query)))
    if user_id is not None:
        for view in views:
            if view.status == "archived":
                view.status = "resolved"
    return views


def open_count() -> int:
    with db_session() as session:
        return len(
            session.exec(
                select(SupportTicket.id).where(
                    col(SupportTicket.status).notin_(["resolved", "archived"])
                )
            ).all()
        )


def create_ticket(
    user_id: int, category: str, order_code: str, subject: str, body: str
) -> tuple[int, str]:
    """Returns (ticket id, error). The error is empty on success."""
    subject, body = subject.strip(), body.strip()
    if category not in CATEGORIES:
        return 0, "Choose what this is about."
    if len(subject) < 4:
        return 0, "Give your request a short title."
    if len(body) < 10:
        return 0, "Tell us a bit more so we can help."
    if len(body) > MAX_BODY or len(subject) > 120:
        return 0, "That message is too long."
    with db_session() as session:
        user = session.get(User, user_id)
        if user is None:
            return 0, "Sign in again to contact support."
        recent = session.exec(
            select(func.count())
            .select_from(SupportTicket)
            .where(
                SupportTicket.user_id == user_id,
                SupportTicket.created_at > now() - timedelta(hours=1),
            )
        ).one()
        if recent >= MAX_NEW_PER_HOUR:
            return (
                0,
                "You have sent several requests already. Please wait a little or continue an existing one.",
            )
        ticket = SupportTicket(
            user_id=user_id,
            customer=user.full_name or user.username,
            category=category,
            order_code=order_code.strip()[:30],
            subject=subject,
        )
        session.add(ticket)
        session.flush()
        session.add(SupportMessage(ticket_id=ticket.id, from_admin=False, body=body))
        session.commit()
        ticket_id = ticket.id
    notify_admins(
        "support", "New support request", subject, f"/support?ticket={ticket_id}"
    )
    return ticket_id, ""


def add_message(ticket_id: int, user_id: int, is_admin: bool, body: str) -> str:
    body = body.strip()
    if not body:
        return "Write a message first."
    if len(body) > MAX_BODY:
        return "That message is too long."
    with db_session() as session:
        ticket = session.get(SupportTicket, ticket_id)
        if ticket is None or (not is_admin and ticket.user_id != user_id):
            return "Request not found."
        total = session.exec(
            select(func.count())
            .select_from(SupportMessage)
            .where(SupportMessage.ticket_id == ticket_id)
        ).one()
        if total >= MAX_MESSAGES:
            return "This conversation is full. Please start a new request."
        session.add(SupportMessage(ticket_id=ticket_id, from_admin=is_admin, body=body))
        ticket.status = "answered" if is_admin else "open"
        ticket.updated_at = now()
        session.commit()
        owner, code = ticket.user_id, f"CS-{ticket.id:05d}"
    if is_admin:
        notify(
            owner,
            "support",
            f"Support replied to {code}",
            body[:120],
            f"/help?ticket={ticket_id}",
        )
    return ""


def set_status(ticket_id: int, user_id: int, is_admin: bool, status: str) -> None:
    if status not in ("open", "resolved", "archived") or (
        status == "archived" and not is_admin
    ):
        return
    with db_session() as session:
        ticket = session.get(SupportTicket, ticket_id)
        if ticket is None or (not is_admin and ticket.user_id != user_id):
            return
        ticket.status = status
        ticket.updated_at = now()
        session.commit()
