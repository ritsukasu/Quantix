import logging
import os
import random
import string
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import case, func, update
from sqlmodel import Session, col, select

from ..db import db_session
from ..health import require_database, stale_ok
from ..models import (
    Notification,
    Order,
    OrderEvent,
    OrderItem,
    Product,
    Review,
    ReviewMedia,
    User,
)
from ..schemas import (
    MediaView,
    OrderLine,
    OrderView,
    PaymentOption,
    ProductView,
    RateItem,
    Stats,
    TimelineStep,
    TrackingEvent,
)
from .auth import validate_address
from .cache import invalidate
from .stock import log_move
from .vouchers import discount_for, use_key

log = logging.getLogger("quantix.orders")
from .common import (
    delivery_days,
    money,
    now,
    shipping_fee,
    sim_days,
    stamp,
    virtual_stamp,
)
from .notifications import admin_ids, notify, notify_admins
from .reviews import MAX_BODY, MAX_MEDIA, MIN_BODY, _author, media_url

COURIERS = {
    "SPX Express": "SPXPH",
    "J&T Express": "JT",
    "LBC Express": "LBC",
    "Flash Express": "FLPH",
    "Ninja Van": "NVPH",
}

TRACKING_PLAN = (
    (
        0.04,
        "track",
        "Parcel picked up",
        "{courier} collected your parcel from the seller",
    ),
    (0.18, "track", "Arrived at sorting facility", "{origin} Sorting Center"),
    (0.40, "track", "Departed sorting facility", "In transit to {city}"),
    (0.72, "track", "Arrived at delivery hub", "{city} Delivery Hub"),
    (
        0.86,
        "track",
        "Out for delivery",
        "Rider is on the way. Please prepare {total} in cash",
    ),
    (1.00, "delivered", "Delivered", "Parcel delivered to the recipient"),
)

PAY_HOURS = float(os.getenv("QUANTIX_PAY_HOURS", "24"))

PAYMENT_OPTIONS = (
    PaymentOption(
        "cod", "Cash on Delivery", "Pay the rider when your parcel arrives", "banknote"
    ),
    PaymentOption("gcash", "GCash", "Pay with your GCash wallet", "smartphone"),
    PaymentOption("maya", "Maya", "Pay with your Maya wallet", "wallet"),
    PaymentOption(
        "card", "Credit / Debit Card", "Visa, Mastercard and JCB", "credit-card"
    ),
    PaymentOption(
        "bank", "Online Bank Transfer", "BPI, BDO, UnionBank and more", "landmark"
    ),
)


def _logo(code: str) -> str:
    """URL of an official logo the owner dropped into assets/payments/, if any."""
    base = Path(__file__).resolve().parents[2] / "assets" / "payments"
    for ext in ("svg", "png", "webp"):
        if (base / f"{code}.{ext}").exists():
            return f"/payments/{code}.{ext}"
    return ""


PAYMENT_OPTIONS = tuple(
    PaymentOption(o.code, o.label, o.hint, o.icon, _logo(o.code))
    for o in PAYMENT_OPTIONS
)
PAYMENT_LABELS = {o.code: o.label for o in PAYMENT_OPTIONS}
REF_PREFIX = {"gcash": "GC", "maya": "MY", "card": "CC", "bank": "BT"}

STEPS = (
    ("placed", "Order Placed", "receipt"),
    ("confirmed", "Order Confirmed", "banknote"),
    ("shipped", "Shipped Out", "truck"),
    ("delivered", "Order Received", "package-check"),
    ("rated", "Order Rated", "star"),
)


class OrderError(Exception):
    pass


def _event(
    order_id: int, key: str, title: str, detail: str, when: datetime
) -> OrderEvent:
    return OrderEvent(
        order_id=order_id, key=key, title=title, detail=detail, occurs_at=when
    )


def new_order_code(session: Session) -> str:
    """36^6 combinations a day; the unique index on `code` would reject the rare repeat."""
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"QX{now():%y%m%d}{suffix}"


_advance_at = 0.0
ADVANCE_EVERY = float(os.getenv("QUANTIX_ADVANCE_SECONDS", "8"))


def _advance(session: Session) -> None:
    """Housekeeping runs at most every few seconds, not on every read (each run costs queries)."""
    global _advance_at
    if time.monotonic() - _advance_at < ADVANCE_EVERY:
        return
    _advance_at = time.monotonic()
    if ADVANCE_EVERY <= 0:
        _advance_now(session)
        return

    def later() -> None:
        try:
            with db_session() as own:
                _advance_now(own)
        except Exception:  # noqa: BLE001 - it simply runs again on the next due read
            pass

    threading.Thread(target=later, name="qx-advance", daemon=True).start()


