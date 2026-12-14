import copy
import re

from sqlalchemy import func
from sqlmodel import col, delete, select

from .. import product_names
from ..db import db_session
from ..health import stale_ok
from ..models import Product, PurchaseOrder, Review, ReviewLike, ReviewMedia
from ..schemas import ProductView
from .cache import cached
from .common import money
from .notifications import notify_customers
from .stock import log_move


def stock_status(stock: int, low: int, high: int) -> str:
    if stock <= 0:
        return "out"
    if stock <= low:
        return "low"
    if stock > high:
        return "over"
    return "ok"


def _short(text: str, limit: int = 190) -> str:
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    text = " ".join(line for line in lines if not line.startswith("•"))[
        :600
    ] or " ".join(lines)
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


def _images(p: Product) -> list[str]:
    extra = [
        line.strip()
        for line in p.gallery.split("\n")
        if line.strip().startswith("http")
    ]
    seen: list[str] = []
    for url in [p.image_url, *extra]:
        if url and url not in seen:
            seen.append(url)
    return seen


_HD_RULES = (
    (r"_\d{3,4}x(\.(?:png|jpe?g|webp))", r"_2000x\1"),
    (r"([?&]width=)\d+", r"\g<1>1400"),
    (r"w_544,h_466,ar_7:6", "w_1200,h_1029,ar_7:6"),
    (r"wid=\d+", "wid=1400"),
    (r"io=width:\d+,height:\d+", "io=width:1600,height:1600"),
    (
        r"w=1200&h=600&fit=fill&fm=jpg&q=85",
        "w=1400&h=1400&fit=pad&bg=rgb:ffffff&fm=png",
    ),
)


def hd(url: str) -> str:
    """Ask each brand CDN for a large version, padded rather than cropped, so photos stay sharp."""
    for pattern, repl in _HD_RULES:
        url = re.sub(pattern, repl, url)
    return url


def colour_of(name: str) -> str:
    found = re.search(r"\(([^()\d]+)\)\s*$", name)
    return found.group(1).strip() if found else ""


