import os

import reflex as rx

from .theme import INK, WHITE

from .i18n import T, language_picker, language_select
from .schemas import ProductView
from .states.auth import AuthState
from .states.notifications import NotifyState
from .states.shop import ShopState
from .states.support import HelpState
from .states.sync import AdminSync

ADMIN_NAV = (
    ("nav_dashboard", "layout-dashboard", "/dashboard"),
    ("nav_admin_orders", "clipboard-list", "/orders"),
    ("nav_inventory", "package", "/inventory"),
    ("nav_purchasing", "truck", "/purchasing"),
    ("nav_support", "life-buoy", "/support"),
    ("nav_analytics", "chart-line", "/analytics"),
    ("nav_reviews", "message-square-text", "/reviews"),
    ("nav_promotions", "badge-percent", "/promotions"),
    ("nav_users", "users", "/users"),
)
CUSTOMER_NAV = (
    ("nav_shop", "store", "/shop"),
    ("nav_cart", "shopping-cart", "/cart"),
    ("nav_orders", "receipt", "/my-orders"),
    ("nav_help", "life-buoy", "/help"),
    ("nav_profile", "user-round", "/profile"),
)
MUTED = rx.color("gray", 11)
from .db import IS_REMOTE

POLL_MS = int(os.getenv("QUANTIX_POLL_MS", "3000" if IS_REMOTE else "1000"))


def brand(inverse: bool = False, size: str = "32px") -> rx.Component:
    return rx.hstack(
        rx.image(
            src="/logo-inverse.svg" if inverse else "/logo.svg",
            width=size,
            height=size,
            alt="Quantix",
        ),
        rx.text(
            T("Quantix"),
            size="4",
            class_name="wordmark",
            color=WHITE if inverse else INK,
        ),
        align="center",
        spacing="3",
    )


def home_brand(inverse: bool = False) -> rx.Component:
    """The logo links to each role's home screen."""
    return rx.link(
        brand(inverse),
        href=rx.cond(AuthState.is_admin, "/dashboard", "/shop"),
        underline="none",
        class_name="brand-link",
        aria_label=T("Quantix home"),
    )


def pill(label, tone: str, small: bool = False) -> rx.Component:
    return rx.box(
        rx.box(class_name="dot"),
        label,
        class_name=f"pill pill-{tone}" + (" pill-sm" if small else ""),
    )


def stock_badge(status, admin: bool = True) -> rx.Component:
    return rx.match(
        status,
        ("out", pill(T("out_stock"), "red")),
        ("low", pill(T("low_stock"), "amber")),
        (
            "over",
            pill(T("Over stock"), "ink") if admin else pill(T("in_stock"), "green"),
        ),
        pill(T("in_stock"), "green"),
    )


def order_badge(status) -> rx.Component:
    return rx.match(
        status,
        ("to_pay", pill(T("tab_pay"), "blue")),
        ("pending", pill(T("tab_ship"), "amber")),
        ("shipped", pill(T("st_shipped"), "blue")),
        ("delivered", pill(T("st_delivered"), "green")),
        ("completed", pill(T("tab_done"), "ink")),
        pill(T("tab_cancel"), "gray"),
    )


def cart_badge() -> rx.Component:
    return rx.cond(
        ShopState.cart_count > 0,
        rx.badge(ShopState.cart_count, radius="medium", class_name="pop-in"),
        rx.fragment(),
    )


def count_badge(count) -> rx.Component:
    return rx.cond(
        count > 0,
        rx.badge(count, radius="medium", class_name="pop-in"),
        rx.fragment(),
    )


def nav_link(label: str, icon: str, href: str) -> rx.Component:
    active = rx.State.router.page.path.contains(href)
    return rx.link(
        rx.hstack(
            rx.icon(icon, size=18),
            rx.text(T(label), size="2", weight="medium"),
            rx.spacer(),
            (
                cart_badge()
                if href == "/cart"
                else count_badge(NotifyState.unread)
                if href == "/notifications"
                else rx.fragment()
            ),
            align="center",
            spacing="3",
        ),
        href=href,
        underline="none",
        class_name=rx.cond(active, "nav-link active", "nav-link"),
    )


