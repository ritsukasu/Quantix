import reflex as rx

from ..i18n import T

from ..components import MUTED, card, empty_state, pill, shell, skeleton_list
from ..react_libs import motion
from ..schemas import TicketMessage, TicketView
from ..states.auth import AuthState
from ..states.support import SupportState

S = SupportState


def _status(status) -> rx.Component:
    return rx.match(
        status,
        ("open", pill(T("Waiting for support"), "amber")),
        ("answered", pill(T("Support replied"), "blue")),
        ("archived", pill(T("Archived"), "gray")),
        pill(T("Resolved"), "green"),
    )


def _ticket_row(t: TicketView) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.text(t.subject, size="2", weight="medium", class_name="clamp-1"),
            rx.spacer(),
            _status(t.status),
            align="center",
            width="100%",
        ),
        rx.text(
            rx.cond(AuthState.is_admin, t.customer + " about " + t.category, t.category),
            size="1",
            color=MUTED,
        ),
        rx.text(t.preview, size="1", color=MUTED, class_name="clamp-1"),
        class_name=rx.cond(S.selected == t.id, "ticket-row on", "ticket-row"),
        on_click=S.pick(t.id),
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
    c = S.current
    return rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.heading(c.subject, size="4"),
                rx.text(
                    c.code + "  " + c.category + rx.cond(c.order_code != "", "  " + c.order_code, ""),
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
                    ("archived", rx.button(rx.icon("inbox", size=15), T("Move to inbox"), variant="soft", color_scheme="gray", size="2", on_click=S.unarchive)),
                    ("resolved", rx.button(T("Reopen"), variant="soft", color_scheme="gray", size="2", on_click=S.reopen)),
                    rx.button(rx.icon("check", size=15), T("Close"), variant="soft", color_scheme="green", size="2", on_click=S.resolve),
                ),
                rx.cond(
                    c.status != "archived",
                    rx.button(rx.icon("archive", size=15), T("Archive"), variant="soft", color_scheme="gray", size="2", on_click=S.archive),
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
            S.error != "",
            rx.callout(S.error, icon="triangle-alert", color_scheme="red", width="100%"),
        ),
        rx.hstack(
            rx.text_area(
                value=S.reply,
                on_change=S.set_reply,
                placeholder=T("Write a reply"),
                rows="2",
                width="100%",
                aria_label=T("Write a reply"),
            ),
            rx.button(rx.icon("send", size=16), T("Send"), on_click=S.send_reply, size="3"),
            align="end",
            width="100%",
        ),
        spacing="4",
        align="stretch",
        width="100%",
    )


def _new_form() -> rx.Component:
    return rx.vstack(
        rx.heading(T("How can we help?"), size="4"),
        rx.text(
            T("Tell us what happened. A real person from the Quantix team replies here and in your notifications."),
            size="2",
            color=MUTED,
        ),
        rx.text(T("What is it about?"), size="2", weight="medium"),
        rx.select(S.categories, value=S.category, on_change=S.set_category, width="100%", position="popper"),
        rx.text(T("Related order"), size="2", weight="medium"),
        rx.select(S.order_codes, value=S.order_code, on_change=S.set_order_code, width="100%", position="popper"),
        rx.text(T("Title"), size="2", weight="medium"),
        rx.input(
            value=S.subject,
            on_change=S.set_subject,
            placeholder=T("For example: my parcel has not arrived"),
            width="100%",
        ),
        rx.text(T("Details"), size="2", weight="medium"),
        rx.text_area(
            value=S.body,
            on_change=S.set_body,
            placeholder=T("Include anything that helps, like what you expected and what you got."),
            rows="5",
            width="100%",
        ),
        rx.cond(
            S.error != "",
            rx.callout(S.error, icon="triangle-alert", color_scheme="red", width="100%"),
        ),
        rx.button(rx.icon("send", size=16), T("Send request"), on_click=S.submit, size="3", align_self="flex-start", class_name="short-btn"),
        spacing="2",
        align="stretch",
        width="100%",
    )


