"""The shopping cart: quantities, ticked lines, vouchers and the totals shown at checkout."""

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import CartLine, ProfileView
from .base import offload
from .cart_totals import CartTotalsMixin
from .catalog import CatalogState
from .vouchers import VoucherPickerMixin


class CartState(CartTotalsMixin, VoucherPickerMixin, CatalogState):
    profile: ProfileView = ProfileView()

    cart: dict[str, int] = {}

    cart_owner: int = 0

    skipped: list[str] = []

    ship_province: str = ""

    voucher: str = ""

    @rx.var(cache=True)
    def lines(self) -> list[CartLine]:
        by_id = {p.id: p for p in self._products}
        return [
            CartLine(
                id=p.id,
                name=p.name,
                image_url=p.image_url,
                price_label=p.price_label,
                subtotal_label=services.money(p.price * qty),
                qty=qty,
                selected=pid not in self.skipped,
            )
            for pid, qty in self.cart.items()
            if (p := by_id.get(int(pid)))
        ]

    @rx.var(cache=True)
    def chosen_lines(self) -> list[CartLine]:
        return [line for line in self.lines if line.selected]

    @rx.var(cache=True)
    def cart_count(self) -> int:
        return sum(self._chosen().values())

    @rx.var(cache=True)
    def cart_lines_count(self) -> int:
        return len(self.cart)

    @rx.var(cache=True)
    def chosen_count(self) -> int:
        return len(self._chosen())

    @rx.var(cache=True)
    def all_selected(self) -> bool:
        return len(self.cart) > 0 and not self.skipped

    @rx.var(cache=True)
    def nothing_selected(self) -> bool:
        return len(self._chosen()) == 0

    @rx.event
    @offload
    def add(self, product_id: int):
        if not self._products:
            self._load_products()
        product = next((p for p in self._products if p.id == product_id), None)
        key = str(product_id)
        if product is None or product.stock <= self.cart.get(key, 0):
            return rx.toast.warning(say(self, "No more stock available for this item."))
        self.cart[key] = self.cart.get(key, 0) + 1
        return rx.toast.success(f"Added {product.name} to cart.", duration=1500)

    @rx.event
    def change_qty(self, product_id: int, delta: int):
        key = str(product_id)
        stock = next((p.stock for p in self._products if p.id == product_id), 0)
        qty = self.cart.get(key, 0) + delta
        if qty > stock:
            return rx.toast.warning(f"Only {stock} in stock.")
        if qty <= 0:
            self.cart.pop(key, None)
        else:
            self.cart[key] = qty

    @rx.event
    def pick_voucher(self, code: str):
        """Tap a voucher to use it, tap again to drop it."""
        self.voucher = "" if self.voucher == code else code

    @rx.event
    def toggle_line(self, product_id: int):
        key = str(product_id)
        if key in self.skipped:
            self.skipped = [k for k in self.skipped if k != key]
        else:
            self.skipped = [*self.skipped, key]

    @rx.event
    def toggle_all(self):
        self.skipped = [] if self.skipped else list(self.cart)

    @rx.event
    def remove_unticked(self):
        self.cart = {k: q for k, q in self.cart.items() if k not in self.skipped}
        self.skipped = []

    @rx.event
    def remove(self, product_id: int):
        self.cart.pop(str(product_id), None)
        self.skipped = [k for k in self.skipped if k != str(product_id)]
        return rx.toast.info(say(self, "Item removed."), duration=1500)

    def _sync_cart(self) -> None:
        """Keeps the cart honest after stock changes: drop sold-out lines, cap quantities, drop dead vouchers."""
        stock = {str(p.id): p.stock for p in self._products}
        self.cart = {
            k: min(q, stock[k]) for k, q in self.cart.items() if stock.get(k, 0) > 0
        }
        self.skipped = [k for k in self.skipped if k in self.cart]
        if self.voucher and self._discount() <= 0:
            self.voucher = ""
