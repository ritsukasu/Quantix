import reflex as rx

from ..components import segmented, MUTED, card, empty_state, shell, skeleton_list
from ..i18n import T
from ..schemas import TicketMessage, TicketView
from ..states.auth import AuthState
from ..states.inbox import InboxState
from .support import status_pill

I = InboxState  # noqa: E741


def _ticket_row(t: TicketView) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.text(t.subject, size="2", weight="medium", class_name="clamp-1"),
            rx.spacer(),
            status_pill(t.status),
            align="center",
            width="100%",
        ),
        rx.text(
            rx.cond(
                AuthState.is_admin, t.customer + " about " + t.category, t.category
            ),
            size="1",
            color=MUTED,
        ),
        rx.text(t.preview, size="1", color=MUTED, class_name="clamp-1"),
        class_name=rx.cond(I.selected == t.id, "ticket-row on", "ticket-row"),
        on_click=I.pick(t.id),
        role="button",
        tab_index=0,
    )


def _message(m: TicketMessage) -> rx.Component:
    return rx.box(
        rx.text(m.who, size="1", color=MUTED),
        rx.box(m.body, class_name="bubble"),
        rx.text(m.when, size="1", color=MUTED),
        class_name=rx.cond(m.from_admin, "msg staff", "msg"),
    )


def _thread() -> rx.Component:
    c = I.current
    return rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.heading(c.subject, size="4"),
                rx.text(
                    c.code
                    + "  "
                    + c.category
                    + rx.cond(c.order_code != "", "  " + c.order_code, ""),
                    size="1",
                    color=MUTED,
                ),
                spacing="1",
                align="start",
            ),
            rx.spacer(),
            rx.hstack(
                rx.match(
                    c.status,
                    (
                        "archived",
                        rx.button(
                            rx.icon("inbox", size=15),
                            T("Move to inbox"),
                            variant="soft",
                            color_scheme="gray",
                            size="2",
                            on_click=I.unarchive,
                        ),
                    ),
                    (
                        "resolved",
                        rx.button(
                            T("Reopen"),
                            variant="soft",
                            color_scheme="gray",
                            size="2",
                            on_click=I.reopen,
                        ),
                    ),
                    rx.button(
                        rx.icon("check", size=15),
                        T("Close"),
                        variant="soft",
                        color_scheme="green",
                        size="2",
                        on_click=I.resolve,
                    ),
                ),
                rx.cond(
                    c.status != "archived",
                    rx.button(
                        rx.icon("archive", size=15),
                        T("Archive"),
                        variant="soft",
                        color_scheme="gray",
                        size="2",
                        on_click=I.archive,
                    ),
                ),
                gap="2",
                wrap="wrap",
            ),
            align="start",
            width="100%",
            wrap="wrap",
            gap="3",
        ),
        rx.box(rx.foreach(c.messages, _message), class_name="thread"),
        rx.cond(
            I.error != "",
            rx.callout(
                I.error, icon="triangle-alert", color_scheme="red", width="100%"
            ),
        ),
        rx.hstack(
            rx.text_area(
                value=I.reply,
                on_change=I.set_reply,
                placeholder=T("Write a reply"),
                rows="2",
                width="100%",
                aria_label=T("Write a reply"),
            ),
            rx.button(
                rx.icon("send", size=16), T("Send"), on_click=I.send_reply, size="3"
            ),
            align="end",
            width="100%",
        ),
        spacing="4",
        align="stretch",
        width="100%",
    )


def _list() -> rx.Component:
    return rx.vstack(
        segmented(
            [
                (T("All"), "all"),
                (T("Needs attention"), "open"),
                (T("Archived"), "archived"),
            ],
            I.filter,
            I.set_filter,
        ),
        rx.cond(
            I.visible.length() > 0,
            rx.vstack(
                rx.foreach(I.visible, _ticket_row),
                spacing="2",
                align="stretch",
                width="100%",
            ),
            empty_state(
                "life-buoy",
                T("No requests yet"),
                T("Anything customers send shows up here."),
            ),
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def support_inbox_page() -> rx.Component:
    return shell(
        rx.grid(
            card(_list(), class_name="card support-panel"),
            card(
                rx.cond(
                    I.has_current,
                    _thread(),
                    empty_state(
                        "inbox",
                        T("Pick a request"),
                        T("Choose one on the left to read and reply."),
                    ),
                ),
                class_name="card support-panel",
            ),
            columns=rx.breakpoints(initial="1", lg="1fr 2fr"),
            spacing="4",
            align_items="stretch",
            class_name="support-grid",
        ),
        title=T("Support inbox"),
        subtitle=T("Questions and reports from customers."),
        admin=True,
        loaded=I.loaded,
        skeleton=skeleton_list(3),
        poll=I.tick,
    )
