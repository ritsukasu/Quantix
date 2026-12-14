"""Discount vouchers: each order takes at most one, and each voucher has usage limits."""

from sqlalchemy import event, func
from sqlmodel import col, select

from ..db import db_session
from ..health import stale_ok
from ..models import Order, Voucher, VoucherGrant
from ..schemas import VoucherView
from .cache import cached_for, invalidate
from .common import money

SEED_VOUCHERS = (
    ("WELCOME100", "Welcome voucher", "fixed", 100, 1000, 0, 1),
    ("FREESHIP", "Free shipping", "shipping", 0, 1500, 149, 5),
    ("SAVE10", "10% off", "percent", 10, 2500, 500, 3),
    ("GAMER500", "₱500 off gear", "fixed", 500, 8000, 0, 2),
    ("PAYDAY15", "15% off big orders", "percent", 15, 15000, 1500, 2),
)


def seed_vouchers(session) -> None:
    have = {v.code for v in session.exec(select(Voucher))}
    for code, title, kind, value, min_spend, cap, uses in SEED_VOUCHERS:
        if code not in have:
            session.add(
                Voucher(
                    code=code,
                    title=title,
                    kind=kind,
                    value=value,
                    min_spend=min_spend,
                    max_discount=cap,
                    per_user_limit=uses,
                )
            )


def _discount(v: Voucher, subtotal: float, fee: float) -> float:
    if v.kind == "shipping":
        amount = fee
    elif v.kind == "percent":
        amount = subtotal * v.value / 100
    else:
        amount = v.value
    if v.max_discount:
        amount = min(amount, v.max_discount)
    return round(max(0.0, min(amount, subtotal + fee)), 2)


def _detail(v: Voucher) -> str:
    if v.kind == "shipping":
        text = "Free shipping"
    elif v.kind == "percent":
        text = f"{v.value:g}% off"
    else:
        text = f"{money(v.value)} off"
    if v.kind != "fixed" and v.max_discount:
        text += f", up to {money(v.max_discount)}"
    return f"{text} · min. spend {money(v.min_spend)}"


for _hook in ("after_insert", "after_update", "after_delete"):
    event.listen(Voucher, _hook, lambda *_a: invalidate("vouchers:active"))


def use_key(user_id: int) -> str:
    return f"vouchers:use:{user_id}"


def _counts(session, user_id: int | None) -> dict[str, int]:
    query = select(Order.voucher_code, func.count()).where(
        Order.voucher_code != "", Order.status != "cancelled"
    )
    if user_id is not None:
        query = query.where(Order.user_id == user_id)
    return {code: n for code, n in session.exec(query.group_by(Order.voucher_code))}


def _usage(
    session, user_id: int
) -> tuple[dict[str, int], dict[str, int], dict[int, int]]:
    """What this customer used, what everyone claimed, and the extra uses an admin granted."""
    used = _counts(session, user_id)
    claimed = _counts(session, None)
    extras = {
        g.voucher_id: g.extra
        for g in session.exec(
            select(VoucherGrant).where(VoucherGrant.user_id == user_id)
        )
    }
    return used, claimed, extras


def _cached_usage(user_id: int):
    def load():
        with db_session() as session:
            return _usage(session, user_id)

    return cached_for(use_key(user_id), 5.0, load)


def _left(v: Voucher, usage) -> int:
    used, _claimed, extras = usage
    return max(0, v.per_user_limit + extras.get(v.id, 0) - used.get(v.code, 0))


def _blocked(v: Voucher, usage) -> str:
    """Why a customer cannot use this voucher, or an empty string."""
    if _left(v, usage) <= 0:
        return f"You have already used {v.code}."
    if v.quota and usage[1].get(v.code, 0) >= v.quota:
        return f"{v.code} has been fully claimed."
    return ""


def _active() -> list[Voucher]:
    """Active vouchers, shared for a moment so a remote database is not asked on every render."""

    def load():
        with db_session() as session:
            return session.exec(
                select(Voucher).where(Voucher.active == 1).order_by(Voucher.min_spend)
            ).all()

    return cached_for("vouchers:active", 300.0, load)


@stale_ok
def list_vouchers(subtotal: float, fee: float, user_id: int = 0) -> list[VoucherView]:
    rows = _active()
    usage = _cached_usage(user_id) if user_id else ({}, {}, {})
    out = []
    for v in rows:
        left = _left(v, usage) if user_id else v.per_user_limit
        blocked = _blocked(v, usage) if user_id else ""
        enough = subtotal >= v.min_spend and subtotal > 0
        ok = enough and not blocked
        out.append(
            VoucherView(
                code=v.code,
                title=v.title,
                detail=_detail(v),
                saving_label=f"-{money(_discount(v, subtotal, fee))}" if ok else "",
                eligible=ok,
                reason=blocked
                or ("" if enough else f"Spend {money(v.min_spend - subtotal)} more"),
                left=left,
                left_label=f"x{left}",
            )
        )
    return out


def discount_for(
    code: str, subtotal: float, fee: float, user_id: int = 0, session=None
) -> float:
    """0 when no code is given. Raises ValueError with a customer-facing reason.

    Pass the open `session` when placing an order so the limits are checked against the live database.
    """
    if not code:
        return 0.0
    v = next((row for row in _active() if row.code == code), None)
    if v is None:
        raise ValueError("That voucher is no longer available.")
    if subtotal < v.min_spend:
        raise ValueError(f"{v.code} needs a minimum spend of {money(v.min_spend)}.")
    if user_id:
        usage = (
            _usage(session, user_id) if session is not None else _cached_usage(user_id)
        )
        blocked = _blocked(v, usage)
        if blocked:
            raise ValueError(blocked)
    return _discount(v, subtotal, fee)


def set_limits(voucher_id: int, per_user: int, quota: int) -> str:
    if per_user < 1 or per_user > 999 or quota < 0 or quota > 100000:
        return "Uses per customer must be 1 or more, and the total can't be negative."
    with db_session() as session:
        v = session.get(Voucher, voucher_id)
        if v is None:
            return "That voucher no longer exists."
        v.per_user_limit, v.quota = per_user, quota
        session.commit()
    return ""


def grant_uses(voucher_id: int, username: str, extra: int) -> str:
    """Sets how many extra uses one customer has (0 removes the grant)."""
    from ..models import User

    if extra < 0 or extra > 999:
        return "Extra uses must be between 0 and 999."
    with db_session() as session:
        v = session.get(Voucher, voucher_id)
        user = session.exec(
            select(User).where(col(User.username) == username.strip())
        ).first()
        if v is None or user is None or user.role != "user":
            return "Enter the username of a customer."
        grant = session.exec(
            select(VoucherGrant).where(
                VoucherGrant.voucher_id == voucher_id, VoucherGrant.user_id == user.id
            )
        ).first()
        if grant is None:
            session.add(
                VoucherGrant(voucher_id=voucher_id, user_id=user.id, extra=extra)
            )
        else:
            grant.extra = extra
        session.commit()
        invalidate(use_key(user.id))
    return ""
