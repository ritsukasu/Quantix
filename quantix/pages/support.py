import reflex as rx

from ..components import MUTED, card, empty_state, pill, shell, skeleton_list
from ..i18n import T
from ..mascot import qubie_scene
from ..react_libs import motion
from ..schemas import TicketMessage, TicketView
from ..states.support import HelpState

H = HelpState


def status_pill(status) -> rx.Component:
    return rx.match(
        status,
        ("open", pill(T("Waiting for support"), "amber")),
        ("answered", pill(T("Support replied"), "blue")),
        ("archived", pill(T("Archived"), "gray")),
        pill(T("Resolved"), "green"),
    )


def _topic_tile(t) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon(t["icon"], size=18),
            rx.text(t["title"], weight="medium", size="2", class_name="hc-title"),
            align="center",
            spacing="2",
        ),
        rx.text(t["hint"], size="1", color=MUTED, class_name="hc-hint"),
        class_name=rx.cond(H.help_topic == t["key"], "hc-tile on", "hc-tile"),
        on_click=H.pick_topic(t["key"]),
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
            rx.vstack(
                rx.heading(
                    T("Hi, how can we help you?"),
                    size="7",
                    letter_spacing="-0.04em",
                    class_name="hc-h",
                ),
                rx.box(
                    rx.input(
                        rx.input.slot(rx.icon("search", size=16)),
                        placeholder=T("Search for answers"),
                        value=H.help_query,
                        on_change=H.set_help_query,
                        size="3",
                        radius="medium",
                        auto_complete="off",
                        aria_label=T("Search for answers"),
                    ),
                    class_name="hc-search",
                ),
                rx.button(
                    rx.icon("message-circle", size=16),
                    T("Chat with support"),
                    on_click=H.show_contact,
                    size="3",
                    variant="solid",
                    class_name="hc-chat",
                ),
                spacing="4",
                align="start",
                class_name="hc-copy",
            ),
            qubie_scene("qubie-help"),
            class_name="hc-hero",
        ),
        rx.box(rx.foreach(H.topics, _topic_tile), class_name="hc-tiles"),
        card(
            rx.heading(H.help_title, size="4", margin_bottom="0.5rem"),
            rx.cond(
                H.faqs.length() > 0,
                rx.accordion.root(
                    rx.foreach(H.faqs, _faq),
                    type="single",
                    collapsible=True,
                    variant="ghost",
                    width="100%",
                    class_name="hc-faq",
                ),
                empty_state(
                    "search-x",
                    T("No answers found"),
                    T("Try other words, or contact us below."),
                ),
            ),
        ),
        card(
            rx.hstack(
                rx.vstack(
                    rx.heading(T("Still need help?"), size="4"),
                    rx.text(
                        T(
                            "Send us a request. A real person replies here and in your notifications."
                        ),
                        size="2",
                        color=MUTED,
                    ),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("message-circle", size=16),
                    T("Contact support"),
                    on_click=H.show_contact,
                    size="3",
                    class_name="short-btn",
                ),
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
                status_pill(t.status),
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
        on_click=H.pick(t.id),
        role="button",
        tab_index=0,
    )


def _my_requests() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.button(
                rx.icon("arrow-left", size=16),
                T("Back to Help Centre"),
                on_click=H.show_help,
                variant="ghost",
                color_scheme="gray",
            ),
            rx.spacer(),
            rx.button(
                rx.icon("plus", size=16),
                T("New request"),
                on_click=H.start_new,
                size="3",
                class_name="short-btn",
            ),
            align="center",
            width="100%",
            wrap="wrap",
            gap="3",
        ),
        rx.heading(T("My requests"), size="5"),
        rx.cond(
            H.tickets.length() > 0,
            rx.vstack(
                rx.foreach(H.tickets, _ticket_card),
                spacing="2",
                align="stretch",
                width="100%",
            ),
            card(
                empty_state(
                    "life-buoy",
                    T("No requests yet"),
                    T("Anything you send shows up here."),
                ),
            ),
        ),
        spacing="3",
        align="stretch",
        width="100%",
        class_name="tk-wrap",
    )


def _category_tile(item) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon(item["icon"], size=18),
            rx.text(item["name"], size="2", weight="medium"),
            align="center",
            spacing="2",
        ),
        class_name=rx.cond(
            H.category == item["name"], "hc-tile on cat-tile", "hc-tile cat-tile"
        ),
        on_click=H.set_category(item["name"]),
        role="button",
        tab_index=0,
    )


def _quick_chip(text) -> rx.Component:
    return rx.box(
        text,
        class_name="quick-chip",
        on_click=H.use_quick(text),
        role="button",
        tab_index=0,
    )


