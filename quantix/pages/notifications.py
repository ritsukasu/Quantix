import reflex as rx

from ..i18n import T

from ..components import MUTED, card, empty_state, shell, skeleton_list
from ..react_libs import virtual_list
from ..schemas import NotificationView
from ..states.shop import ShopState
from ..states.notifications import NotifyState

ICONS = {
    "order": "receipt",
    "product": "sparkles",
    "discount": "badge-percent",
    "reply": "message-square-text",
    "welcome": "party-popper",
    "promo": "ticket-percent",
    "support": "life-buoy",
}


def _icon(kind) -> rx.Component:
    return rx.match(
        kind,
        *[(k, rx.icon(v, size=18)) for k, v in ICONS.items()],
        rx.icon("bell", size=18),
    )


def item(n: NotificationView) -> rx.Component:
    return rx.hstack(
        rx.box(_icon(n.kind), class_name="stat-icon"),
        rx.vstack(
            rx.text(n.title, size="2", weight=rx.cond(n.is_read, "regular", "bold")),
            rx.cond(n.body != "", rx.text(n.body, size="2", color=MUTED), rx.fragment()),
            rx.text(n.when, size="1", color=MUTED),
            spacing="1",
            align="start",
            flex="1",
            min_width="0",
        ),
        rx.cond(n.is_read, rx.fragment(), rx.box(class_name="unread-dot")),
        align="start",
        spacing="3",
        width="100%",
        class_name=rx.cond(n.is_read, "notif", "notif unread"),
        on_click=NotifyState.open_item(n.id, n.link),
        role="link",
        tab_index=0,
    )


def notifications_page() -> rx.Component:
    s = NotifyState
    return shell(
        rx.flex(
            rx.segmented_control.root(
                rx.segmented_control.item(T("All"), value="all"),
                rx.segmented_control.item(T("Unread"), value="unread"),
                value=s.filter,
                on_change=s.set_filter,
            ),
            rx.spacer(),
            rx.button(
                rx.icon("check-check", size=16),
                T("Mark all as read"),
                variant="soft",
                color_scheme="gray",
                disabled=s.unread == 0,
                on_click=s.mark_all,
            ),
            align="center",
            wrap="wrap",
            gap="4",
            margin_bottom="1.25rem",
        ),
        rx.cond(
            s.visible.length() > 0,
            virtual_list(rx.foreach(s.visible, item), row_gap=12),
            card(
                empty_state(
                    "bell-off",
                    T("You're all caught up"),
                    T("Order updates, new products and deals show up here."),
                )
            ),
        ),
        title=T("Notifications"),
        subtitle=T("Order updates, new products and discounts."),
        loaded=s.ready,
        skeleton=skeleton_list(4),
        poll=s.refresh_list,
        admin=None,
    )
