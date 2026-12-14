import asyncio
import time

"""A signed-in customer's storefront session: their orders, and the refresh that keeps everything current."""

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import OrderView
from .auth import bg_session
from .base import LiveMixin, offload
from .cart import CartState

ORDER_TABS = {
    "all": None,
    "to_pay": ("to_pay",),
    "pending": ("pending",),
    "shipped": ("shipped", "delivered"),
    "completed": ("completed",),
    "cancelled": ("cancelled",),
}


class ShopState(LiveMixin, CartState):
    """Leaf of CatalogState -> CartState -> ShopState; pages address the storefront through it."""

    my_orders: list[OrderView] = []

    order_tab: str = "all"

    @rx.var(cache=True)
    def visible_orders(self) -> list[OrderView]:
        allowed = ORDER_TABS[self.order_tab] if self.order_tab in ORDER_TABS else ()
        return [o for o in self.my_orders if allowed is None or o.status in allowed]

    @rx.event
    def set_order_tab(self, value: str | list[str]):
        self.order_tab = value if isinstance(value, str) else value[0]

    def _apply(self, products, orders, profile) -> None:
        """Stores fresh data, touching only what changed so unchanged polls send nothing."""
        if self.cart_owner != self.user_id:
            self.cart, self.cart_owner, self.skipped = {}, self.user_id, []
        if products != self._products:
            self._products = products
        if orders != self.my_orders:
            self.my_orders = orders
        if profile != self.profile:
            self.profile = profile
        self._sync_cart()

    @staticmethod
    def _fetch(user_id: int):
        services.list_vouchers(0, 0)
        products, orders, profile = services.common.parallel(
            lambda: services.list_products(active_only=True),
            lambda: services.list_orders(user_id),
            lambda: services.get_profile(user_id),
        )
        return products, orders, profile

    def _refresh(self) -> None:
        if not self.is_customer:
            return
        self._apply(*self._fetch(self.user_id))

    @rx.event(background=True)
    async def watch_orders(self, _timestamp: str):
        """Polls without holding the state lock while the database answers."""
        signed_in, ended = await bg_session(self)
        if ended:
            return ended
        if not signed_in:
            return
        async with self:
            if not self.is_customer:
                return
            user_id = self.user_id
            stamp = (services.data_version(), int(time.time() // 30))
            if stamp == self._polled:
                return
        data = await asyncio.to_thread(self._fetch, user_id)
        async with self:
            if self.user_id == user_id:
                self._apply(*data)
                self._polled = stamp

    @rx.event
    @offload
    def receive(self, order_id: int):
        if services.confirm_received(order_id, self.user_id):
            self._refresh()
            return rx.toast.success(say(self, "Thanks! Order marked as received."))
