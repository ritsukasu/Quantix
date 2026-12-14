import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import OrderView
from .auth import AuthState
from .base import LiveMixin, offload


class OrdersState(LiveMixin, AuthState):
    orders: list[OrderView] = []
    status_filter: str = "all"
    query: str = ""

    @rx.var(cache=True)
    def visible(self) -> list[OrderView]:
        needle = self.query.lower().strip()
        return [
            o
            for o in self.orders
            if self.status_filter in ("all", o.status)
            and (
                not needle
                or needle in o.code.lower()
                or needle in o.customer.lower()
                or needle in o.phone
            )
        ]

    def _refresh(self) -> None:
        if self.is_admin:
            self.orders = services.list_orders(limit=300)

    @rx.event
    def set_status_filter(self, value: str | list[str]):
        self.status_filter = value if isinstance(value, str) else value[0]

    @rx.event
    def set_query(self, value: str):
        self.query = value

    @rx.event
    @offload
    def ship(self, order_id: int):
        if not self.is_admin:
            return
        done = services.ship_order(order_id)
        self._refresh()
        if not done:
            return rx.toast.warning(say(self, "That order was already processed."))
        return rx.toast.success(
            say(self, "Order shipped out. Courier tracking has started.")
        )
