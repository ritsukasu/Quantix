import reflex as rx

from ..i18n import say

from .. import services
from ..schemas import SaleView, VoucherAdminView
from .auth import AuthState
from .base import offload
from .base import LiveMixin


class PromotionsState(LiveMixin, AuthState):
    sales: list[SaleView] = []
    vouchers: list[VoucherAdminView] = []
    categories: list[str] = []
    product_names: list[str] = []
    scope: str = "All products"
    category: str = ""
    product: str = ""
    percent: str = "10"
    sale_error: str = ""
    v_kind: str = "fixed"
    v_error: str = ""
    v_form_open: bool = False
    limit_id: int = 0
    limit_per: str = "1"
    limit_quota: str = "0"
    limit_error: str = ""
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
        self.product = self.product or (self.product_names[0] if self.product_names else "")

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
    def set_v_kind(self, value: str):
        self.v_kind = value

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
        scope = {"All products": "all", "One category": "category"}.get(self.scope, "product")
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
            return rx.toast.success(say(self, "All sales ended. Original prices are back."))

    @rx.event
    @offload
    def add_voucher(self, form: dict[str, str]):
        if not self.is_admin:
            return
        error = services.promotions.save_voucher(
            form.get("code", ""), form.get("title", ""), self.v_kind, form.get("value", ""),
            form.get("min_spend", ""), form.get("cap", ""), form.get("uses", "1"), form.get("quota", "0"),
        )
        self.v_error = error
        if error:
            return
        self._refresh()
        return rx.toast.success(say(self, "Voucher created. Customers were notified."))

    @rx.event
    def set_limit_per(self, value: str):
        self.limit_per = value

    @rx.event
    def set_limit_quota(self, value: str):
        self.limit_quota = value

    @rx.event
    def open_limits(self, voucher_id: int):
        row = next((v for v in self.vouchers if v.id == voucher_id), None)
        if row:
            self.limit_id, self.limit_per, self.limit_quota, self.limit_error = (
                row.id, str(row.per_user), str(row.quota), "",
            )

    @rx.event
    def close_limits(self, _open: bool = False):
        self.limit_id = 0

    @rx.event
    @offload
    def save_limits(self, form: dict[str, str]):
        if not self.is_admin or not self.limit_id:
            return
        try:
            per_user, quota = int(form.get("per_user") or 1), int(form.get("quota") or 0)
        except ValueError:
            self.limit_error = "Use whole numbers."
            return
        self.limit_error = services.vouchers.set_limits(self.limit_id, per_user, quota)
        if self.limit_error:
            return
        self.limit_id = 0
        self._refresh()
        return rx.toast.success(say(self, "Voucher limits saved."))

    @rx.event
    @offload
    def grant_uses(self, form: dict[str, str]):
        if not self.is_admin or not self.limit_id:
            return
        try:
            extra = int(form.get("extra") or 0)
        except ValueError:
            self.limit_error = "Use a whole number."
            return
        self.limit_error = services.vouchers.grant_uses(self.limit_id, form.get("username", ""), extra)
        if self.limit_error:
            return
        return rx.toast.success(say(self, "Extra uses saved for that customer."))

    @rx.event
    def toggle_v_form(self):
        self.v_form_open = not self.v_form_open

    @rx.event
    @offload
    def toggle_voucher(self, voucher_id: int):
        if self.is_admin:
            services.promotions.toggle_voucher(voucher_id)
            self._refresh()

    @rx.event
    @offload
    def delete_voucher(self, voucher_id: int):
        if self.is_admin:
            services.promotions.delete_voucher(voucher_id)
            self._refresh()
