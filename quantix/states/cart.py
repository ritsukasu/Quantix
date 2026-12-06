"""The shopping cart: quantities, ticked lines, vouchers and the totals shown at checkout."""

import reflex as rx

from .. import services
from ..health import DatabaseBusy
from ..i18n import say
from ..schemas import CartLine, ProfileView, VoucherView
from .catalog import CatalogState
from .base import offload


class CartState(CatalogState):
    profile: ProfileView = ProfileView()

    cart: dict[str, int] = {}

    cart_owner: int = 0

    skipped: list[str] = []

    ship_province: str = ""

    voucher: str = ""

    voucher_open: bool = False

    voucher_draft: str = ""

    voucher_code: str = ""

    voucher_error: str = ""

    voucher_panel: bool = False

    @rx.var
    def lines(self) -> list[CartLine]:
        by_id = {p.id: p for p in self.products}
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

    def _chosen(self) -> dict[str, int]:
        """The cart lines that are ticked, the only ones that get bought."""
        return {k: q for k, q in self.cart.items() if k not in self.skipped}

    @rx.var
    def chosen_lines(self) -> list[CartLine]:
        return [line for line in self.lines if line.selected]

    @rx.var
    def cart_count(self) -> int:
        return sum(self._chosen().values())

    @rx.var
    def cart_lines_count(self) -> int:
        return len(self.cart)

    @rx.var
    def chosen_count(self) -> int:
        return len(self._chosen())

    @rx.var
    def all_selected(self) -> bool:
        return len(self.cart) > 0 and not self.skipped

    @rx.var
    def nothing_selected(self) -> bool:
        return len(self._chosen()) == 0

    def _subtotal(self) -> float:
        by_id = {p.id: p for p in self.products}
        return sum(
            by_id[int(k)].price * q for k, q in self._chosen().items() if int(k) in by_id
        )

    @rx.var
    def cart_subtotal(self) -> str:
        return services.money(self._subtotal())

    def _fee(self) -> float:
        province = self.ship_province or self.profile.province
        return services.common.shipping_fee(self._subtotal(), province)

    def _discount(self) -> float:
        try:
            return services.discount_for(self.voucher, self._subtotal(), self._fee(), self.user_id)
        except ValueError:
            return 0.0

    @rx.var
    def vouchers(self) -> list[VoucherView]:
        try:
            return services.list_vouchers(self._subtotal(), self._fee(), self.user_id)
        except DatabaseBusy:
            return []

    @rx.var
    def has_voucher(self) -> bool:
        return self._discount() > 0

    @rx.var
    def cart_discount(self) -> str:
        return "-" + services.money(self._discount())

    @rx.var
    def cart_shipping(self) -> str:
        return services.money(self._fee())

    @rx.var
    def cart_total(self) -> str:
        return services.money(self._subtotal() + self._fee() - self._discount())

    @rx.var
    def cart_eta(self) -> str:
        days = services.common.delivery_days(self.ship_province or self.profile.province)
        return f"{days} day" if days == 1 else f"{days} days"

    @rx.event
    @offload
    def add(self, product_id: int):
        if not self.products:
            self._load_products()
        product = next((p for p in self.products if p.id == product_id), None)
        key = str(product_id)
        if product is None or product.stock <= self.cart.get(key, 0):
            return rx.toast.warning(say(self, "No more stock available for this item."))
        self.cart[key] = self.cart.get(key, 0) + 1
        return rx.toast.success(f"Added {product.name} to cart.", duration=1500)

    @rx.event
    def change_qty(self, product_id: int, delta: int):
        key = str(product_id)
        stock = next((p.stock for p in self.products if p.id == product_id), 0)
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
    def open_vouchers(self):
        self.voucher_draft = self.voucher if self.has_voucher else ""
        self.voucher_code, self.voucher_error = "", ""
        self.voucher_open = True

    @rx.event
    def set_voucher_code(self, value: str):
        self.voucher_code = value

    @rx.event
    def set_voucher_open(self, value: bool):
        self.voucher_open = value

    @rx.event
    def draft_voucher(self, code: str):
        self.voucher_draft = "" if self.voucher_draft == code else code
        self.voucher_error = ""

    @rx.event
    def apply_voucher_code(self):
        """Type a code like on Shopee: it must be an active voucher this cart qualifies for."""
        code = self.voucher_code.strip().upper()
        if not code:
            return
        match = next((v for v in self.vouchers if v.code.upper() == code), None)
        if match is None:
            self.voucher_error = say(self, "That voucher code does not exist.")
        elif not match.eligible:
            self.voucher_error = say(self, match.reason)
        else:
            self.voucher_draft, self.voucher_code, self.voucher_error = match.code, "", ""

    @rx.event
    def confirm_vouchers(self):
        self.voucher = self.voucher_draft
        self.voucher_open = False

    @rx.event
    def toggle_voucher_panel(self):
        self.voucher_panel = not self.voucher_panel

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
        stock = {str(p.id): p.stock for p in self.products}
        self.cart = {k: min(q, stock[k]) for k, q in self.cart.items() if stock.get(k, 0) > 0}
        self.skipped = [k for k in self.skipped if k in self.cart]
        if self.voucher and self._discount() <= 0:
            self.voucher = ""