def _new_request() -> rx.Component:
    return rx.vstack(
        rx.button(
            rx.icon("arrow-left", size=16),
            T("My requests"),
            on_click=H.show_contact,
            variant="ghost",
            color_scheme="gray",
            align_self="flex-start",
        ),
        rx.heading(T("How can we help?"), size="5"),
        rx.text(
            T(
                "Pick a topic, then tell us what happened. A real person replies here and in your notifications."
            ),
            size="2",
            color=MUTED,
        ),
        rx.box(
            rx.foreach(H.category_tiles, _category_tile),
            class_name="hc-tiles cat-tiles",
        ),
        rx.text(T("Common questions"), size="2", weight="medium"),
        rx.box(rx.foreach(H.quick_questions, _quick_chip), class_name="quick-chips"),
        rx.text(T("Related order"), size="2", weight="medium"),
        rx.select(
            H.order_codes,
            value=H.order_code,
            on_change=H.set_order_code,
            width="100%",
            position="popper",
        ),
        rx.text(T("Your message"), size="2", weight="medium"),
        rx.text_area(
            value=H.body,
            on_change=H.set_body,
            placeholder=T(
                "Include anything that helps, like what you expected and what you got."
            ),
            rows="5",
            width="100%",
            max_length=1500,
        ),
        rx.cond(
            H.error != "",
            rx.callout(
                H.error, icon="triangle-alert", color_scheme="red", width="100%"
            ),
        ),
        rx.button(
            rx.icon("send", size=16),
            T("Send request"),
            on_click=H.submit,
            size="3",
            align_self="flex-start",
            class_name="short-btn",
        ),
        spacing="3",
        align="stretch",
        width="100%",
        class_name="tk-wrap",
    )


def _bubble(m: TicketMessage) -> rx.Component:
    return motion(
        rx.box(
            rx.cond(
                m.from_admin,
                rx.box(rx.text("Q", size="1", weight="bold"), class_name="chat-avatar"),
            ),
            rx.box(
                rx.cond(
                    m.from_admin, rx.text(T("Quantix support"), size="1", color=MUTED)
                ),
                rx.box(m.body, class_name="chat-bubble"),
                rx.text(m.when, size="1", color=MUTED, class_name="chat-time"),
                class_name="chat-stack",
            ),
            class_name=rx.cond(m.from_admin, "chat-row them", "chat-row me"),
        ),
        y=10,
        scale=0.97,
    )


def _chat() -> rx.Component:
    c = H.current
    return rx.box(
        rx.hstack(
            rx.icon_button(
                rx.icon("arrow-left", size=18),
                on_click=H.show_contact,
                variant="ghost",
                color_scheme="gray",
                aria_label=T("My requests"),
            ),
            rx.box(rx.text("Q", weight="bold"), class_name="chat-avatar lg"),
            rx.vstack(
                rx.text(c.subject, weight="medium", size="3", class_name="clamp-1"),
                rx.text(
                    c.code
                    + "  ·  "
                    + c.category
                    + rx.cond(c.order_code != "", "  ·  " + c.order_code, ""),
                    size="1",
                    color=MUTED,
                    class_name="clamp-1",
                ),
                spacing="0",
                align="start",
                min_width="0",
            ),
            rx.spacer(),
            status_pill(c.status),
            rx.cond(
                c.status != "resolved",
                rx.button(
                    rx.icon("check", size=14),
                    T("Mark as resolved"),
                    on_click=H.resolve,
                    variant="soft",
                    color_scheme="green",
                    size="1",
                ),
            ),
            class_name="chat-head",
            align="center",
            gap="3",
        ),
        rx.box(
            rx.foreach(H.messages_rev, _bubble),
            rx.box(
                rx.box(rx.text("Q", size="1", weight="bold"), class_name="chat-avatar"),
                rx.box(
                    rx.text(T("Quantix support"), size="1", color=MUTED),
                    rx.box(
                        T(
                            "Hi! Thanks for reaching out. A Quantix teammate will reply here, and you will get a notification."
                        ),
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
                rx.button(
                    T("Reopen"),
                    on_click=H.reopen,
                    variant="soft",
                    color_scheme="gray",
                    size="2",
                ),
                class_name="chat-closed",
                align="center",
            ),
            rx.box(
                rx.cond(
                    H.error != "",
                    rx.text(
                        H.error,
                        size="1",
                        color="var(--red-10)",
                        class_name="chat-error",
                    ),
                ),
                rx.form(
                    rx.hstack(
                        rx.input(
                            name="reply",
                            placeholder=T("Write a reply"),
                            aria_label=T("Write a reply"),
                            auto_complete="off",
                            max_length=1500,
                            size="3",
                            radius="medium",
                            class_name="chat-input",
                        ),
                        rx.button(
                            rx.icon("send", size=18),
                            type="submit",
                            radius="medium",
                            size="3",
                            aria_label=T("Send"),
                        ),
                        align="center",
                        gap="2",
                        width="100%",
                    ),
                    on_submit=H.send_reply_form,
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
            H.help_view,
            ("help", _help_center()),
            ("list", _my_requests()),
            ("new", _new_request()),
            _chat(),
        ),
        title="",
        admin=False,
        loaded=H.loaded,
        skeleton=skeleton_list(3),
        poll=H.tick,
    )