def nav_group(items: tuple) -> rx.Component:
    return rx.vstack(*[nav_link(*item) for item in items], spacing="1", width="100%")


def user_avatar(size: str = "2") -> rx.Component:
    return rx.cond(
        AuthState.avatar != "",
        rx.avatar(
            src=rx.cond(
                AuthState.avatar.startswith("http"),
                AuthState.avatar,
                rx.get_upload_url(AuthState.avatar),
            ),
            fallback=AuthState.initial,
            size=size,
            radius="full",
        ),
        rx.avatar(
            fallback=AuthState.initial, size=size, radius="full", variant="solid"
        ),
    )


def account_identity() -> rx.Component:
    who = rx.hstack(
        user_avatar("2"),
        rx.vstack(
            rx.text(AuthState.username, size="2", weight="medium"),
            rx.text(AuthState.role, size="1", color=MUTED),
            spacing="0",
            align="start",
        ),
        align="center",
        spacing="3",
    )
    return rx.cond(
        AuthState.is_admin,
        who,
        rx.link(who, href="/profile", underline="none", class_name="account-link"),
    )


def account_card() -> rx.Component:
    return rx.hstack(
        account_identity(),
        rx.spacer(),
        rx.icon_button(
            rx.icon("log-out", size=16),
            variant="ghost",
            color_scheme="gray",
            aria_label=T("Log out"),
            on_click=AuthState.logout,
        ),
        align="center",
        width="100%",
        padding_top="1rem",
        border_top="1px solid var(--line)",
    )


def sidebar_body() -> rx.Component:
    return rx.vstack(
        rx.box(home_brand(), padding="0.25rem 0.5rem 1rem"),
        rx.cond(AuthState.is_admin, nav_group(ADMIN_NAV), nav_group(CUSTOMER_NAV)),
        rx.spacer(),
        rx.mobile_and_tablet(language_select()),
        account_card(),
        height="100%",
        width="100%",
        spacing="4",
    )


def _search_row(term, icon: str, removable: bool) -> rx.Component:
    return rx.box(
        rx.icon(icon, size=15, class_name="sp-icon"),
        rx.text(term, size="2", class_name="sp-term"),
        rx.cond(
            removable,
            rx.box(
                rx.icon("x", size=14),
                class_name="sp-x",
                role="button",
                aria_label=T("Remove"),
                on_mouse_down=ShopState.forget_search(term),
            ),
            rx.fragment(),
        ),
        class_name="sp-row",
        on_mouse_down=ShopState.choose_search(term),
        role="option",
    )


def _search_panel() -> rx.Component:
    """Recent searches while the box is empty, product suggestions while typing."""
    s = ShopState
    return rx.cond(
        s.show_search_panel,
        rx.box(
            rx.cond(
                s.query == "",
                rx.box(
                    rx.hstack(
                        rx.text(
                            T("Recent searches"), size="1", weight="medium", color=MUTED
                        ),
                        rx.spacer(),
                        rx.text(
                            T("Clear"),
                            size="1",
                            class_name="sp-clear",
                            on_mouse_down=s.clear_searches,
                            role="button",
                        ),
                        align="center",
                        class_name="sp-head",
                    ),
                    rx.foreach(
                        s.recent_searches, lambda t: _search_row(t, "history", True)
                    ),
                ),
                rx.box(
                    rx.text(
                        T("Suggestions"),
                        size="1",
                        weight="medium",
                        color=MUTED,
                        class_name="sp-head",
                    ),
                    rx.foreach(
                        s.suggestions, lambda t: _search_row(t, "search", False)
                    ),
                ),
            ),
            class_name="search-panel",
            role="listbox",
        ),
        rx.fragment(),
    )


def bell() -> rx.Component:
    return rx.link(
        rx.box(
            rx.icon("bell", size=20),
            rx.cond(
                NotifyState.unread > 0,
                rx.badge(NotifyState.unread, radius="medium", class_name="topbar-badge"),
                rx.fragment(),
            ),
            class_name="topbar-cart",
        ),
        href="/notifications",
        aria_label=T("nav_notifications"),
        color="inherit",
    )


