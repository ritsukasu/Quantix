import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import SaleView, VoucherAdminView
from .auth import AuthState
from .base import LiveMixin, offload
from .voucher_admin import VoucherAdminMixin


class PromotionsState(VoucherAdminMixin, LiveMixin, AuthState):
    sales: list[SaleView] = []
    vouchers: list[VoucherAdminView] = []
    categories: list[str] = []
    product_names: list[str] = []
    scope: str = "All products"
    category: str = ""
    product: str = ""
    percent: str = "10"
    sale_error: str = ""
    _ids: dict[str, int] = {}

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        products, self.sales, self.vouchers = services.common.parallel(
            lambda: services.list_products(active_only=True),
            services.promotions.list_sales,
            services.promotions.admin_vouchers,
        )
        self.categories = sorted({p.category for p in products})
        self.product_names = [p.name for p in products]
        self._ids = {p.name: p.id for p in products}
        self.category = self.category or (self.categories[0] if self.categories else "")
        self.product = self.product or (
            self.product_names[0] if self.product_names else ""
        )

    @rx.event
    def set_scope(self, value: str):
        self.scope = value

    @rx.event
    def set_category(self, value: str):
        self.category = value

    @rx.event
    def set_product(self, value: str):
        self.product = value

    @rx.event
    def set_percent(self, value: str):
        self.percent = value

    @rx.event
    @offload
    def start_sale(self):
        if not self.is_admin:
            return
        try:
            percent = float(self.percent)
        except ValueError:
            self.sale_error = "Enter the discount as a number, like 15."
            return
        scope = {"All products": "all", "One category": "category"}.get(
            self.scope, "product"
        )
        changed, error = services.promotions.start_sale(
            scope, self.category, self._ids.get(self.product, 0), percent
        )
        self.sale_error = error
        if error:
            return
        self._refresh()
        return rx.toast.success(f"Sale started on {changed} products.")

    @rx.event
    @offload
    def end_sale(self, product_id: int):
        if self.is_admin:
            services.promotions.end_sale(product_id)
            self._refresh()

    @rx.event
    @offload
    def end_all(self):
        if self.is_admin:
            services.promotions.end_sale(None)
            self._refresh()
            return rx.toast.success(
                say(self, "All sales ended. Original prices are back.")
            )
