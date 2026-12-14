"""Email verification and password reset with one-time six-digit codes."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import timedelta

from sqlmodel import col, delete, select

from ..db import db_session
from ..models import AuthCode, User, UserSession
from ..security import hash_password
from . import mailer
from .common import now

CODE_MINUTES = 15
MAX_ATTEMPTS = 5
RESEND_SECONDS = 60
_PURPOSES = {
    "verify": "Verify your Quantix email",
    "reset": "Reset your Quantix password",
}


@dataclass
class Sent:
    ok: bool = False
    error: str = ""
    demo_code: str = ""
    emailed: bool = False


def _digest(user_id: int, purpose: str, code: str) -> str:
    return hashlib.sha256(f"{user_id}:{purpose}:{code}".encode()).hexdigest()


def _issue(user: User, purpose: str) -> Sent:
    moment = now()
    with db_session() as session:
        latest = session.exec(
            select(AuthCode)
            .where(AuthCode.user_id == user.id, AuthCode.purpose == purpose)
            .order_by(col(AuthCode.created_at).desc())
        ).first()
        if latest and (moment - latest.created_at).total_seconds() < RESEND_SECONDS:
            wait = RESEND_SECONDS - int((moment - latest.created_at).total_seconds())
            return Sent(error=f"Please wait {wait}s before asking for another code.")
        session.exec(
            delete(AuthCode).where(
                AuthCode.user_id == user.id, AuthCode.purpose == purpose
            )
        )
        code = f"{secrets.randbelow(1_000_000):06d}"
        session.add(
            AuthCode(
                user_id=user.id,
                purpose=purpose,
                code_hash=_digest(user.id, purpose, code),
                created_at=moment,
                expires_at=moment + timedelta(minutes=CODE_MINUTES),
            )
        )
        session.commit()
    body = (
        f"Hi {user.full_name or user.username},\n\nYour Quantix code is {code}. "
        f"It works for {CODE_MINUTES} minutes. If you did not ask for it, ignore this email."
    )
    emailed = mailer.send(user.email, _PURPOSES[purpose], body)
    return Sent(
        ok=True,
        emailed=emailed,
        demo_code="" if emailed or mailer.configured() else code,
    )


def _check(user_id: int, purpose: str, code: str) -> str | None:
    """Returns an error message, or None when the code is right (and burns it)."""
    code = code.strip()
    with db_session() as session:
        row = session.exec(
            select(AuthCode).where(
                AuthCode.user_id == user_id,
                AuthCode.purpose == purpose,
                AuthCode.used == False,  # noqa: E712
            )
        ).first()
        if row is None or row.expires_at <= now():
            return "That code has expired. Ask for a new one."
        if row.attempts >= MAX_ATTEMPTS:
            return "Too many wrong tries. Ask for a new code."
        if not hmac.compare_digest(row.code_hash, _digest(user_id, purpose, code)):
            row.attempts += 1
            session.add(row)
            session.commit()
            return "That code is not right."
        row.used = True
        session.add(row)
        session.commit()
    return None


def send_verification(user_id: int) -> Sent:
    with db_session() as session:
        user = session.get(User, user_id)
    if user is None:
        return Sent(error="Please sign in again.")
    if user.email_verified:
        return Sent(error="Your email is already verified.")
    if not user.email:
        return Sent(error="Add an email address in your profile first.")
    return _issue(user, "verify")


def verify_email(user_id: int, code: str) -> str | None:
    if error := _check(user_id, "verify", code):
        return error
    with db_session() as session:
        if user := session.get(User, user_id):
            user.email_verified = True
            session.add(user)
            session.commit()
    return None


def is_verified(user_id: int) -> bool:
    with db_session() as session:
        user = session.get(User, user_id)
    return bool(user and (user.email_verified or user.role == "admin"))


def _find(identifier: str) -> User | None:
    key = identifier.strip().lower()
    if not key:
        return None
    with db_session() as session:
        return session.exec(
            select(User).where((User.username == key) | (User.email == key))
        ).first()


def start_reset(identifier: str) -> Sent:
    """Always answers the same way, so nobody can use it to find out who has an account."""
    user = _find(identifier)
    if user is None or not user.email:
        return Sent(ok=True)
    sent = _issue(user, "reset")
    return Sent(ok=True) if sent.error.startswith("Please wait") else sent


def finish_reset(identifier: str, code: str, new: str, confirm: str) -> str | None:
    if len(new) < 8:
        return "New password needs at least 8 characters."
    if new != confirm:
        return "The new passwords do not match."
    user = _find(identifier)
    if user is None:
        return "That code is not right."
    if error := _check(user.id, "reset", code):
        return error
    with db_session() as session:
        row = session.get(User, user.id)
        row.password_hash = hash_password(new)
        session.add(row)
        session.exec(delete(UserSession).where(UserSession.user_id == user.id))
        session.commit()
    from .auth import THROTTLE

    THROTTLE.reset(user.username)
    return None
