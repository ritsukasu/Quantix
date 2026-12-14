"""Sales and vouchers the admin controls.

A sale keeps the original price in `compare_at` and lowers `price`, so every price on
the site (shop, cart, checkout) follows it, and ending the sale restores the original.
"""

from sqlmodel import col, select

from ..db import db_session
from ..models import Product, Voucher
from ..schemas import SaleView, VoucherAdminView
from .common import money
from .notifications import notify_customers
from .vouchers import _counts, _detail

KINDS = ("fixed", "percent", "shipping")


def list_sales() -> list[SaleView]:
    with db_session() as session:
        rows = session.exec(
            select(Product)
            .where(Product.compare_at > Product.price, Product.archived == 0)
            .order_by(col(Product.name))
        ).all()
    return [
        SaleView(
            id=p.id,
            name=p.name,
            image_url=p.image_url,
            category=p.category,
            was_label=money(p.compare_at),
            now_label=money(p.price),
            percent_label=f"-{round((1 - p.price / p.compare_at) * 100)}%",
        )
        for p in rows
    ]


def start_sale(
    scope: str, category: str, product_id: int, percent: float
) -> tuple[int, str]:
    """scope is 'all', 'category' or 'product'. Returns (products changed, error)."""
    if not 1 <= percent <= 90:
        return 0, "Enter a discount between 1% and 90%."
    with db_session() as session:
        query = select(Product).where(Product.archived == 0)
        if scope == "category":
            query = query.where(Product.category == category)
        elif scope == "product":
            query = query.where(Product.id == product_id)
        changed = 0
        for p in session.exec(query):
            base = p.compare_at if p.compare_at > p.price else p.price
            p.compare_at = base
            p.price = round(base * (1 - percent / 100), 2)
            changed += 1
        if not changed:
            return 0, "No products matched."
        session.commit()
    notify_customers(
        "promo",
        f"{percent:g}% off is live",
        "Prices are already lowered in the shop.",
        "/shop",
    )
    return changed, ""


def end_sale(product_id: int | None = None) -> None:
    """Restore original prices for one product, or for every product when id is None."""
    with db_session() as session:
        query = select(Product).where(Product.compare_at > Product.price)
        if product_id is not None:
            query = query.where(Product.id == product_id)
        for p in session.exec(query):
            p.price, p.compare_at = p.compare_at, 0.0
        session.commit()


def admin_vouchers() -> list[VoucherAdminView]:
    with db_session() as session:
        rows = session.exec(select(Voucher).order_by(col(Voucher.min_spend))).all()
        claimed = _counts(session, None)
    return [
        VoucherAdminView(
            v.id,
            v.code,
            v.title,
            _detail(v),
            bool(v.active),
            v.per_user_limit,
            v.quota,
            claimed.get(v.code, 0),
            _limits(v.per_user_limit, v.quota, claimed.get(v.code, 0)),
        )
        for v in rows
    ]


def _limits(per_user: int, quota: int, claimed: int) -> str:
    each = "1 use per customer" if per_user == 1 else f"{per_user} uses per customer"
    total = f"{claimed} of {quota} claimed" if quota else f"{claimed} claimed"
    return f"{each} · {total}"


def save_voucher(
    code: str,
    title: str,
    kind: str,
    value: str,
    min_spend: str,
    cap: str,
    uses: str = "1",
    quota: str = "0",
) -> str:
    code = code.strip().upper().replace(" ", "")
    if not (3 <= len(code) <= 20) or not code.isalnum():
        return "Codes are 3 to 20 letters or numbers."
    if kind not in KINDS:
        return "Choose a voucher type."
    try:
        amount = float(value or 0)
        minimum = float(min_spend or 0)
        limit = float(cap or 0)
        per_user = int(uses or 1)
        total = int(quota or 0)
    except ValueError:
        return "Use numbers for the amounts."
    if per_user < 1 or per_user > 999 or total < 0:
        return "Uses per customer must be 1 or more."
    if min(amount, minimum, limit) < 0 or (kind != "shipping" and amount <= 0):
        return "Amounts must be positive."
    if kind == "percent" and amount > 90:
        return "A percentage voucher can be at most 90%."
    with db_session() as session:
        if session.exec(select(Voucher.id).where(Voucher.code == code)).first():
            return "That code already exists."
        session.add(
            Voucher(
                code=code,
                title=title.strip() or code,
                kind=kind,
                value=amount,
                min_spend=minimum,
                max_discount=limit,
                per_user_limit=per_user,
                quota=total,
            )
        )
        session.commit()
    notify_customers(
        "promo", f"New voucher {code}", title.strip() or "Use it at checkout.", "/cart"
    )
    return ""


def toggle_voucher(voucher_id: int) -> None:
    with db_session() as session:
        v = session.get(Voucher, voucher_id)
        if v:
            v.active = 0 if v.active else 1
            session.commit()


def delete_voucher(voucher_id: int) -> None:
    with db_session() as session:
        v = session.get(Voucher, voucher_id)
        if v:
            session.delete(v)
            session.commit()