def admin_topbar() -> rx.Component:
    return rx.desktop_only(
        rx.box(rx.spacer(), language_picker("1"), bell(), class_name="topbar admin-top")
    )


def topbar() -> rx.Component:
    """Shopee-style search that stays on top of every customer page."""
    return rx.box(
        rx.mobile_and_tablet(menu_drawer()),
        rx.box(
            rx.input(
                rx.input.slot(rx.icon("search", size=16)),
                placeholder=T("search"),
                value=ShopState.query,
                on_change=ShopState.set_query,
                debounce_timeout=250,
                on_key_down=ShopState.search_key,
                size="3",
                radius="medium",
                aria_label=T("search"),
                class_name="search-input",
                on_focus=ShopState.open_search,
                on_blur=ShopState.close_search,
                auto_complete="off",
            ),
            _search_panel(),
            class_name="topbar-search",
        ),
        rx.desktop_only(language_picker("1")),
        bell(),
        rx.link(
            rx.box(
                rx.icon("shopping-cart", size=20),
                rx.cond(
                    ShopState.cart_lines_count > 0,
                    rx.badge(
                        ShopState.cart_lines_count,
                        radius="medium",
                        class_name="topbar-badge",
                    ),
                    rx.fragment(),
                ),
                class_name="topbar-cart",
            ),
            href="/cart",
            aria_label=T("nav_cart"),
            color="inherit",
        ),
        class_name="topbar",
    )


def menu_drawer() -> rx.Component:
    return rx.drawer.root(
        rx.drawer.trigger(
            rx.icon_button(
                rx.icon("menu"),
                variant="soft",
                color_scheme="gray",
                radius="medium",
                aria_label=T("Menu"),
            )
        ),
        rx.drawer.overlay(),
        rx.drawer.portal(
            rx.drawer.content(
                rx.box(sidebar_body(), padding="1.25rem 1rem", height="100%"),
                background=WHITE,
                height="100%",
                top="0",
                left="0",
                width="17rem",
                position="fixed",
            )
        ),
        direction="left",
    )


def mobile_bar() -> rx.Component:
    return rx.hstack(
        menu_drawer(),
        home_brand(),
        rx.spacer(),
        bell(),
        align="center",
        spacing="3",
        class_name="mobile-bar",
    )


def reveal_words(text: str) -> list[rx.Component]:
    """Splits text into words that rise into view one after another."""
    return [
        rx.el.span(rx.el.span(word, class_name=f"rw-in d{min(i, 15)}"), class_name="rw")
        for i, word in enumerate(text.split())
    ]


def page_header(title, subtitle, actions) -> rx.Component:
    heading = (
        rx.heading(
            *reveal_words(title),
            size="8",
            weight="medium",
            letter_spacing="-0.045em",
            class_name="app-title",
        )
        if isinstance(title, str)
        else rx.heading(
            title,
            size="8",
            weight="medium",
            letter_spacing="-0.045em",
            class_name="app-title",
        )
    )
    return rx.flex(
        rx.vstack(
            heading,
            rx.fragment()
            if isinstance(subtitle, str) and not subtitle
            else rx.text(subtitle, color=MUTED),
            spacing="1",
        ),
        rx.spacer(),
        actions or rx.fragment(),
        align="center",
        wrap="wrap",
        gap="3",
        margin_bottom="1.75rem",
        class_name="page-head",
    )


def confirm_dialog(
    trigger: rx.Component,
    title: str,
    description: str,
    confirm_label: str,
    on_confirm,
    color: str | None = None,
) -> rx.Component:
    """A standard confirmation alert for actions that are hard to undo."""
    confirm_props = {"color_scheme": color} if color else {}
    return rx.alert_dialog.root(
        rx.alert_dialog.trigger(trigger),
        rx.alert_dialog.content(
            rx.alert_dialog.title(title),
            rx.alert_dialog.description(description, size="2", color=MUTED),
            rx.hstack(
                rx.alert_dialog.cancel(
                    rx.button(T("Not now"), variant="soft", color_scheme="gray")
                ),
                rx.alert_dialog.action(
                    rx.button(confirm_label, on_click=on_confirm, **confirm_props)
                ),
                justify="end",
                margin_top="1.25rem",
            ),
            max_width="26rem",
        ),
    )