def _list(admin: bool) -> rx.Component:
    return rx.vstack(
        rx.cond(
            admin,
            rx.fragment(),
            rx.button(
                rx.icon("plus", size=16), T("New request"), on_click=S.start_new, size="3", width="100%"
            ),
        ),
        rx.cond(
            AuthState.is_admin,
            rx.segmented_control.root(
                rx.segmented_control.item(T("All"), value="all"),
                rx.segmented_control.item(T("Needs attention"), value="open"),
                rx.segmented_control.item(T("Archived"), value="archived"),
                value=S.filter,
                on_change=S.set_filter,
                width="100%",
            ),
            rx.segmented_control.root(
                rx.segmented_control.item(T("All"), value="all"),
                rx.segmented_control.item(T("Needs attention"), value="open"),
                value=S.filter,
                on_change=S.set_filter,
                width="100%",
            ),
        ),
        rx.cond(
            S.visible.length() > 0,
            rx.vstack(rx.foreach(S.visible, _ticket_row), spacing="2", align="stretch", width="100%"),
            empty_state("life-buoy", T("No requests yet"), T("Anything you send shows up here.")),
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def _support_grid(admin: bool) -> rx.Component:
    right = (
        rx.cond(S.has_current, _thread(), empty_state("inbox", T("Pick a request"), T("Choose one on the left to read and reply.")))
        if admin
        else rx.cond(S.has_current, _thread(), _new_form())
    )
    return rx.grid(
        card(_list(admin), class_name="card support-panel"),
        card(right, class_name="card support-panel"),
        columns=rx.breakpoints(initial="1", lg="1fr 2fr"),
        spacing="4",
        align_items="stretch",
        class_name="support-grid",
    )


def support_page(admin: bool) -> rx.Component:
    return shell(
        _support_grid(admin),
        title=T("Support inbox") if admin else T("Help and support"),
        subtitle=(
            T("Questions and reports from customers.")
            if admin
            else T("Report a problem or ask us anything. We answer here.")
        ),
        admin=admin,
        loaded=S.loaded,
        skeleton=skeleton_list(3),
        poll=S.tick,
    )


def _topic_tile(t) -> rx.Component:
    return rx.box(
        rx.hstack(rx.icon(t["icon"], size=18), rx.text(t["title"], weight="medium", size="2", class_name="hc-title"), align="center", spacing="2"),
        rx.text(t["hint"], size="1", color=MUTED, class_name="hc-hint"),
        class_name=rx.cond(S.help_topic == t["key"], "hc-tile on", "hc-tile"),
        on_click=S.pick_topic(t["key"]),
        role="button",
    )


def _faq(item) -> rx.Component:
    return rx.accordion.item(
        header=rx.text(item["q"], weight="medium", size="3"),
        content=rx.text(item["a"], size="2", color=MUTED, line_height="1.7"),
        value=item["q"],
    )


def _help_center() -> rx.Component:
    return rx.vstack(
        rx.box(
            rx.heading(T("Hi, how can we help you?"), size="7", letter_spacing="-0.04em", class_name="hc-h"),
            rx.box(
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder=T("Search for answers"),
                    value=S.help_query,
                    on_change=S.set_help_query,
                    size="3",
                    radius="full",
                    auto_complete="off",
                    aria_label=T("Search for answers"),
                ),
                class_name="hc-search",
            ),
            rx.button(rx.icon("message-circle", size=16), T("Chat with support"), on_click=S.show_contact, size="3", variant="solid", class_name="hc-chat"),
            class_name="hc-hero",
        ),
        rx.box(rx.foreach(S.topics, _topic_tile), class_name="hc-tiles"),
        card(
            rx.heading(S.help_title, size="4", margin_bottom="0.5rem"),
            rx.cond(
                S.faqs.length() > 0,
                rx.accordion.root(
                    rx.foreach(S.faqs, _faq),
                    type="single",
                    collapsible=True,
                    variant="ghost",
                    width="100%",
                    class_name="hc-faq",
                ),
                empty_state("search-x", T("No answers found"), T("Try other words, or contact us below.")),
            ),
        ),
        card(
            rx.hstack(
                rx.vstack(
                    rx.heading(T("Still need help?"), size="4"),
                    rx.text(T("Send us a request. A real person replies here and in your notifications."), size="2", color=MUTED),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.button(rx.icon("message-circle", size=16), T("Contact support"), on_click=S.show_contact, size="3", class_name="short-btn"),
                align="center",
                wrap="wrap",
                gap="3",
                width="100%",
            ),
        ),
        spacing="4",
        align="stretch",
        width="100%",
    )


CATEGORY_ICONS = {
    "Order issue": "package",
    "Payment or refund": "wallet",
    "Delivery problem": "truck",
    "Product question": "shopping-bag",
    "Report a review or user": "flag",
    "Other": "message-circle",
}


def _ticket_card(t: TicketView) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(t.subject, size="2", weight="medium", class_name="clamp-1"),
                rx.spacer(),
                _status(t.status),
                align="center",
                width="100%",
                gap="2",
            ),
            rx.text(
                t.category + rx.cond(t.order_code != "", "  ·  " + t.order_code, ""),
                size="1",
                color=MUTED,
            ),
            rx.hstack(
                rx.text(t.preview, size="1", color=MUTED, class_name="clamp-1"),
                rx.spacer(),
                rx.text(t.updated, size="1", color=MUTED, class_name="nowrap"),
                width="100%",
                gap="3",
            ),
            spacing="1",
            align="stretch",
            width="100%",
            min_width="0",
        ),
        class_name="tk-card",
        on_click=S.pick(t.id),
        role="button",
        tab_index=0,
    )


