"""Stock movement history and the CSV exports built from it."""

import csv
import io

from sqlmodel import col, select

from ..db import db_session
from ..models import Product, StockMovement
from ..schemas import MovementView
from .common import stamp

REASONS = {
    "created": "New product",
    "edited": "Edited by admin",
    "adjust": "Manual adjustment",
    "set": "Stock count",
    "sale": "Order placed",
    "cancel": "Order cancelled",
    "purchase": "Purchase received",
}


def log_move(
    session, product: Product, change: int, reason: str, ref: str = "", actor: str = ""
) -> None:
    """Adds one history row inside the caller's transaction, so stock and history commit together."""
    if change == 0:
        return
    session.add(
        StockMovement(
            product_id=product.id,
            sku=product.sku,
            product_name=product.name,
            change=change,
            stock_after=product.stock,
            reason=reason,
            ref=ref,
            actor=actor,
        )
    )


def list_movements(needle: str = "", limit: int = 300) -> list[MovementView]:
    with db_session() as session:
        rows = session.exec(
            select(StockMovement)
            .order_by(col(StockMovement.id).desc())
            .limit(limit * 3 if needle else limit)
        ).all()
    term = needle.strip().lower()
    views = [
        MovementView(
            id=m.id,
            product_id=m.product_id,
            sku=m.sku,
            product_name=m.product_name,
            change=m.change,
            change_label=f"+{m.change}" if m.change > 0 else str(m.change),
            stock_after=m.stock_after,
            reason=REASONS.get(m.reason, m.reason),
            ref=m.ref,
            actor=m.actor,
            when=stamp(m.created_at),
        )
        for m in rows
        if not term
        or term in m.product_name.lower()
        or term in m.sku.lower()
        or term in m.ref.lower()
    ]
    return views[:limit]


def _csv(header: list[str], rows) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(header)
    for row in rows:
        writer.writerow(
            [
                ("'" + c) if isinstance(c, str) and c and c[0] in "=+-@" else c
                for c in row
            ]
        )
    return "\ufeff" + out.getvalue()


def inventory_csv() -> str:
    with db_session() as session:
        products = session.exec(select(Product).order_by(col(Product.name))).all()

    def status(p: Product) -> str:
        return (
            "out"
            if p.stock <= 0
            else "low"
            if p.stock <= p.min_stock
            else "over"
            if p.stock >= p.max_stock
            else "ok"
        )

    return _csv(
        [
            "SKU",
            "Name",
            "Brand",
            "Category",
            "Price",
            "Compare at",
            "Stock",
            "Low at",
            "Over at",
            "Status",
            "Archived",
        ],
        [
            [
                p.sku,
                p.name,
                p.brand,
                p.category,
                f"{p.price:.2f}",
                f"{p.compare_at:.2f}",
                p.stock,
                p.min_stock,
                p.max_stock,
                status(p),
                "yes" if p.archived else "no",
            ]
            for p in products
        ],
    )


def history_csv() -> str:
    rows = list_movements(limit=100000)
    return _csv(
        [
            "When",
            "SKU",
            "Product",
            "Change",
            "Stock after",
            "Reason",
            "Reference",
            "By",
        ],
        [
            [
                m.when,
                m.sku,
                m.product_name,
                m.change,
                m.stock_after,
                m.reason,
                m.ref,
                m.actor,
            ]
            for m in rows
        ],
    )