def chat_fab() -> rx.Component:
    path = rx.State.router.page.path
    return rx.cond(
        (
            AuthState.is_customer
            & (path != "/help")
            & (path != "/rate/[order_id]")
            & (path != "/cart")
            & (path != "/checkout")
        )
        | (AuthState.is_admin & (path != "/support")),
        rx.button(
            rx.icon("message-circle", size=20),
            rx.text(
                rx.cond(AuthState.is_admin, T("Inbox"), T("Chat")),
                size="2",
                weight="medium",
                class_name="fab-label",
            ),
            on_click=HelpState.go_chat,
            class_name="chat-fab",
            aria_label=rx.cond(
                AuthState.is_admin, T("Open support inbox"), T("Chat with support")
            ),
        ),
        rx.fragment(),
    )


def shell(
    *children: rx.Component,
    title: str,
    subtitle="",
    actions: rx.Component | None = None,
    admin: bool | None = False,
    poll=None,
    loaded=None,
    skeleton: rx.Component | None = None,
    narrow: bool = False,
) -> rx.Component:
    allowed = (
        AuthState.is_authenticated
        if admin is None
        else (AuthState.is_admin if admin else AuthState.is_customer)
    )
    body = rx.fragment(*children)
    return rx.cond(
        allowed,
        rx.box(
            rx.desktop_only(rx.box(sidebar_body(), class_name="sidebar")),
            rx.box(
                rx.mobile_and_tablet(
                    rx.cond(AuthState.is_admin, mobile_bar(), rx.fragment())
                ),
                rx.cond(
                    AuthState.is_customer,
                    topbar(),
                    rx.cond(AuthState.is_admin, admin_topbar(), rx.fragment()),
                ),
                rx.box(
                    page_header(title, subtitle, actions)
                    if not (isinstance(title, str) and title == "")
                    else rx.fragment(),
                    rx.cond(loaded, body, skeleton) if loaded is not None else body,
                    class_name="main page-enter page-narrow"
                    if narrow
                    else "main page-enter",
                ),
                rx.moment(interval=POLL_MS, on_change=poll, display="none"),
                chat_fab(),
                rx.cond(
                    AuthState.is_admin,
                    rx.fragment(
                        rx.moment(
                            interval=POLL_MS, on_change=AdminSync.watch, display="none"
                        ),
                        rx.moment(
                            interval=POLL_MS,
                            on_change=NotifyState.watch,
                            display="none",
                        ),
                        rx.cond(
                            AdminSync.ping % 2 == 0,
                            rx.box(on_mount=AdminSync.watch_now, display="none"),
                            rx.box(
                                on_mount=AdminSync.watch_now,
                                display="none",
                                id="ping-b",
                            ),
                        ),
                    ),
                    rx.moment(
                        interval=POLL_MS, on_change=NotifyState.watch, display="none"
                    ),
                ),
                flex="1",
                min_width="0",
            ),
            class_name="app-shell",
        ),
        shell_skeleton(),
    )


def dialog_title(title, size: str = "4") -> rx.Component:
    return rx.flex(
        rx.dialog.title(title, size=size, margin="0"),
        rx.dialog.close(
            rx.icon_button(
                rx.icon("x", size=18),
                type="button",
                variant="ghost",
                color_scheme="gray",
                aria_label=T("Close"),
            )
        ),
        justify="between",
        align="center",
        margin_bottom="0.75rem",
    )


def card(*children: rx.Component, class_name: str = "card", **props) -> rx.Component:
    return rx.box(*children, class_name=class_name, **props)