def _my_requests() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.button(
                rx.icon("arrow-left", size=16), T("Back to Help Centre"), on_click=S.show_help, variant="ghost", color_scheme="gray"
            ),
            rx.spacer(),
            rx.button(rx.icon("plus", size=16), T("New request"), on_click=S.start_new, size="3", class_name="short-btn"),
            align="center",
            width="100%",
            wrap="wrap",
            gap="3",
        ),
        rx.heading(T("My requests"), size="5"),
        rx.cond(
            S.tickets.length() > 0,
            rx.vstack(rx.foreach(S.tickets, _ticket_card), spacing="2", align="stretch", width="100%"),
            card(
                empty_state("life-buoy", T("No requests yet"), T("Anything you send shows up here.")),
            ),
        ),
        spacing="3",
        align="stretch",
        width="100%",
        class_name="tk-wrap",
    )


def _category_tile(item) -> rx.Component:
    return rx.box(
        rx.hstack(rx.icon(item["icon"], size=18), rx.text(item["name"], size="2", weight="medium"), align="center", spacing="2"),
        class_name=rx.cond(S.category == item["name"], "hc-tile on cat-tile", "hc-tile cat-tile"),
        on_click=S.set_category(item["name"]),
        role="button",
        tab_index=0,
    )


def _quick_chip(text) -> rx.Component:
    return rx.box(
        text,
        class_name="quick-chip",
        on_click=S.use_quick(text),
        role="button",
        tab_index=0,
    )


def _new_request() -> rx.Component:
    return rx.vstack(
        rx.button(
            rx.icon("arrow-left", size=16), T("My requests"), on_click=S.show_contact, variant="ghost", color_scheme="gray", align_self="flex-start"
        ),
        rx.heading(T("How can we help?"), size="5"),
        rx.text(T("Pick a topic, then tell us what happened. A real person replies here and in your notifications."), size="2", color=MUTED),
        rx.box(rx.foreach(S.category_tiles, _category_tile), class_name="hc-tiles cat-tiles"),
        rx.text(T("Common questions"), size="2", weight="medium"),
        rx.box(rx.foreach(S.quick_questions, _quick_chip), class_name="quick-chips"),
        rx.text(T("Related order"), size="2", weight="medium"),
        rx.select(S.order_codes, value=S.order_code, on_change=S.set_order_code, width="100%", position="popper"),
        rx.text(T("Your message"), size="2", weight="medium"),
        rx.text_area(
            value=S.body,
            on_change=S.set_body,
            placeholder=T("Include anything that helps, like what you expected and what you got."),
            rows="5",
            width="100%",
            max_length=1500,
        ),
        rx.cond(S.error != "", rx.callout(S.error, icon="triangle-alert", color_scheme="red", width="100%")),
        rx.button(rx.icon("send", size=16), T("Send request"), on_click=S.submit, size="3", align_self="flex-start", class_name="short-btn"),
        spacing="3",
        align="stretch",
        width="100%",
        class_name="tk-wrap",
    )