def _advance_now(session: Session) -> None:
    """Delivers shipped orders when due and cancels online orders left unpaid."""
    changed = False
    shipped = list(session.exec(select(Order).where(Order.status == "shipped")))
    if shipped:
        due = set(
            session.exec(
                select(OrderEvent.order_id).where(
                    col(OrderEvent.order_id).in_([o.id for o in shipped]),
                    OrderEvent.key == "delivered",
                    OrderEvent.occurs_at <= now(),
                )
            )
        )
        for order in shipped:
            if order.id in due:
                moved = session.exec(
                    update(Order)
                    .where(col(Order.id) == order.id, Order.status == "shipped")
                    .values(status="delivered")
                )
                if moved.rowcount != 1:
                    continue
                changed = True
                session.add(
                    Notification(
                        user_id=order.user_id,
                        kind="order",
                        title=f"Order {order.code} delivered",
                        body="Confirm once you have received it.",
                        link=f"/my-orders/{order.id}",
                    )
                )
    for order in session.exec(
        select(Order).where(Order.status == "to_pay", col(Order.pay_by) <= now())
    ).all():
        reason = "Payment was not received in time"
        moved = session.exec(
            update(Order)
            .where(col(Order.id) == order.id, Order.status == "to_pay")
            .values(status="cancelled", cancel_reason=reason)
        )
        if moved.rowcount != 1:
            continue
        _restock(session, order.id)
        invalidate(use_key(order.user_id))
        changed = True
        session.add(_event(order.id, "cancelled", "Order cancelled", reason, now()))
        session.add(
            Notification(
                user_id=order.user_id,
                kind="order",
                title=f"Order {order.code} cancelled",
                body=reason,
                link=f"/my-orders/{order.id}",
            )
        )
    if changed:
        session.commit()


def _province(address: str) -> str:
    parts = [p.strip() for p in address.split(",")]
    return parts[-1].rsplit(" ", 1)[0] if parts and parts[-1] else ""


def _when(event: OrderEvent, shipped: OrderEvent | None) -> str:
    if (
        shipped
        and event.key in ("track", "delivered")
        and event.occurs_at >= shipped.occurs_at
    ):
        return virtual_stamp(event.occurs_at, shipped.occurs_at)
    return stamp(event.occurs_at)


def _steps(order: Order, events: list[OrderEvent]) -> list[TimelineStep]:
    shipped = next((e for e in events if e.key == "shipped"), None)
    first = {e.key: e for e in sorted(events, key=lambda e: e.occurs_at)}
    steps, current_set = [], order.status == "cancelled"
    for key, label, icon in STEPS:
        event = first.get(key)
        done = event is not None
        current = not done and not current_set
        current_set = current_set or current
        steps.append(
            TimelineStep(
                label, icon, _when(event, shipped) if event else "", done, current
            )
        )
    return steps


def _tracking(events: list[OrderEvent]) -> list[TrackingEvent]:
    shipped = next((e for e in events if e.key == "shipped"), None)
    shown = [
        e for e in events if e.key in ("shipped", "track", "delivered", "cancelled")
    ]
    shown.sort(key=lambda e: e.occurs_at, reverse=True)
    return [
        TrackingEvent(e.title, e.detail, _when(e, shipped), i == 0)
        for i, e in enumerate(shown)
    ]


def _eta(order: Order) -> str:
    if order.status in ("cancelled", "to_pay"):
        return ""
    days = delivery_days(_province(order.ship_address))
    start = order.created_at + timedelta(days=1)
    return f"{start:%b %d} - {start + timedelta(days=days):%b %d}"


