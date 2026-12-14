import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import ProductView, PurchaseView, SupplierView
from .auth import AuthState
from .base import LiveMixin, offload
from .pager import PagerMixin
from .purchase_form import PurchaseFormMixin

PAGE_SIZE = 5


class PurchasingState(PurchaseFormMixin, PagerMixin, LiveMixin, AuthState):
    purchases: list[PurchaseView] = []
    suppliers: list[SupplierView] = []
    _products: list[ProductView] = []
    open_products: list[int] = []

    @rx.var(cache=True)
    def page_count(self) -> int:
        return max(1, -(-len(self.purchases) // PAGE_SIZE))

    @rx.var(cache=True)
    def page_items(self) -> list[PurchaseView]:
        start = (min(self.page, self.page_count) - 1) * PAGE_SIZE
        return self.purchases[start : start + PAGE_SIZE]

    @rx.var(cache=True)
    def can_order(self) -> list[ProductView]:
        return [p for p in self._products if p.id not in self.open_products]

    @rx.var(cache=True)
    def blocked_names(self) -> list[str]:
        return [p.name for p in self._products if p.id in self.open_products]

    @rx.var(cache=True)
    def supplier_names(self) -> list[str]:
        return [s.name for s in self.suppliers]

    @rx.var(cache=True)
    def suggestions(self) -> list[ProductView]:
        return [
            p
            for p in self._products
            if p.status in ("low", "out") and p.id not in self.open_products
        ]

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        self.purchases, self.suppliers, self._products, open_ids = (
            services.common.parallel(
                services.list_purchases,
                services.list_suppliers,
                services.list_products,
                lambda: list(services.open_product_ids()),
            )
        )
        self.open_products = open_ids

    @rx.event
    @offload
    def settle(self, purchase_id: int, status: str):
        if not self.is_admin:
            return
        done = services.settle_purchase(purchase_id, status, self.username)
        self._refresh()
        if not done:
            return rx.toast.warning(say(self, "That purchase order is already closed."))
        message = (
            "Stock received into inventory."
            if status == "received"
            else "Purchase order cancelled."
        )
        return rx.toast.success(message)