def _bubble(m: TicketMessage) -> rx.Component:
    return motion(rx.box(
        rx.cond(m.from_admin, rx.box(rx.text("Q", size="1", weight="bold"), class_name="chat-avatar")),
        rx.box(
            rx.cond(m.from_admin, rx.text(T("Quantix support"), size="1", color=MUTED)),
            rx.box(m.body, class_name="chat-bubble"),
            rx.text(m.when, size="1", color=MUTED, class_name="chat-time"),
            class_name="chat-stack",
        ),
        class_name=rx.cond(m.from_admin, "chat-row them", "chat-row me"),
    ), y=10, scale=0.97)


def _chat() -> rx.Component:
    c = S.current
    return rx.box(
        rx.hstack(
            rx.icon_button(rx.icon("arrow-left", size=18), on_click=S.show_contact, variant="ghost", color_scheme="gray", aria_label=T("My requests")),
            rx.box(rx.text("Q", weight="bold"), class_name="chat-avatar lg"),
            rx.vstack(
                rx.text(c.subject, weight="medium", size="3", class_name="clamp-1"),
                rx.text(c.code + "  ·  " + c.category + rx.cond(c.order_code != "", "  ·  " + c.order_code, ""), size="1", color=MUTED, class_name="clamp-1"),
                spacing="0",
                align="start",
                min_width="0",
            ),
            rx.spacer(),
            _status(c.status),
            rx.cond(
                c.status != "resolved",
                rx.button(rx.icon("check", size=14), T("Mark as resolved"), on_click=S.resolve, variant="soft", color_scheme="green", size="1"),
            ),
            class_name="chat-head",
            align="center",
            gap="3",
        ),
        rx.box(
            rx.foreach(S.messages_rev, _bubble),
            rx.box(
                rx.box(rx.text("Q", size="1", weight="bold"), class_name="chat-avatar"),
                rx.box(
                    rx.text(T("Quantix support"), size="1", color=MUTED),
                    rx.box(
                        T("Hi! Thanks for reaching out. A Quantix teammate will reply here, and you will get a notification."),
                        class_name="chat-bubble",
                    ),
                    class_name="chat-stack",
                ),
                class_name="chat-row them",
            ),
            class_name="chat-body",
        ),
        rx.cond(
            c.status == "resolved",
            rx.hstack(
                rx.icon("circle-check", size=16),
                rx.text(T("This request is resolved."), size="2"),
                rx.spacer(),
                rx.button(T("Reopen"), on_click=S.reopen, variant="soft", color_scheme="gray", size="2"),
                class_name="chat-closed",
                align="center",
            ),
            rx.box(
                rx.cond(S.error != "", rx.text(S.error, size="1", color="var(--red-10)", class_name="chat-error")),
                rx.form(
                    rx.hstack(
                        rx.input(
                            name="reply",
                            placeholder=T("Write a reply"),
                            aria_label=T("Write a reply"),
                            auto_complete="off",
                            max_length=1500,
                            size="3",
                            radius="full",
                            class_name="chat-input",
                        ),
                        rx.button(rx.icon("send", size=18), type="submit", radius="full", size="3", aria_label=T("Send")),
                        align="center",
                        gap="2",
                        width="100%",
                    ),
                    on_submit=S.send_reply_form,
                    reset_on_submit=True,
                    width="100%",
                ),
                class_name="chat-composer",
            ),
        ),
        class_name="chat-shell",
    )


def help_page() -> rx.Component:
    return shell(
        rx.match(
            S.help_view,
            ("help", _help_center()),
            ("list", _my_requests()),
            ("new", _new_request()),
            _chat(),
        ),
        title="",
        admin=False,
        loaded=S.loaded,
        skeleton=skeleton_list(3),
        poll=S.tick,
    )


def support_inbox_page() -> rx.Component:
    return support_page(True)