def _view(
    order: Order, items: list[OrderItem], events: list[OrderEvent], detail: bool
) -> OrderView:
    lines = [
        OrderLine(
            i.name,
            i.sku,
            i.image_url,
            i.qty,
            money(i.unit_price),
            money(i.unit_price * i.qty),
            product_id=i.product_id,
        )
        for i in items
    ]
    visible = [e for e in events if e.occurs_at <= now()]
    return OrderView(
        id=order.id,
        code=order.code or f"QX{order.id:06d}",
        customer=order.customer,
        phone=order.ship_phone,
        email=order.ship_email,
        address=order.ship_address,
        status=order.status,
        created=stamp(order.created_at),
        total=order.total,
        total_label=money(order.total),
        subtotal_label=money(order.subtotal or order.total),
        shipping_label=money(order.shipping_fee),
        voucher_code=order.voucher_code,
        discount_label=f"-{money(order.discount)}" if order.discount else "",
        eta=_eta(order),
        payment_method=PAYMENT_LABELS.get(order.payment_method, order.payment_method),
        payment_code=order.payment_method,
        payment_ref=order.payment_ref,
        pay_by=stamp(order.pay_by) if order.pay_by else "",
        note=order.note,
        can_pay=order.status == "to_pay",
        courier=order.courier,
        tracking_no=order.tracking_no,
        cancel_reason=order.cancel_reason,
        rating=order.rating,
        summary=", ".join(f"{i.qty}× {i.name}" for i in items),
        units=sum(i.qty for i in items),
        can_cancel=order.status in ("pending", "to_pay"),
        can_ship=order.status == "pending",
        can_receive=order.status == "delivered",
        can_rate=order.status in ("completed", "rated"),
        lines=lines,
        steps=_steps(order, visible) if detail else [],
        tracking=_tracking(visible) if detail else [],
    )


def _build(session: Session, orders: list[Order], detail: bool) -> list[OrderView]:
    ids = [o.id for o in orders]
    items = (
        session.exec(select(OrderItem).where(col(OrderItem.order_id).in_(ids))).all()
        if ids
        else []
    )
    events = (
        session.exec(select(OrderEvent).where(col(OrderEvent.order_id).in_(ids))).all()
        if ids and detail
        else []
    )
    by_items: dict[int, list[OrderItem]] = {}
    by_events: dict[int, list[OrderEvent]] = {}
    for item in items:
        by_items.setdefault(item.order_id, []).append(item)
    for event in events:
        by_events.setdefault(event.order_id, []).append(event)
    return [
        _view(o, by_items.get(o.id, []), by_events.get(o.id, []), detail)
        for o in orders
    ]


@stale_ok
def list_orders(
    user_id: int | None = None, limit: int | None = None
) -> list[OrderView]:
    with db_session() as session:
        _advance(session)
        query = select(Order).order_by(col(Order.id).desc())
        if user_id is not None:
            query = query.where(Order.user_id == user_id)
        if limit:
            query = query.limit(limit)
        return _build(session, list(session.exec(query)), detail=False)


def get_order(order_id: int, user_id: int | None = None) -> OrderView | None:
    with db_session() as session:
        _advance(session)
        order = session.get(Order, order_id)
        if order is None or (user_id is not None and order.user_id != user_id):
            return None
        return _build(session, [order], detail=True)[0]