def stat_card(label: str, value, dark: bool = False) -> rx.Component:
    return rx.box(
        rx.text(label, size="2", class_name="lbl"),
        rx.heading(
            value,
            size="8",
            margin_top="1rem",
            letter_spacing="-0.055em",
            class_name="stat-value",
        ),
        class_name="card dark" if dark else "card",
    )


def product_image(url, alt) -> rx.Component:
    return rx.box(
        rx.cond(
            url != "",
            rx.image(
                src=url,
                alt=alt,
                loading="eager",
                class_name="media-img",
                custom_attrs={"decoding": "async", "fetchPriority": "high"},
            ),
            rx.box(rx.icon("package", size=28), class_name="media-fallback"),
        ),
        class_name="media-stack",
    )


def thumb(product: ProductView) -> rx.Component:
    return rx.box(product_image(product.image_url, product.name), class_name="thumb")


def filter_menu(
    current, *items: rx.Component, icon: str = "list-filter"
) -> rx.Component:
    return rx.box(
        rx.menu.root(
            rx.menu.trigger(
                rx.button(
                    rx.icon(icon, size=16),
                    rx.text(current, class_name="seg-menu-label"),
                    rx.icon("chevron-down", size=16),
                    variant="outline",
                    color_scheme="gray",
                    size="3",
                    class_name="seg-menu-btn",
                )
            ),
            rx.menu.content(*items, size="2", class_name="seg-menu-list"),
        ),
        class_name="seg-menu",
    )


def menu_choice(label, active, on_click) -> rx.Component:
    return rx.menu.item(
        rx.hstack(
            rx.text(label),
            rx.spacer(),
            rx.cond(active, rx.icon("check", size=16), rx.fragment()),
            width="100%",
            align="center",
        ),
        on_click=on_click,
        class_name="seg-menu-item",
    )


def segmented(options, value, on_change, fill: bool = False) -> rx.Component:
    many = len(options) >= 4
    tabs = rx.box(
        *[
            rx.el.button(
                label,
                type="button",
                role="tab",
                aria_selected=value == val,
                class_name=rx.cond(value == val, "seg-item on", "seg-item"),
                on_click=on_change(val),
            )
            for label, val in options
        ],
        role="tablist",
        class_name=("seg seg-fill" if fill else "seg") + (" seg-many" if many else ""),
    )
    if not many:
        return tabs
    current = rx.match(value, *[(val, label) for label, val in options], options[0][0])
    return rx.fragment(
        tabs,
        filter_menu(
            current,
            *[
                menu_choice(label, value == val, on_change(val))
                for label, val in options
            ],
        ),
    )


def empty_state(icon: str, title: str, hint: str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.box(rx.icon(icon, size=28), class_name="empty-icon"),
            rx.text(title, weight="medium"),
            rx.text(hint, size="2", color=MUTED),
            align="center",
            spacing="2",
        ),
        padding="3rem 1rem",
        width="100%",
    )


def qty_stepper(value, on_minus, on_plus) -> rx.Component:
    """Minus and plus pinned to the ends, with the number centred between them."""
    return rx.box(
        rx.icon_button(
            rx.icon("minus", size=14),
            size="1",
            variant="soft",
            color_scheme="gray",
            radius="medium",
            aria_label=T("Decrease"),
            class_name="stock-step",
            on_click=on_minus,
        ),
        rx.text(value, weight="medium", class_name="stepper-value"),
        rx.icon_button(
            rx.icon("plus", size=14),
            size="1",
            variant="soft",
            color_scheme="gray",
            radius="medium",
            aria_label=T("Increase"),
            class_name="stock-step",
            on_click=on_plus,
        ),
        class_name="stepper",
    )


