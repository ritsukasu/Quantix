import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import ProductView
from .base import offload


class PurchaseFormMixin(rx.State, mixin=True):
    """The new purchase order dialog. The host state supplies suppliers, products and open_products."""

    dialog_open: bool = False
    po_supplier: str = ""
    po_product: str = ""
    po_qty: str = "10"
    form_error: str = ""

    @rx.var(cache=True)
    def product_names(self) -> list[str]:
        return [p.name for p in self._orderable(self.po_supplier)]

    def _orderable(self, supplier: str) -> list[ProductView]:
        carried = next((s.categories for s in self.suppliers if s.name == supplier), [])
        return [p for p in self.can_order if not carried or p.category in carried]

    @rx.var(cache=True)
    def supplier_note(self) -> str:
        carried = next(
            (s.categories for s in self.suppliers if s.name == self.po_supplier), []
        )
        return "Supplies " + ", ".join(carried) if carried else ""

    @rx.var(cache=True)
    def po_total(self) -> str:
        product = next((p for p in self._products if p.name == self.po_product), None)
        digits = "".join(c for c in self.po_qty if c.isdigit())
        if product is None or not digits:
            return ""
        return services.money(int(digits) * round(product.price * 0.72, 2))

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
        return rx.toast.warning(
            say(self, "Every product already has an open purchase order.")
        )

    @rx.event
    def open_draft(self, product_id: int):
        if product_id in self.open_products:
            return rx.toast.warning(
                say(self, "This product already has an open purchase order.")
            )
        product = next(p for p in self._products if p.id == product_id)
        supplier = next(
            (
                s.name
                for s in self.suppliers
                if not s.categories or product.category in s.categories
            ),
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