def place_order(
    user_id: int,
    lines: dict[int, int],
    payment: str = "cod",
    address: dict[str, str] | None = None,
    note: str = "",
    voucher: str = "",
) -> tuple[int, str]:
    require_database()
    if not lines:
        raise OrderError("Your cart is empty.")
    if any(q < 1 or q > 999 for q in lines.values()):
        raise OrderError("Choose a quantity between 1 and 999.")
    if payment not in PAYMENT_LABELS:
        raise OrderError("Choose a payment method.")
    with db_session() as session:
        user = session.get(User, user_id)
        if user is None:
            raise OrderError("Please sign in again.")
        ship = address or {
            "full_name": user.full_name,
            "phone": user.phone,
            "address": user.address,
            "city": user.city,
            "province": user.province,
            "postal_code": user.postal_code,
        }
        if validate_address(ship):
            raise OrderError(
                "Add a complete delivery address before placing your order."
            )
        products = {
            p.id: p
            for p in session.exec(
                select(Product).where(col(Product.id).in_(list(lines)))
            )
        }
        for pid, qty in lines.items():
            product = products.get(pid)
            available = product.stock if product and not product.archived else 0
            if qty > available:
                name = product.name if product else "An item"
                raise OrderError(f"{name}: only {available} left in stock.")
        subtotal = sum(products[pid].price * qty for pid, qty in lines.items())
        fee = shipping_fee(subtotal, ship.get("province", ""))
        try:
            discount = discount_for(voucher, subtotal, fee, user.id, session)
        except ValueError as error:
            raise OrderError(str(error)) from error
        placed = now()
        online = payment != "cod"
        order = Order(
            code=new_order_code(session),
            user_id=user.id,
            customer=ship["full_name"].strip(),
            ship_email=user.email,
            ship_phone=ship["phone"].strip(),
            ship_address=(
                f"{ship['address'].strip()}, {ship['city'].strip()}, "
                f"{ship['province'].strip()} {ship['postal_code'].strip()}"
            ),
            note=note.strip()[:200],
            subtotal=subtotal,
            shipping_fee=fee,
            voucher_code=voucher if discount else "",
            discount=discount,
            total=subtotal + fee - discount,
            payment_method=payment,
            payment_ref=(
                REF_PREFIX[payment] + "".join(random.choices(string.digits, k=10))
                if online
                else ""
            ),
            pay_by=placed + timedelta(hours=PAY_HOURS) if online else None,
            status="to_pay" if online else "pending",
            created_at=placed,
        )
        session.add(order)
        session.flush()
        for pid, qty in lines.items():
            product = products[pid]
            took = session.exec(
                update(Product)
                .where(
                    col(Product.id) == pid,
                    col(Product.stock) >= qty,
                    Product.archived == 0,
                )
                .values(stock=col(Product.stock) - qty)
            )
            if took.rowcount != 1:
                raise OrderError(
                    f"{product.name}: someone else just bought the last units."
                )
            session.refresh(product)
            log_move(
                session, product, -qty, "sale", ref=order.code, actor=user.username
            )
            session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=pid,
                    sku=product.sku,
                    name=product.name,
                    image_url=product.image_url,
                    qty=qty,
                    unit_price=product.price,
                )
            )
        session.add(
            _event(order.id, "placed", "Order placed", "Your order was placed", placed)
        )
        if not online:
            session.add(
                _event(
                    order.id,
                    "confirmed",
                    "Order confirmed",
                    "The seller confirmed your order",
                    placed + sim_days(0.04),
                )
            )
        code, order_id = order.code, order.id
        session.add(
            Notification(
                user_id=user_id,
                kind="order",
                title=f"Order {code} placed"
                if not online
                else f"Order {code} is waiting for payment",
                body="The seller is preparing your parcel."
                if not online
                else "Complete your payment to confirm the order.",
                link=f"/my-orders/{order_id}",
            )
        )
        for admin_id in admin_ids(session):
            session.add(
                Notification(
                    user_id=admin_id,
                    kind="order",
                    title=f"New order {code}",
                    body=f"From {user.full_name or user.username} · {money(order.total)}",
                    link=f"/orders/{order_id}",
                )
            )
        session.commit()
    invalidate(use_key(user_id))
    log.info(
        "order placed", extra={"order": code, "user_id": user_id, "lines": len(lines)}
    )
    return order_id, code


def pay_order(order_id: int, user_id: int) -> bool:
    """Demo payment: marks a waiting online order as paid and confirmed."""
    with db_session() as session:
        _advance(session)
        order = session.get(Order, order_id)
        if order is None or order.user_id != user_id or order.status != "to_pay":
            return False
        paid = now()
        order.status, order.paid_at = "pending", paid
        session.add(order)
        session.add(
            _event(
                order.id,
                "paid",
                "Payment received",
                PAYMENT_LABELS[order.payment_method],
                paid,
            )
        )
        session.add(
            _event(
                order.id,
                "confirmed",
                "Order confirmed",
                "The seller confirmed your order",
                paid + sim_days(0.04),
            )
        )
        session.commit()
        code = order.code
    notify(
        user_id,
        "order",
        f"Payment received for {code}",
        "Your order is confirmed.",
        f"/my-orders/{order_id}",
    )
    return True


def ship_order(order_id: int) -> bool:
    with db_session() as session:
        order = session.get(Order, order_id)
        if order is None or order.status != "pending":
            return False
        courier, prefix = list(COURIERS.items())[order.id % len(COURIERS)]
        order.courier = courier
        order.tracking_no = prefix + "".join(random.choices(string.digits, k=10))
        order.status = "shipped"
        city = (
            order.ship_address.split(",")[-2].strip()
            if order.ship_address.count(",") >= 2
            else "your area"
        )
        days = delivery_days(_province(order.ship_address))
        shipped = now()
        session.add(order)
        session.add(
            _event(order.id, "shipped", "Shipped out", f"Handed to {courier}", shipped)
        )
        for fraction, key, title, detail in TRACKING_PLAN:
            if order.payment_method != "cod":
                detail = detail.split(". Please")[0]
            text = detail.format(
                courier=courier, city=city, origin="Cebu", total=money(order.total)
            )
            session.add(
                _event(order.id, key, title, text, shipped + sim_days(days * fraction))
            )
        session.commit()
        user_id, code = order.user_id, order.code
    notify(
        user_id,
        "order",
        f"Order {code} shipped out",
        f"Handed to {courier}",
        f"/my-orders/{order_id}",
    )
    return True


