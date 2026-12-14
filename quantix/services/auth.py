import logging
import re
from datetime import date

from sqlalchemy import func
from sqlmodel import select

from ..db import db_session
from ..health import stale_ok
from ..models import Notification, User
from ..schemas import ProfileView
from ..security import hash_password, verify_password
from .throttle import DbThrottle

THROTTLE = DbThrottle()
PROFILE_FIELDS = (
    "full_name",
    "email",
    "phone",
    "gender",
    "birthdate",
    "address",
    "city",
    "province",
    "postal_code",
)
GENDERS = ("Female", "Male", "Non-binary", "Prefer not to say")
ADDRESS_FIELDS = ("full_name", "phone", "address", "city", "province", "postal_code")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def valid_email(value: str) -> bool:
    """Syntax check with email-validator when it is installed (no network lookups), else a simple pattern."""
    value = value.strip()
    try:
        from email_validator import EmailNotValidError, validate_email
    except ImportError:
        return bool(_EMAIL.match(value))
    try:
        validate_email(value, check_deliverability=False)
    except EmailNotValidError:
        return False
    return True


class AccountSuspended(Exception):
    pass


class AuthLocked(Exception):
    def __init__(self, seconds: int) -> None:
        super().__init__(f"Too many attempts. Try again in {seconds}s.")
        self.seconds = seconds


log = logging.getLogger("quantix.auth")
Identity = tuple[int, str, str, str]


def authenticate(username: str, password: str) -> Identity | None:
    key = username.strip().lower()
    if (
        len(key) > 120
        or len(password) > 256
        or any(ord(c) < 32 for c in key + password)
    ):
        return None
    if wait := THROTTLE.blocked_for(key):
        log.warning(
            "sign-in blocked while locked", extra={"user": key, "retry_after": wait}
        )
        raise AuthLocked(wait)
    with db_session() as session:
        user = session.exec(select(User).where(User.username == key)).first()
        if user is None and "@" in key:
            user = session.exec(
                select(User).where(func.lower(User.email) == key)
            ).first()
        if user and verify_password(password, user.password_hash):
            if user.suspended:
                log.warning(
                    "sign-in refused, account suspended", extra={"user": user.username}
                )
                raise AccountSuspended
            THROTTLE.reset(key)
            log.info("sign-in", extra={"user": user.username, "role": user.role})
            return user.id, user.username, user.role, user.full_name or user.username
    THROTTLE.record_failure(key)
    log.warning("sign-in failed", extra={"user": key})
    return None


def validate_address(data: dict[str, str]) -> str | None:
    clean = {k: data.get(k, "").strip() for k in ADDRESS_FIELDS}
    if len(clean["full_name"].split()) < 2:
        return "Enter the full name (first and last)."
    if not re.fullmatch(r"\+?\d{10,13}", re.sub(r"[\s-]", "", clean["phone"])):
        return "Enter a valid contact number, for example 09171234567."
    if len(clean["address"]) < 6 or not clean["city"] or not clean["province"]:
        return "Enter the street address, city and province."
    if not re.fullmatch(r"\d{4}", clean["postal_code"]):
        return "Postal code must be 4 digits."
    return None


def _parse_birthdate(raw: str) -> date | None | str:
    raw = raw.strip()
    if not raw:
        return None
    try:
        value = date.fromisoformat(raw)
    except ValueError:
        return "Enter a valid date of birth."
    if value > date.today() or value.year < 1900:
        return "Enter a valid date of birth."
    return value


def validate_profile(data: dict[str, str]) -> str | None:
    if not valid_email(data.get("email", "")):
        return "Enter a valid email address."
    if data.get("gender", "").strip() not in ("", *GENDERS):
        return "Choose a gender from the list."
    if isinstance(_parse_birthdate(data.get("birthdate", "")), str):
        return "Enter a valid date of birth."
    return validate_address(data)


def _apply(user: User, data: dict[str, str]) -> None:
    for name in PROFILE_FIELDS:
        value = data.get(name, "").strip()
        if name == "phone":
            value = re.sub(r"[\s-]", "", value)
        if name == "birthdate":
            setattr(user, name, _parse_birthdate(value))
        else:
            setattr(user, name, value)


def create_user(username: str, password: str, profile: dict[str, str]) -> str | None:
    username = username.strip().lower()
    if len(username) < 3 or not re.fullmatch(r"[a-z0-9_.]+", username):
        return "Username needs 3+ letters, numbers, dots or underscores."
    if len(password) < 8:
        return "Password needs at least 8 characters."
    if error := validate_profile(profile):
        return error
    with db_session() as session:
        if session.exec(select(User).where(User.username == username)).first():
            return "That username is taken."
        user = User(username=username, password_hash=hash_password(password))
        _apply(user, profile)
        session.add(user)
        session.flush()
        session.add(
            Notification(
                user_id=user.id,
                kind="welcome",
                title="Welcome to Quantix",
                body="Browse the latest gear. New products and discounts will show up here.",
                link="/shop",
            )
        )
        session.commit()
    return None


def create_account(
    username: str, password: str, name: str, email: str, role: str
) -> str:
    """An account made by an admin: no delivery address needed, so staff can be added quickly."""
    username = username.strip().lower()
    if len(username) < 3 or not re.fullmatch(r"[a-z0-9_.]+", username):
        return "Username needs 3+ letters, numbers, dots or underscores."
    if len(password) < 8:
        return "Password needs at least 8 characters."
    with db_session() as session:
        if session.exec(select(User).where(User.username == username)).first():
            return "That username is taken."
        session.add(
            User(
                username=username,
                password_hash=hash_password(password),
                role=role,
                full_name=name.strip()[:80],
                email=email.strip()[:120],
            )
        )
        session.commit()
    return ""


@stale_ok
def get_profile(user_id: int) -> ProfileView:
    with db_session() as session:
        user = session.get(User, user_id)
    if user is None:
        return ProfileView()
    data = {name: str(getattr(user, name) or "") for name in PROFILE_FIELDS}
    return ProfileView(
        **data,
        username=user.username,
        avatar_url=user.avatar_url,
        language=user.language,
        complete=validate_address(data) is None and valid_email(user.email),
        summary=f"{user.address}, {user.city}, {user.province} {user.postal_code}",
    )


def set_language(user_id: int, code: str) -> None:
    with db_session() as session:
        if user := session.get(User, user_id):
            user.language = code
            session.add(user)
            session.commit()


def update_profile(user_id: int, data: dict[str, str]) -> str | None:
    if error := validate_profile(data):
        return error
    with db_session() as session:
        if user := session.get(User, user_id):
            previous = user.email
            _apply(user, data)
            if user.email != previous:
                user.email_verified = False
            session.add(user)
            session.commit()
    return None


def change_password(user_id: int, current: str, new: str, confirm: str) -> str | None:
    if len(new) < 8:
        return "New password needs at least 8 characters."
    if new != confirm:
        return "The new passwords do not match."
    if new == current:
        return "Choose a password different from the current one."
    with db_session() as session:
        user = session.get(User, user_id)
        if user is None or not verify_password(current, user.password_hash):
            return "Your current password is incorrect."
        user.password_hash = hash_password(new)
        session.add(user)
        session.commit()
    return None


def set_avatar(user_id: int, url: str) -> None:
    with db_session() as session:
        if user := session.get(User, user_id):
            user.avatar_url = url
            session.add(user)
            session.commit()