def stock_editor(key, value, on_minus, on_plus, on_commit) -> rx.Component:
    """Type an exact stock count, or nudge it by one."""
    return rx.hstack(
        rx.icon_button(
            rx.icon("minus", size=14),
            size="1",
            variant="soft",
            color_scheme="gray",
            radius="medium",
            aria_label=T("Decrease"),
            class_name="stock-step",
            on_click=on_minus,
        ),
        rx.input(
            key=key,
            default_value=value,
            on_blur=on_commit,
            input_mode="numeric",
            size="1",
            radius="large",
            aria_label=T("Stock quantity"),
            class_name="stock-input",
        ),
        rx.icon_button(
            rx.icon("plus", size=14),
            size="1",
            variant="soft",
            color_scheme="gray",
            radius="medium",
            aria_label=T("Increase"),
            class_name="stock-step",
            on_click=on_plus,
        ),
        align="center",
        spacing="2",
    )


def sk(width: str = "100%", height: str = "1rem", radius: str = "10px") -> rx.Component:
    return rx.box(
        class_name="skeleton", width=width, height=height, border_radius=radius
    )


def skeleton_stats(count: int = 4) -> rx.Component:
    return rx.grid(
        *[
            rx.vstack(
                rx.hstack(
                    sk("5rem", "0.8rem"),
                    rx.spacer(),
                    sk("40px", "40px", "12px"),
                    align="center",
                    width="100%",
                ),
                sk("8rem", "2.6rem"),
                spacing="5",
                align="stretch",
                class_name="card",
            )
            for _ in range(count)
        ],
        columns=rx.breakpoints(initial="1", sm="2", lg=str(count)),
        spacing="4",
        width="100%",
    )


def skeleton_table(rows: int = 7) -> rx.Component:
    return rx.vstack(
        sk("14rem", "2.2rem"),
        *[
            rx.hstack(
                sk("44px", "44px", "12px"),
                sk("30%", "0.9rem"),
                rx.spacer(),
                sk("12%", "0.9rem"),
                sk("10%", "1.4rem", "99px"),
                align="center",
                spacing="4",
                width="100%",
            )
            for _ in range(rows)
        ],
        spacing="4",
        align="stretch",
        class_name="card",
    )


def skeleton_cards(count: int = 8) -> rx.Component:
    return rx.grid(
        *[
            rx.vstack(
                sk("100%", "13rem", "14px"),
                sk("40%", "0.8rem"),
                sk("75%", "1.1rem"),
                spacing="3",
                align="stretch",
                class_name="card product-card",
            )
            for _ in range(count)
        ],
        columns=rx.breakpoints(initial="1", sm="2", lg="3", xl="4"),
        spacing="4",
        width="100%",
    )


def skeleton_list(count: int = 4) -> rx.Component:
    return rx.vstack(
        *[
            rx.vstack(
                sk("40%", "1.2rem"),
                sk("80%", "0.9rem"),
                spacing="3",
                align="stretch",
                class_name="card",
            )
            for _ in range(count)
        ],
        spacing="3",
        align="stretch",
        width="100%",
    )


def skeleton_dashboard() -> rx.Component:
    return rx.vstack(
        skeleton_stats(),
        rx.grid(
            rx.vstack(
                sk("30%", "1.2rem"),
                sk("100%", "15rem", "14px"),
                spacing="4",
                align="stretch",
                class_name="card",
                grid_column=rx.breakpoints(initial="auto", lg="span 2"),
            ),
            skeleton_list(3),
            columns=rx.breakpoints(initial="1", lg="3"),
            spacing="4",
            width="100%",
        ),
        skeleton_table(4),
        spacing="4",
        align="stretch",
        width="100%",
    )


def shell_skeleton() -> rx.Component:
    side = rx.vstack(
        rx.hstack(
            sk("32px", "32px", "10px"),
            sk("5rem", "1.1rem"),
            align="center",
            spacing="3",
        ),
        rx.vstack(
            *[sk("100%", "2.4rem", "12px") for _ in range(4)],
            spacing="2",
            width="100%",
            margin_top="1rem",
        ),
        spacing="4",
        class_name="sk-side",
    )
    return rx.box(
        rx.desktop_only(side),
        rx.vstack(
            sk("14rem", "2.4rem"),
            skeleton_dashboard(),
            spacing="5",
            align="stretch",
            class_name="main",
            flex="1",
        ),
        class_name="app-shell",
    )
