from typing import Any

from .. import product_names, services
from ..schemas import OrderView, ProductView, Stats
from .auth import AuthState
from .base import LiveMixin


class DashboardState(LiveMixin, AuthState):
    stats: Stats = Stats()
    recent: list[OrderView] = []
    attention: list[ProductView] = []
    chart: list[dict[str, Any]] = []

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        products, self.recent, totals = services.common.parallel(
            lambda: services.list_products(active_only=True),
            lambda: services.list_orders(limit=6),
            services.order_totals,
        )
        self.stats = services.compute_stats(products, totals)
        self.attention = [p for p in products if p.status in ("low", "out")]
        tightest = sorted(products, key=lambda p: p.stock / max(p.min_stock, 1))[:10]
        self.chart = [
            {"name": product_names.chart_label(p.name), "stock": p.stock, "reorder": p.min_stock}
            for p in tightest
        ]
