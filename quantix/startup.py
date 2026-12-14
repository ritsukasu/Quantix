import os
import secrets
from datetime import timedelta

from sqlmodel import select

from . import services
from .catalog_seed import PRODUCTS, SUPPLIERS, photo
from .community_seed import (
    CAST_REVIEWS,
    CUSTOMER_PASSWORD,
    DEMO_PURCHASES,
    EXTRA_REVIEWS,
    REVIEWERS,
    REVIEWS,
)
from .db import db_session
from .models import (
    AppMeta,
    Notification,
    Order,
    OrderEvent,
    OrderItem,
    Product,
    Review,
    ReviewLike,
    ReviewMedia,
    Supplier,
    User,
)
from .security import hash_password
from .services.common import now
from .services.orders import new_order_code
from .services.vouchers import seed_vouchers as services_seed_vouchers

ADMIN_USERNAME = os.getenv("QUANTIX_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("QUANTIX_ADMIN_PASSWORD") or "admin123"

DEMO_CUSTOMER = {
    "username": "demo",
    "password": os.getenv("QUANTIX_DEMO_PASSWORD") or "demo123",
    "full_name": "Ryan Valencia",
    "email": "ryan.valencia@mail.ph",
    "phone": "09619059028",
    "address": "Block 61 Lot 12 Glendale Homes, Brgy. Granada",
    "city": "Bacolod City",
    "province": "Negros Occidental",
    "postal_code": "6100",
}


def run_migrations() -> None:
    """Brings the schema to the latest Alembic revision (see quantix/migrations)."""
    from pathlib import Path

    from alembic import command
    from alembic.config import Config

    config = Config()
    config.set_main_option(
        "script_location", str(Path(__file__).resolve().parent / "migrations")
    )
    command.upgrade(config, "head")


SEED_VERSION = 8
COMMUNITY_VERSION = 3


def _meta(session, key: str) -> str:
    row = session.get(AppMeta, key)
    return row.value if row else ""


def _completed_order(session, user: User, product: Product, days_ago: int) -> None:
    placed = now() - timedelta(days=days_ago + 5)
    order = Order(
        code=new_order_code(session),
        user_id=user.id,
        customer=user.full_name,
        ship_email=user.email,
        ship_phone=user.phone,
        ship_address=f"{user.address}, {user.city}, {user.province} {user.postal_code}",
        subtotal=product.price,
        total=product.price,
        status="completed",
        payment_method="cod",
        courier="J&T Express",
        tracking_no="JT0000000000",
        created_at=placed,
    )
    session.add(order)
    session.flush()
    session.add(
        OrderItem(
            order_id=order.id,
            product_id=product.id,
            sku=product.sku,
            name=product.name,
            image_url=product.image_url,
            qty=1,
            unit_price=product.price,
        )
    )
    for offset, key, title in (
        (0, "placed", "Order placed"),
        (0, "confirmed", "Order confirmed"),
        (1, "shipped", "Shipped out"),
        (4, "delivered", "Delivered"),
        (4, "received", "Order received"),
    ):
        session.add(
            OrderEvent(
                order_id=order.id,
                key=key,
                title=title,
                occurs_at=placed + timedelta(days=offset),
            )
        )


def _seed_community(session) -> None:
    products = {p.sku: p for p in session.exec(select(Product))}
    users: dict[str, User] = {}
    for person in REVIEWERS:
        user = session.exec(
            select(User).where(User.username == person.username)
        ).first()
        if user is None:
            user = User(
                username=person.username,
                password_hash=hash_password(CUSTOMER_PASSWORD),
                full_name=person.full_name,
                email=f"{person.username.replace('.', '')}@mail.ph",
                phone="0917" + "".join(secrets.choice("0123456789") for _ in range(7)),
                address=person.address,
                city=person.city,
                province=person.province,
                postal_code="6100",
                email_verified=True,
            )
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
        users[person.username] = user
    for seed in (*REVIEWS, *EXTRA_REVIEWS, *CAST_REVIEWS):
        product, user = products.get(seed.sku), users[seed.username]
        if product is None:
            continue
        existing = session.exec(
            select(Review).where(
                Review.product_id == product.id, Review.user_id == user.id
            )
        ).first()
        if existing:
            if seed in CAST_REVIEWS and existing.body != seed.body:
                existing.body, existing.rating = seed.body, seed.rating
                session.add(existing)
            continue
        _completed_order(session, user, product, seed.days_ago)
        created = now() - timedelta(days=seed.days_ago)
        parts = user.full_name.split()
        author = parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1][0]}."
        review = Review(
            product_id=product.id,
            user_id=user.id,
            author=author,
            rating=seed.rating,
            body=seed.body,
            created_at=created,
            reply=seed.reply,
            reply_at=created + timedelta(days=1) if seed.reply else None,
        )
        session.add(review)
        session.flush()
        for photo_id in seed.photo_ids:
            session.add(
                ReviewMedia(
                    review_id=review.id, kind="image", source=photo(photo_id, 900)
                )
            )
        for username in seed.liked_by:
            session.add(ReviewLike(review_id=review.id, user_id=users[username].id))
    demo = session.exec(select(User).where(User.username == "demo")).first()
    if demo and not session.exec(select(Order).where(Order.user_id == demo.id)).first():
        for days, sku in enumerate(DEMO_PURCHASES, start=3):
            if sku in products:
                _completed_order(session, demo, products[sku], days)


