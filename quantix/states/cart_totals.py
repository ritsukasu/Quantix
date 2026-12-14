import reflex as rx

from .. import services
from ..health import DatabaseBusy
from ..schemas import VoucherView


class CartTotalsMixin(rx.State, mixin=True):
    """Prices, shipping, voucher discount and the totals shown at checkout. The host state holds the cart itself."""

    def _chosen(self) -> dict[str, int]:
        """The cart lines that are ticked, the only ones that get bought."""
        return {k: q for k, q in self.cart.items() if k not in self.skipped}

    def _subtotal(self) -> float:
        by_id = {p.id: p for p in self._products}
        return sum(
            by_id[int(k)].price * q
            for k, q in self._chosen().items()
            if int(k) in by_id
        )

    @rx.var(cache=True)
    def cart_subtotal(self) -> str:
        return services.money(self._subtotal())

    def _fee(self) -> float:
        province = self.ship_province or self.profile.province
        return services.common.shipping_fee(self._subtotal(), province)

    def _discount(self) -> float:
        try:
            return services.discount_for(
                self.voucher, self._subtotal(), self._fee(), self.user_id
            )
        except ValueError:
            return 0.0

    @rx.var(cache=True)
    def vouchers(self) -> list[VoucherView]:
        try:
            return services.list_vouchers(self._subtotal(), self._fee(), self.user_id)
        except DatabaseBusy:
            return []

    @rx.var(cache=True)
    def has_voucher(self) -> bool:
        return self._discount() > 0

    @rx.var(cache=True)
    def cart_discount(self) -> str:
        return "-" + services.money(self._discount())

    @rx.var(cache=True)
    def cart_shipping(self) -> str:
        return services.money(self._fee())

    @rx.var(cache=True)
    def cart_total(self) -> str:
        return services.money(self._subtotal() + self._fee() - self._discount())

    @rx.var(cache=True)
    def cart_eta(self) -> str:
        days = services.common.delivery_days(
            self.ship_province or self.profile.province
        )
        return f"{days} day" if days == 1 else f"{days} days"
