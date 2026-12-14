import reflex as rx

from .. import product_names, services
from ..i18n import say
from ..schemas import MovementView, ProductView
from .auth import AuthState
from .base import LiveMixin, offload

BLANK_DRAFT = {
    "sku": "",
    "name": "",
    "brand": "",
    "category": "General",
    "description": "",
    "compare_at": "0",
    "image_url": "",
    "gallery": "",
    "price": "0",
    "stock": "0",
    "min_stock": "10",
    "max_stock": "100",
}


class InventoryState(LiveMixin, AuthState):
    _products: list[ProductView] = []
    query: str = ""
    status_filter: str = "all"
    dialog_open: bool = False
    editing_id: int = 0
    draft: dict[str, str] = BLANK_DRAFT
    form_error: str = ""
    view: str = "products"
    moves: list[MovementView] = []

    @rx.var(cache=True)
    def visible(self) -> list[ProductView]:
        needle = self.query.lower()
        return [
            p
            for p in self._products
            if self.status_filter in ("all", p.status)
            and (needle in product_names.haystack(p.name) or needle in p.sku.lower())
        ]

    @rx.var(cache=True)
    def product_count(self) -> int:
        return len([p for p in self._products if not p.archived])

    @rx.var(cache=True)
    def low_count(self) -> int:
        return len([p for p in self._products if p.status == "low" and not p.archived])

    @rx.var(cache=True)
    def out_count(self) -> int:
        return len([p for p in self._products if p.status == "out" and not p.archived])

    @rx.var(cache=True)
    def unit_count(self) -> int:
        return sum(p.stock for p in self._products if not p.archived)

    def _refresh(self) -> None:
        if self.is_admin:
            if self.view == "history":
                self._products, self.moves = services.common.parallel(
                    services.list_products, lambda: services.list_movements(self.query)
                )
            else:
                self._products = services.list_products()

    @rx.event
    @offload
    def set_view(self, value: str | list[str]):
        self.view = value if isinstance(value, str) else value[0]
        self._refresh()

    @rx.event
    @offload
    def export_stock(self):
        if self.is_admin:
            return rx.download(
                data=services.inventory_csv(), filename="quantix-inventory.csv"
            )

    @rx.event
    @offload
    def export_history(self):
        if self.is_admin:
            return rx.download(
                data=services.history_csv(), filename="quantix-stock-history.csv"
            )

    @rx.event
    @offload
    def set_query(self, value: str):
        self.query = value
        if self.view == "history":
            self._refresh()

    @rx.event
    def set_status_filter(self, value: str | list[str]):
        self.status_filter = value if isinstance(value, str) else value[0]

    @rx.event
    def set_dialog_open(self, value: bool):
        self.dialog_open = value

    @rx.event
    def open_new(self):
        self.editing_id, self.draft, self.form_error = 0, dict(BLANK_DRAFT), ""
        self.dialog_open = True

    @rx.event
    def open_edit(self, product_id: int):
        product = next(p for p in self._products if p.id == product_id)
        self.editing_id, self.form_error = product_id, ""
        self.draft = {
            "sku": product.sku,
            "name": product.name,
            "brand": product.brand,
            "category": product.category,
            "description": product.description,
            "compare_at": str(product.compare_value),
            "image_url": product.image_url,
            "gallery": product.gallery_text,
            "price": str(product.price),
            "stock": str(product.stock),
            "min_stock": str(product.min_stock),
            "max_stock": str(product.max_stock),
        }
        self.dialog_open = True

    @rx.event
    @offload
    def save(self, form: dict[str, str]):
        if not self.is_admin:
            return
        if error := services.save_product(self.editing_id, form, self.username):
            self.form_error = error
            return
        verb = "updated" if self.editing_id else "added"
        self.dialog_open = False
        self._refresh()
        return rx.toast.success(f"Product {verb}.")

    @rx.event
    @offload
    def adjust(self, product_id: int, delta: int):
        if self.is_admin:
            services.adjust_stock(product_id, delta, self.username)
            self._refresh()

    @rx.event
    @offload
    def set_stock(self, product_id: int, value: str):
        if not self.is_admin:
            return
        if not services.set_stock(product_id, value, self.username):
            self._refresh()
            return rx.toast.warning(
                say(self, "Enter a whole number from 0 to 100,000.")
            )
        self._refresh()

    @rx.event
    @offload
    def archive(self, product_id: int, archived: bool):
        if self.is_admin:
            services.set_archived(product_id, archived)
            self._refresh()
            return rx.toast.info(
                say(self, "Archived. Hidden from the storefront.")
                if archived
                else "Restored to the storefront."
            )

    @rx.event
    @offload
    def remove(self, product_id: int):
        if self.is_admin:
            services.delete_product(product_id)
            self._refresh()
            return rx.toast.info(say(self, "Product deleted."))
