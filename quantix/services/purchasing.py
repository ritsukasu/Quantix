from datetime import timedelta

from sqlmodel import col, select

from ..db import db_session
from ..models import Product, PurchaseOrder, Supplier
from ..schemas import PurchaseView, SupplierView
from .common import money, now
from .stock import log_move


def list_suppliers() -> list[SupplierView]:
    with db_session() as session:
        rows = session.exec(select(Supplier).order_by(col(Supplier.name))).all()
        return [
            SupplierView(
                s.id,
                s.name,
                s.email,
                s.lead_days,
                [c for c in s.categories.split(",") if c],
            )
            for s in rows
        ]


def list_purchases() -> list[PurchaseView]:
    with db_session() as session:
        rows = session.exec(
            select(PurchaseOrder).order_by(col(PurchaseOrder.id).desc())
        ).all()
        products = {p.id: p for p in session.exec(select(Product))}
    return [
        PurchaseView(
            id=po.id,
            supplier=po.supplier,
            product=po.product,
            qty=po.qty,
            total_label=money(po.qty * po.unit_cost),
            status=po.status,
            created=po.created_at.strftime("%b %d"),
            expected=po.expected_at.strftime("%b %d"),
            product_id=po.product_id,
            image_url=products[po.product_id].image_url
            if po.product_id in products
            else "",
            sku=products[po.product_id].sku if po.product_id in products else "",
            unit_label=money(po.unit_cost),
        )
        for po in rows
    ]


def open_product_ids() -> set[int]:
    with db_session() as session:
        return set(
            session.exec(
                select(PurchaseOrder.product_id).where(PurchaseOrder.status == "open")
            )
        )


def create_purchase(supplier_name: str, product_name: str, qty: str) -> str | None:
    try:
        units = int(qty.replace(",", "").strip())
    except ValueError:
        return "Quantity must be a whole number."
    if units > 100000:
        return "Quantity is too large."
    if units <= 0:
        return "Quantity must be at least 1."
    with db_session() as session:
        supplier = session.exec(
            select(Supplier).where(Supplier.name == supplier_name)
        ).first()
        product = session.exec(
            select(Product).where(Product.name == product_name)
        ).first()
        if supplier is None or product is None:
            return "Choose a supplier and a product."
        carried = [c for c in supplier.categories.split(",") if c]
        if carried and product.category not in carried:
            return f"{supplier.name} doesn't supply {product.category}. Pick another supplier."
        open_po = session.exec(
            select(PurchaseOrder).where(
                PurchaseOrder.product_id == product.id, PurchaseOrder.status == "open"
            )
        ).first()
        if open_po:
            return (
                f"{product.name} already has an open purchase order (PO-{open_po.id}). "
                "Receive or cancel it before ordering again."
            )
        session.add(
            PurchaseOrder(
                supplier_id=supplier.id,
                supplier=supplier.name,
                product_id=product.id,
                product=product.name,
                qty=units,
                unit_cost=round(product.price * 0.72, 2),
                expected_at=now() + timedelta(days=supplier.lead_days),
            )
        )
        session.commit()
    return None


def settle_purchase(purchase_id: int, status: str, actor: str = "") -> bool:
    with db_session() as session:
        po = session.get(PurchaseOrder, purchase_id)
        if po is None or po.status != "open":
            return False
        if status == "received" and (product := session.get(Product, po.product_id)):
            product.stock += po.qty
            session.add(product)
            log_move(
                session, product, po.qty, "purchase", ref=f"PO-{po.id}", actor=actor
            )
        po.status = status
        session.add(po)
        session.commit()
    return True
