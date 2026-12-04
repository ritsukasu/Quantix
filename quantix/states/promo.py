"""Home-page promotions: the banner carousel and the sale figures that feed it."""

import reflex as rx

from .. import services
from ..health import DatabaseBusy
from ..schemas import ProductView, VoucherView
from .catalog import CatalogState

AD_COUNT = 4


class PromoState(CatalogState):
    ad: int = 0

    @rx.var
    def deals(self) -> list[ProductView]:
        on_sale = [p for p in self.products if p.compare_value > p.price > 0]
        on_sale.sort(key=lambda p: p.price / p.compare_value)
        return on_sale[:2] if len(on_sale) >= 2 else (on_sale + self.products)[:2]

    @rx.var
    def sale_count(self) -> int:
        return sum(1 for p in self.products if p.compare_value > p.price > 0)

    @rx.var
    def top_discount(self) -> str:
        best = max((1 - p.price / p.compare_value for p in self.products if p.compare_value > p.price > 0), default=0)
        return f"{round(best * 100)}%" if best else ""

    @rx.var
    def feature_a(self) -> ProductView:
        """Banner 1: the deepest discount (or the first product with a photo)."""
        shown = [p for p in self.products if p.image_url]
        if not shown:
            return ProductView()
        return min(shown, key=lambda p: p.price / p.compare_value if p.compare_value > p.price > 0 else 2)

    @rx.var
    def feature_b(self) -> ProductView:
        """Banner 2: a well-reviewed in-stock product from a different category."""
        first = self.feature_a
        pool = [p for p in self.products if p.image_url and p.stock > 0 and p.category != first.category and p.id != first.id]
        if not pool:
            return ProductView()
        return max(pool, key=lambda p: (p.review_count, p.price))

    @rx.var
    def promo_codes(self) -> list[VoucherView]:
        try:
            return services.list_vouchers(0, 0)[:3]
        except DatabaseBusy:
            return []

    @rx.event
    def next_ad(self, _timestamp: str = ""):
        self.ad = (self.ad + 1) % AD_COUNT

    @rx.event
    def step_ad(self, delta: int):
        self.ad = (self.ad + delta) % AD_COUNT

    @rx.event
    def set_ad(self, index: int):
        self.ad = index