def _restock(session: Session, order_id: int) -> None:
    code = session.get(Order, order_id).code
    for item in session.exec(select(OrderItem).where(OrderItem.order_id == order_id)):
        session.exec(
            update(Product)
            .where(col(Product.id) == item.product_id)
            .values(stock=col(Product.stock) + item.qty)
        )
        if product := session.get(Product, item.product_id):
            session.refresh(product)
            log_move(session, product, item.qty, "cancel", ref=code)


def cancel_order(order_id: int, reason: str, user_id: int | None = None) -> bool:
    with db_session() as session:
        order = session.get(Order, order_id)
        if order is None or order.status not in ("pending", "to_pay"):
            return False
        if user_id is not None and order.user_id != user_id:
            return False
        moved = session.exec(
            update(Order)
            .where(
                col(Order.id) == order_id, col(Order.status).in_(["pending", "to_pay"])
            )
            .values(status="cancelled", cancel_reason=reason)
        )
        if moved.rowcount != 1:
            return False
        _restock(session, order_id)
        session.add(_event(order_id, "cancelled", "Order cancelled", reason, now()))
        session.commit()
        owner, code = order.user_id, order.code
    invalidate(use_key(owner))
    notify(owner, "order", f"Order {code} cancelled", reason, f"/my-orders/{order_id}")
    if user_id is not None:
        notify_admins(
            "order", f"Order {code} was cancelled", reason, f"/orders/{order_id}"
        )
    return True


def confirm_received(order_id: int, user_id: int) -> bool:
    with db_session() as session:
        _advance(session)
        order = session.get(Order, order_id)
        if order is None or order.user_id != user_id or order.status != "delivered":
            return False
        order.status = "completed"
        session.add(order)
        session.add(
            _event(
                order_id, "received", "Order received", "Buyer confirmed receipt", now()
            )
        )
        session.commit()
    return True


def rate_order(order_id: int, user_id: int, stars: int) -> bool:
    """Rate (or re-rate) a received order. The stars also land on each product's reviews."""
    stars = max(1, min(5, stars))
    with db_session() as session:
        order = session.get(Order, order_id)
        if (
            order is None
            or order.user_id != user_id
            or order.status not in ("completed", "rated")
        ):
            return False
        first = order.rating == 0
        order.rating = stars
        session.add(order)
        user = session.get(User, user_id)
        author = _author(user.full_name, user.username) if user is not None else ""
        product_ids = {
            row.product_id
            for row in session.exec(
                select(OrderItem).where(OrderItem.order_id == order_id)
            ).all()
            if row.product_id
        }
        for product_id in product_ids:
            review = session.exec(
                select(Review).where(
                    Review.user_id == user_id, Review.product_id == product_id
                )
            ).first()
            if review is None:
                session.add(
                    Review(
                        product_id=product_id,
                        user_id=user_id,
                        author=author,
                        rating=stars,
                    )
                )
            else:
                review.rating = stars
                session.add(review)
        session.add(
            _event(
                order_id,
                "rated",
                "Order rated" if first else "Rating updated",
                f"{stars} of 5 stars",
                now(),
            )
        )
        session.commit()
    return True


def rate_items(order_id: int, user_id: int) -> list[RateItem]:
    """The products of a received order with whatever the buyer already wrote about them."""
    with db_session() as session:
        order = session.get(Order, order_id)
        if (
            order is None
            or order.user_id != user_id
            or order.status not in ("completed", "rated")
        ):
            return []
        items: dict[int, RateItem] = {}
        for row in session.exec(
            select(OrderItem).where(OrderItem.order_id == order_id)
        ).all():
            if not row.product_id or row.product_id in items:
                continue
            items[row.product_id] = RateItem(row.product_id, row.name, row.image_url)
        reviews = session.exec(
            select(Review).where(
                Review.user_id == user_id,
                col(Review.product_id).in_(list(items) or [0]),
            )
        ).all()
        for review in reviews:
            item = items[review.product_id]
            item.rating, item.body = review.rating, review.body
            item.media = [
                MediaView(media_url(m.source), m.kind, m.source)
                for m in session.exec(
                    select(ReviewMedia).where(ReviewMedia.review_id == review.id)
                ).all()
            ]
        return list(items.values())


