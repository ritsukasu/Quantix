import reflex as rx

from ..components import MUTED, card, empty_state, segmented, shell, skeleton_list
from reflex.vars.function import FunctionStringVar

from ..i18n import LangState, T
from ..i18n_notices import PATTERNS
from ..react_libs import virtual_list
from ..schemas import NotificationView
from ..states.notifications import NotifyState

ICONS = {
    "order": "receipt",
    "product": "sparkles",
    "discount": "badge-percent",
    "reply": "message-square-text",
    "welcome": "party-popper",
    "promo": "ticket-percent",
    "support": "life-buoy",
    "review": "shield-alert",
    "new_review": "star",
}


_notice = FunctionStringVar.create("window.qxNotice")


def notice(text) -> rx.Var:
    return _notice.call(text, LangState.tr, PATTERNS, LangState.lang)


def _icon(kind) -> rx.Component:
    return rx.match(
        kind,
        *[(k, rx.icon(v, size=18)) for k, v in ICONS.items()],
        rx.icon("bell", size=18),
    )


def item(n: NotificationView) -> rx.Component:
    return rx.hstack(
        rx.box(_icon(n.kind), class_name="kind-icon"),
        rx.vstack(
            rx.text(notice(n.title), size="2", weight=rx.cond(n.is_read, "regular", "bold")),
            rx.cond(
                n.body != "", rx.text(notice(n.body), size="2", color=MUTED), rx.fragment()
            ),
            rx.text(notice(n.when), size="1", color=MUTED),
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
            segmented(
                [(T("All"), "all"), (T("Unread"), "unread")], s.filter, s.set_filter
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
        loaded=s.ready,
        skeleton=skeleton_list(4),
        poll=s.refresh_list,
        admin=None,
    )
