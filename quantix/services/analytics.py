"""Sales and stock figures for the admin charts, aggregated by the database."""

from datetime import date, datetime, time, timedelta

from sqlalchemy import func
from sqlmodel import col, select

from ..db import db_session
from ..health import stale_ok
from ..models import Order, OrderItem, Product
from ..schemas import AnalyticsView

PIPELINE = ("to_pay", "pending", "shipped", "delivered", "completed", "cancelled")
NOT_SALES = ("cancelled", "to_pay")
MAX_DAYS = 90


def _short(text: str, limit: int = 24) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


@stale_ok
def snapshot(days: int = 14) -> AnalyticsView:
    days = min(max(int(days), 1), MAX_DAYS)
    first = date.today() - timedelta(days=days - 1)
    start = datetime.combine(first, time.min)
    sold = col(Order.status).notin_(NOT_SALES)
    day = func.date(Order.created_at)

    with db_session() as session:
        daily = session.exec(
            select(day, func.count(), func.coalesce(func.sum(Order.total), 0.0))
            .where(col(Order.created_at) >= start, sold)
            .group_by(day)
        ).all()
        statuses = session.exec(
            select(Order.status, func.count())
            .where(col(Order.created_at) >= start)
            .group_by(Order.status)
        ).all()
        units = session.exec(
            select(func.coalesce(func.sum(OrderItem.qty), 0))
            .join(Order, col(Order.id) == col(OrderItem.order_id))
            .where(col(Order.created_at) >= start, sold)
        ).one()
        top = session.exec(
            select(OrderItem.name, func.sum(OrderItem.qty).label("units"))
            .join(Order, col(Order.id) == col(OrderItem.order_id))
            .where(col(Order.created_at) >= start, sold)
            .group_by(OrderItem.name)
            .order_by(func.sum(OrderItem.qty).desc(), OrderItem.name)
            .limit(6)
        ).all()
        stock = session.exec(
            select(
                Product.category,
                func.coalesce(func.sum(Product.stock * Product.price), 0.0),
            )
            .where(Product.archived == 0)
            .group_by(Product.category)
            .order_by(func.sum(Product.stock * Product.price).desc())
        ).all()

    by_day = {str(d)[:10]: (int(n), float(total)) for d, n, total in daily}
    trend = []
    for offset in range(days):
        d = first + timedelta(days=offset)
        orders, revenue = by_day.get(d.isoformat(), (0, 0.0))
        trend.append(
            {
                "day": d.strftime("%b %d").replace(" 0", " "),
                "revenue": round(revenue, 2),
                "orders": orders,
            }
        )

    counts = dict(statuses)
    return AnalyticsView(
        revenue=sum(t["revenue"] for t in trend),
        orders=sum(t["orders"] for t in trend),
        units=int(units),
        trend=trend,
        statuses=[
            {"key": k, "orders": int(counts[k])} for k in PIPELINE if counts.get(k)
        ],
        top=[{"name": _short(name), "units": int(n)} for name, n in top],
        categories=[
            {"name": _short(name, 16), "value": round(float(v) / 1000, 1)}
            for name, v in stock
        ],
    )
