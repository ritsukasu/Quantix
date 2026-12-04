import reflex as rx

from ..i18n import say

from .. import services
from ..schemas import ProductView, PurchaseView, SupplierView
from .auth import AuthState
from .base import offload
from .base import LiveMixin

PAGE_SIZE = 5


class PurchasingState(LiveMixin, AuthState):
    purchases: list[PurchaseView] = []
    suppliers: list[SupplierView] = []
    products: list[ProductView] = []
    dialog_open: bool = False
    po_supplier: str = ""
    po_product: str = ""
    po_qty: str = "10"
    form_error: str = ""
    page: int = 1
    open_products: list[int] = []

    @rx.var
    def page_count(self) -> int:
        return max(1, -(-len(self.purchases) // PAGE_SIZE))

    @rx.var
    def page_items(self) -> list[PurchaseView]:
        start = (min(self.page, self.page_count) - 1) * PAGE_SIZE
        return self.purchases[start : start + PAGE_SIZE]

    @rx.var
    def page_numbers(self) -> list[int]:
        """Page numbers to show; 0 stands for an ellipsis."""
        total, current = self.page_count, min(self.page, self.page_count)
        if total <= 7:
            return list(range(1, total + 1))
        window = {1, total, *range(max(1, current - 1), min(total, current + 1) + 1)}
        out, previous = [], 0
        for number in sorted(window):
            if number - previous > 1:
                out.append(0)
            out.append(number)
            previous = number
        return out

    @rx.var
    def can_order(self) -> list[ProductView]:
        return [p for p in self.products if p.id not in self.open_products]

    @rx.var
    def blocked_names(self) -> list[str]:
        return [p.name for p in self.products if p.id in self.open_products]

    @rx.var
    def supplier_names(self) -> list[str]:
        return [s.name for s in self.suppliers]

    @rx.var
    def product_names(self) -> list[str]:
        return [p.name for p in self._orderable(self.po_supplier)]

    def _orderable(self, supplier: str) -> list[ProductView]:
        carried = next((s.categories for s in self.suppliers if s.name == supplier), [])
        return [p for p in self.can_order if not carried or p.category in carried]

    @rx.var
    def supplier_note(self) -> str:
        carried = next((s.categories for s in self.suppliers if s.name == self.po_supplier), [])
        return "Supplies " + ", ".join(carried) if carried else ""

    @rx.var
    def po_total(self) -> str:
        product = next((p for p in self.products if p.name == self.po_product), None)
        digits = "".join(c for c in self.po_qty if c.isdigit())
        if product is None or not digits:
            return ""
        return services.money(int(digits) * round(product.price * 0.72, 2))

    @rx.var
    def suggestions(self) -> list[ProductView]:
        return [
            p
            for p in self.products
            if p.status in ("low", "out") and p.id not in self.open_products
        ]

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        self.purchases, self.suppliers, self.products, open_ids = services.common.parallel(
            services.list_purchases,
            services.list_suppliers,
            services.list_products,
            lambda: list(services.open_product_ids()),
        )
        self.open_products = open_ids

    @rx.event
    def set_page(self, value: int):
        self.page = max(1, min(value, self.page_count))

    @rx.event
    def set_dialog_open(self, value: bool):
        self.dialog_open = value

    def _open(self, supplier: str, product: str, qty: int) -> None:
        self.po_supplier, self.po_product, self.po_qty = supplier, product, str(qty)
        self.form_error = ""
        self.dialog_open = True

    def _first_product(self, supplier: str) -> str:
        options = self._orderable(supplier)
        return options[0].name if options else ""

    @rx.event
    def open_new(self):
        for supplier in self.suppliers:
            if product := self._first_product(supplier.name):
                return self._open(supplier.name, product, 10)
        return rx.toast.warning(say(self, "Every product already has an open purchase order."))

    @rx.event
    def open_draft(self, product_id: int):
        if product_id in self.open_products:
            return rx.toast.warning(say(self, "This product already has an open purchase order."))
        product = next(p for p in self.products if p.id == product_id)
        supplier = next(
            (s.name for s in self.suppliers if not s.categories or product.category in s.categories),
            "",
        )
        self._open(supplier, product.name, max(product.reorder_qty, 1))

    @rx.event
    def set_po_product(self, value: str):
        self.po_product = value

    @rx.event
    def pick_supplier(self, value: str):
        self.po_supplier = value
        if self.po_product not in [p.name for p in self._orderable(value)]:
            self.po_product = self._first_product(value)

    @rx.event
    def set_po_qty(self, value: str):
        self.po_qty = "".join(c for c in value if c.isdigit())[:6]

    @rx.event
    @offload
    def save(self):
        if not self.is_admin:
            return
        error = services.create_purchase(self.po_supplier, self.po_product, self.po_qty)
        if error:
            self.form_error = error
            return
        self.dialog_open = False
        self.page = 1
        self._refresh()
        return rx.toast.success(say(self, "Purchase order created."))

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
