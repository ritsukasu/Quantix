import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import OrderView
from .auth import AuthState
from .base import LiveMixin, offload
from .sync import push_to_admins

CUSTOMER_REASONS = [
    "Changed my mind",
    "Ordered by mistake",
    "Found a better price",
    "Need to change delivery details",
    "Delivery time is too long",
]
ADMIN_REASONS = [
    "Item unavailable",
    "Unable to deliver to this address",
    "Customer requested cancellation",
    "Suspected fraudulent order",
]


class OrderDetailState(LiveMixin, AuthState):
    order: OrderView = OrderView()
    found: bool = True
    cancel_open: bool = False
    cancel_reason: str = CUSTOMER_REASONS[0]
    pay_open: bool = False

    @rx.var(cache=True)
    def reasons(self) -> list[str]:
        return ADMIN_REASONS if self.is_admin else CUSTOMER_REASONS

    def _order_id(self) -> int:
        raw = str(self.router.page.params.get("order_id", ""))
        return int(raw) if raw.isdigit() else 0

    def _scope(self) -> str:
        return str(self._order_id())

    def _refresh(self) -> None:
        if not self.is_authenticated:
            return
        owner = None if self.is_admin else self.user_id
        order = services.get_order(self._order_id(), owner)
        self.found = order is not None
        if order:
            self.order = order

    @rx.event
    def set_cancel_open(self, value: bool):
        self.cancel_open = value
        self.cancel_reason = self.reasons[0]

    @rx.event
    def set_cancel_reason(self, value: str):
        self.cancel_reason = value

    @rx.event
    def set_pay_open(self, value: bool):
        self.pay_open = value

    @rx.event
    @offload
    def pay(self):
        done = self.is_customer and services.pay_order(self.order.id, self.user_id)
        self.pay_open = False
        self._refresh()
        if not done:
            return rx.toast.warning(say(self, "This order can no longer be paid."))
        return rx.toast.success(say(self, "Payment received. Your order is confirmed."))

    @rx.event
    @offload
    def confirm_cancel(self):
        owner = None if self.is_admin else self.user_id
        done = services.cancel_order(self.order.id, self.cancel_reason, owner)
        self.cancel_open = False
        self._refresh()
        push_to_admins()
        if not done:
            return rx.toast.warning(say(self, "This order can no longer be cancelled."))
        return rx.toast.success(
            say(self, "Order cancelled. Items were returned to stock.")
        )

    @rx.event
    @offload
    def ship(self):
        if not self.is_admin:
            return
        done = services.ship_order(self.order.id)
        self._refresh()
        if not done:
            return rx.toast.warning(say(self, "That order was already processed."))
        return rx.toast.success(
            say(self, "Order shipped out. Courier tracking has started.")
        )

    @rx.event
    @offload
    def receive(self):
        if self.is_customer and services.confirm_received(self.order.id, self.user_id):
            self._refresh()
            push_to_admins()
            return rx.toast.success(say(self, "Thanks! Order marked as received."))
        self._refresh()

    @rx.event
    @offload
    def rate(self, stars: int):
        if self.is_customer and services.rate_order(self.order.id, self.user_id, stars):
            self._refresh()
            return rx.toast.success(say(self, "Thanks for rating your order!"))