def _seed() -> None:
    with db_session() as session:
        services_seed_vouchers(session)
        session.commit()
        if not session.exec(select(User)).first():
            session.add(
                User(
                    username=ADMIN_USERNAME,
                    password_hash=hash_password(ADMIN_PASSWORD),
                    role="admin",
                    full_name="Quantix Admin",
                    email_verified=True,
                )
            )
            demo = {k: v for k, v in DEMO_CUSTOMER.items() if k != "password"}
            demo_user = User(
                **demo,
                email_verified=True,
                password_hash=hash_password(DEMO_CUSTOMER["password"]),
            )
            session.add(demo_user)
            session.flush()
            session.add(
                Notification(
                    user_id=demo_user.id,
                    kind="welcome",
                    title="Welcome to Quantix",
                    body="Browse the latest gear. New products and discounts will show up here.",
                    link="/shop",
                )
            )
        elif (
            user := session.exec(select(User).where(User.username == "demo")).first()
        ) and not user.full_name:
            for key, value in DEMO_CUSTOMER.items():
                if key not in ("username", "password"):
                    setattr(user, key, value)
            session.add(user)
        existing = {p.sku: p for p in session.exec(select(Product))}
        for p in PRODUCTS:
            fields = {
                "brand": p.brand,
                "name": p.name,
                "category": p.category,
                "description": p.description,
                "image_url": p.image,
                "gallery": "\n".join(p.gallery),
                "compare_at": p.compare_at,
            }
            if row := existing.get(p.sku):
                if int(_meta(session, "seed_version") or 0) < SEED_VERSION:
                    for key, value in fields.items():
                        setattr(row, key, value)
                    session.add(row)
                continue
            session.add(
                Product(
                    sku=p.sku,
                    price=p.price,
                    stock=p.stock,
                    min_stock=p.low,
                    max_stock=p.high,
                    **fields,
                )
            )
        known = {row.name: row for row in session.exec(select(Supplier))}
        for name, email, lead, categories in SUPPLIERS:
            if row := known.get(name):
                if not row.categories:
                    row.categories = categories
                    session.add(row)
            else:
                session.add(
                    Supplier(
                        name=name, email=email, lead_days=lead, categories=categories
                    )
                )
        session.commit()
        if int(_meta(session, "seed_version") or 0) < SEED_VERSION:
            session.merge(AppMeta(key="seed_version", value=str(SEED_VERSION)))
        if not _meta(session, "verify_backfill"):
            for user in session.exec(select(User)):
                user.email_verified = True
                session.add(user)
            session.merge(AppMeta(key="verify_backfill", value="1"))
            session.commit()
        if int(_meta(session, "community_version") or 0) < COMMUNITY_VERSION:
            _seed_community(session)
            session.merge(
                AppMeta(key="community_version", value=str(COMMUNITY_VERSION))
            )
            session.commit()


def warn_default_credentials() -> None:
    """Shared databases should not keep the well-known sample passwords."""
    from sqlmodel import select

    from .db import IS_REMOTE, db_session
    from .models import User
    from .security import verify_password

    if not IS_REMOTE:
        return
    known = {"admin": "admin123", "demo": "demo123"}
    with db_session() as session:
        for user in session.exec(select(User).where(User.username.in_(list(known)))):  # type: ignore[attr-defined]
            if verify_password(known[user.username], user.password_hash):
                print(
                    f"WARNING: account '{user.username}' still uses its sample password. Change it in Admin > Users > Reset password."
                )


def init_db() -> None:
    from .services.media import _ffmpeg

    if _ffmpeg() is None:
        print(
            "WARNING: ffmpeg not found; review videos will not be converted. Run: pip install -r requirements.txt"
        )
    run_migrations()
    _seed()
    services.sync_order_ratings()
    warn_default_credentials()