def _view(p: Product, rating: tuple[float, int] | None = None) -> ProductView:
    avg, count = rating or (0.0, 0)
    product_names.learn(p.name)
    return ProductView(
        id=p.id,
        sku=p.sku,
        name=p.name,
        category=p.category,
        image_url=hd(p.image_url),
        images=[hd(u) for u in _images(p)],
        gallery_text=p.gallery,
        archived=bool(p.archived),
        price=p.price,
        price_label=money(p.price),
        color=colour_of(p.name),
        brand=p.brand,
        description=p.description,
        short_description=_short(p.description),
        compare_value=p.compare_at,
        compare_label=money(p.compare_at) if p.compare_at > p.price else "",
        discount_label=(
            f"-{round((1 - p.price / p.compare_at) * 100)}%"
            if p.compare_at > p.price
            else ""
        ),
        points=int(p.price // 100),
        stock=p.stock,
        min_stock=p.min_stock,
        max_stock=p.max_stock,
        status=stock_status(p.stock, p.min_stock, p.max_stock),
        fill=min(100, round(p.stock / max(p.max_stock, 1) * 100)),
        reorder_qty=max(0, (p.min_stock + p.max_stock) // 2 - p.stock),
        rating_label=f"{avg:.1f}" if count else "",
        review_count=count,
    )


def _ratings(session) -> dict[int, tuple[float, int]]:
    rows = session.exec(
        select(Review.product_id, func.avg(Review.rating), func.count()).group_by(
            Review.product_id
        )
    ).all()
    return {pid: (float(avg), int(n)) for pid, avg, n in rows}


@stale_ok
def list_products(active_only: bool = False) -> list[ProductView]:
    """active_only hides archived items (the storefront view). Shared for ~1.5 s."""
    return copy.deepcopy(
        cached(("products", active_only), lambda: _list_products(active_only))
    )


def _list_products(active_only: bool) -> list[ProductView]:
    stars = (
        select(
            Review.product_id.label("pid"),
            func.avg(Review.rating).label("avg"),
            func.count().label("n"),
        )
        .group_by(Review.product_id)
        .subquery()
    )
    with db_session() as session:
        query = (
            select(Product, stars.c.avg, stars.c.n)
            .join(stars, stars.c.pid == Product.id, isouter=True)
            .order_by(col(Product.name))
        )
        if active_only:
            query = query.where(Product.archived == 0)
        return [
            _view(p, (float(avg), int(n)) if n else None)
            for p, avg, n in session.exec(query).all()
        ]


def set_archived(product_id: int, archived: bool) -> bool:
    with db_session() as session:
        if product := session.get(Product, product_id):
            product.archived = int(archived)
            session.add(product)
            session.commit()
            return True
    return False


@stale_ok
def get_product(product_id: int) -> ProductView | None:
    with db_session() as session:
        product = session.get(Product, product_id)
        return _view(product, _ratings(session).get(product_id)) if product else None


def related_products(product_id: int, limit: int = 8) -> list[ProductView]:
    with db_session() as session:
        current = session.get(Product, product_id)
        if current is None:
            return []
        rows = session.exec(select(Product).where(Product.id != product_id)).all()
        ratings = _ratings(session)

    def rank(p: Product) -> tuple[int, int, float]:
        same_category = p.category == current.category
        same_brand = bool(current.brand) and p.brand == current.brand
        return (not same_category, not same_brand, abs(p.price - current.price))

    return [_view(p, ratings.get(p.id)) for p in sorted(rows, key=rank)[:limit]]


def save_product(product_id: int, data: dict[str, str], actor: str = "") -> str | None:
    try:
        fields = {
            "sku": data["sku"].strip().upper(),
            "name": data["name"].strip(),
            "category": data["category"].strip() or "General",
            "brand": data.get("brand", "").strip(),
            "description": data.get("description", "").strip(),
            "image_url": data["image_url"].strip(),
            "gallery": "\n".join(
                line.strip()
                for line in data.get("gallery", "").splitlines()
                if line.strip().startswith("http")
            ),
            "price": float(data["price"]),
            "compare_at": float(data.get("compare_at") or 0),
            "stock": int(data["stock"]),
            "min_stock": int(data["min_stock"]),
            "max_stock": int(data["max_stock"]),
        }
    except (KeyError, ValueError):
        return "Price must be a number and stock levels whole numbers."
    if not fields["sku"] or not fields["name"]:
        return "SKU and name are required."
    if min(fields["price"], fields["stock"], fields["min_stock"]) < 0:
        return "Values cannot be negative."
    if fields["compare_at"] < 0:
        return "Values cannot be negative."
    if fields["max_stock"] < fields["min_stock"]:
        return "Over-stock level must be at least the low-stock level."
    with db_session() as session:
        clash = session.exec(
            select(Product).where(Product.sku == fields["sku"])
        ).first()
        if clash and clash.id != product_id:
            return "That SKU already exists."
        existing = session.get(Product, product_id) if product_id else None
        before = existing.price if existing else None
        before_stock = existing.stock if existing else 0
        product = existing or Product(**fields)
        for key, value in fields.items():
            setattr(product, key, value)
        session.add(product)
        session.flush()
        log_move(
            session,
            product,
            product.stock - before_stock,
            "created" if existing is None else "edited",
            actor=actor,
        )
        session.commit()
        name, new_id, price = product.name, product.id, product.price
        on_sale = product.compare_at > price
    if existing is None:
        notify_customers(
            "product",
            f"New arrival: {name}",
            f"Now available for {money(price)}.",
            f"/product/{new_id}",
        )
    elif on_sale and (before is None or price < before):
        notify_customers(
            "discount",
            f"Price drop: {name}",
            f"Now {money(price)}, down from {money(before)}.",
            f"/product/{new_id}",
        )
    return None


def delete_product(product_id: int) -> None:
    with db_session() as session:
        if product := session.get(Product, product_id):
            review_ids = [
                r
                for r in session.exec(
                    select(Review.id).where(Review.product_id == product_id)
                )
            ]
            if review_ids:
                session.exec(
                    delete(ReviewMedia).where(
                        col(ReviewMedia.review_id).in_(review_ids)
                    )
                )
                session.exec(
                    delete(ReviewLike).where(col(ReviewLike.review_id).in_(review_ids))
                )
                session.exec(delete(Review).where(col(Review.id).in_(review_ids)))
            session.exec(
                delete(PurchaseOrder).where(PurchaseOrder.product_id == product_id)
            )
            session.delete(product)
            session.commit()


def set_stock(product_id: int, value: str, actor: str = "") -> bool:
    try:
        stock = int(value.replace(",", "").strip())
    except ValueError:
        return False
    if stock < 0 or stock > 100000:
        return False
    with db_session() as session:
        if product := session.get(Product, product_id):
            change, product.stock = stock - product.stock, stock
            session.add(product)
            log_move(session, product, change, "set", actor=actor)
            session.commit()
            return True
    return False


def adjust_stock(product_id: int, delta: int, actor: str = "") -> None:
    with db_session() as session:
        if product := session.get(Product, product_id):
            before = product.stock
            product.stock = max(0, product.stock + delta)
            session.add(product)
            log_move(session, product, product.stock - before, "adjust", actor=actor)
            session.commit()