def review_order(
    order_id: int, user_id: int, entries: list[RateItem], anonymous: bool = False
) -> str | None:
    """Saves a star rating, comment and photos for each product of a received order."""
    from .reviews import _masked

    if not entries:
        return "Nothing to rate."
    for entry in entries:
        body = entry.body.strip()
        if not 1 <= entry.rating <= 5:
            return "Choose a star rating for every product."
        if body and len(body) < MIN_BODY:
            return f"Write at least {MIN_BODY} characters, or leave the comment empty."
        if len(body) > MAX_BODY:
            return f"Reviews are limited to {MAX_BODY} characters."
    with db_session() as session:
        order = session.get(Order, order_id)
        if (
            order is None
            or order.user_id != user_id
            or order.status not in ("completed", "rated")
        ):
            return "You can rate an order after you have received it."
        user = session.get(User, user_id)
        if user is None:
            return "Sign in again to rate this order."
        allowed = {
            row.product_id
            for row in session.exec(
                select(OrderItem).where(OrderItem.order_id == order_id)
            ).all()
        }
        author = (
            _masked(user.username)
            if anonymous
            else _author(user.full_name, user.username)
        )
        for entry in entries:
            if entry.product_id not in allowed:
                return "That product is not part of this order."
            review = session.exec(
                select(Review).where(
                    Review.user_id == user_id, Review.product_id == entry.product_id
                )
            ).first()
            if review is None:
                review = Review(product_id=entry.product_id, user_id=user_id)
            review.rating, review.body, review.author = (
                entry.rating,
                entry.body.strip(),
                author,
            )
            session.add(review)
            session.flush()
            for old in session.exec(
                select(ReviewMedia).where(ReviewMedia.review_id == review.id)
            ).all():
                session.delete(old)
            for media in entry.media[:MAX_MEDIA]:
                session.add(
                    ReviewMedia(
                        review_id=review.id, kind=media.kind, source=media.source
                    )
                )
        first = order.rating == 0
        order.rating = round(sum(e.rating for e in entries) / len(entries))
        session.add(order)
        session.add(
            _event(
                order_id,
                "rated",
                "Order rated" if first else "Review updated",
                f"{order.rating} of 5 stars",
                now(),
            )
        )
        session.commit()
        summary = f"{author} gave {order.rating} of 5 stars on order {order.code}"
    notify_admins("new_review", "New customer review", summary, "/reviews")
    return None


def order_totals() -> tuple[float, int]:
    """Revenue and open-order count in one query."""
    with db_session() as session:
        revenue, open_orders = session.exec(
            select(
                func.coalesce(
                    func.sum(
                        case(
                            (
                                col(Order.status).notin_(["cancelled", "to_pay"]),
                                Order.total,
                            ),
                            else_=0.0,
                        )
                    ),
                    0.0,
                ),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                col(Order.status).in_(
                                    ["pending", "shipped", "delivered"]
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ),
            )
        ).one()
    return float(revenue), int(open_orders)


def compute_stats(
    products: list[ProductView], totals: tuple[float, int] | None = None
) -> Stats:
    """Totals come from the database, so the dashboard stays fast with thousands of orders."""
    revenue, open_orders = totals or order_totals()
    return Stats(
        revenue=money(revenue),
        open_orders=open_orders,
        attention=sum(p.status in ("low", "out") for p in products),
        inventory_value=money(sum(p.price * p.stock for p in products)),
    )


def sync_order_ratings() -> int:
    """Make sure every rated order has its stars on the product reviews (older data, imports)."""
    made = 0
    with db_session() as session:
        for order in session.exec(select(Order).where(Order.rating > 0)):
            user = session.get(User, order.user_id)
            author = _author(user.full_name, user.username) if user is not None else ""
            for item in session.exec(
                select(OrderItem).where(OrderItem.order_id == order.id)
            ):
                if not item.product_id:
                    continue
                exists = session.exec(
                    select(Review.id).where(
                        Review.user_id == order.user_id,
                        Review.product_id == item.product_id,
                    )
                ).first()
                if exists is None:
                    session.add(
                        Review(
                            product_id=item.product_id,
                            user_id=order.user_id,
                            author=author,
                            rating=order.rating,
                        )
                    )
                    made += 1
        session.commit()
    return made
