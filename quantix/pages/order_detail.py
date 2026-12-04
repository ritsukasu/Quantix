import reflex as rx

from ..i18n import T

from ..components import shell, skeleton_list
from ..states.orders import OrderDetailState
from .order_widgets import order_detail_body


def admin_order_page() -> rx.Component:
    s = OrderDetailState
    return shell(
        order_detail_body(admin=True),
        title=T("Order details"),
        subtitle=T("Customer, delivery and shipment information."),
        admin=True,
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.tick,
    )


def customer_order_page() -> rx.Component:
    s = OrderDetailState
    return shell(
        order_detail_body(admin=False),
        title=T("Order details"),
        subtitle=T("Track your parcel and manage this order."),
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.tick,
    )
