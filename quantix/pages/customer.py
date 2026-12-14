import reflex as rx

from ..theme import AMBER, GREEN_D

from ..mascot import qubie
from ..components import (
    filter_menu,
    menu_choice,
    segmented,
    MUTED,
    card,
    confirm_dialog,
    empty_state,
    order_badge,
    product_image,
    qty_stepper,
    shell,
    skeleton_cards,
    skeleton_list,
    stock_badge,
    user_avatar,
)
from ..i18n import T, pn
from ..react_libs import virtual_list
from ..schemas import CartLine, OrderView, ProductView
from ..states.auth import AuthState
from ..states.profile import ProfileState
from ..states.promo import PromoState
from ..states.shop import ShopState
from .voucher_ui import voucher_dialog, voucher_select_row
from .widgets import password_input


def card_plain(*children, **props) -> rx.Component:
    return rx.box(*children, class_name="card cart-card", **props)


def product_card(p: ProductView) -> rx.Component:
    return rx.box(
        rx.box(
            product_image(p.image_url, p.name),
            rx.cond(
                p.discount_label != "",
                rx.box(p.discount_label, class_name="sale-tag"),
                rx.fragment(),
            ),
            rx.button(
                rx.icon("plus", size=16),
                T("Add"),
                radius="medium",
                class_name="add-fab",
                disabled=p.stock <= 0,
                on_click=ShopState.add(p.id).stop_propagation,
            ),
            class_name="card-media",
            on_click=rx.redirect(f"/product/{p.id}"),
            cursor="pointer",
        ),
        rx.vstack(
            rx.text(rx.cond(p.brand != "", p.brand, p.category), size="1", color=MUTED),
            rx.link(
                pn(p.name),
                href=f"/product/{p.id}",
                weight="medium",
                size="2",
                underline="none",
                color="inherit",
                class_name="clamp-2 pc-name",
            ),
            rx.cond(
                p.review_count > 0,
                rx.hstack(
                    rx.icon("star", size=12, fill=AMBER, color=AMBER),
                    rx.text(
                        f"{p.rating_label} ({p.review_count})", size="1", color=MUTED
                    ),
                    spacing="1",
                    align="center",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                rx.text(p.price_label, weight="medium"),
                rx.cond(
                    p.compare_label != "",
                    rx.text(
                        p.compare_label,
                        size="1",
                        color=MUTED,
                        text_decoration="line-through",
                    ),
                    rx.fragment(),
                ),
                rx.spacer(),
                stock_badge(p.status, admin=False),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            spacing="1",
            width="100%",
            align="start",
            padding="0 0.4rem 0.4rem",
        ),
        class_name="card product-card hover-lift",
    )


def category_pill(name: str) -> rx.Component:
    return rx.button(
        name,
        size="2",
        radius="medium",
        variant=rx.cond(ShopState.category == name, "solid", "soft"),
        color_scheme="gray",
        high_contrast=rx.cond(ShopState.category == name, True, False),
        on_click=ShopState.set_category(name),
    )


def _deal_tile(p: ProductView) -> rx.Component:
    return rx.link(
        rx.box(
            rx.box(product_image(p.image_url, p.name), class_name="bn-tile-img"),
            rx.vstack(
                rx.text(pn(p.name), size="2", weight="medium", class_name="clamp-2"),
                rx.hstack(
                    rx.text(p.price_label, size="3", weight="bold"),
                    rx.cond(
                        p.compare_label != "",
                        rx.text(p.compare_label, size="1", class_name="bn-was"),
                        rx.fragment(),
                    ),
                    rx.cond(
                        p.discount_label != "",
                        rx.text(
                            p.discount_label,
                            size="1",
                            weight="bold",
                            class_name="bn-off",
                        ),
                        rx.fragment(),
                    ),
                    spacing="2",
                    align="baseline",
                    wrap="wrap",
                ),
                spacing="1",
                align="start",
                class_name="bn-tile-copy",
            ),
            class_name="bn-tile",
        ),
        href=f"/product/{p.id}",
        underline="none",
        color="inherit",
    )


def _cta(label: str, href: str) -> rx.Component:
    return rx.link(rx.button(label, size="3", class_name="bn-cta"), href=href)


def _banner(tone: str, copy: rx.Component, media: rx.Component) -> rx.Component:
    return rx.box(copy, media, class_name=f"bn-slide {tone}")


def _product_banner(tone: str, label, p: ProductView) -> rx.Component:
    return _banner(
        tone,
        rx.vstack(
            rx.text(label, class_name="bn-label"),
            rx.heading(pn(p.name), as_="h2", class_name="bn-title"),
            rx.cond(
                p.color != "",
                rx.text(T("Colour") + ": " + p.color, class_name="bn-sub"),
                rx.fragment(),
            ),
            rx.hstack(
                rx.text(p.price_label, class_name="bn-price"),
                rx.cond(
                    p.compare_label != "",
                    rx.text(p.compare_label, class_name="bn-was"),
                    rx.fragment(),
                ),
                rx.cond(
                    p.discount_label != "",
                    rx.text(p.discount_label, class_name="bn-off"),
                    rx.fragment(),
                ),
                spacing="3",
                align="baseline",
                wrap="wrap",
            ),
            _cta(T("Shop now"), "/product/" + p.id.to_string()),
            spacing="3",
            align="start",
            class_name="bn-copy",
        ),
        rx.box(product_image(p.image_url, p.name), class_name="bn-media bn-photo"),
    )


def _delivery_banner() -> rx.Component:
    return _banner(
        "bn-ink",
        rx.vstack(
            rx.text(T("Delivery"), class_name="bn-label"),
            rx.heading(
                T("From ₱79, at your door in 1 to 3 days"),
                as_="h2",
                class_name="bn-title",
            ),
            rx.text(
                T("Track every parcel and cancel any time before it ships."),
                class_name="bn-sub",
            ),
            _cta(T("Shop now"), "#products"),
            spacing="3",
            align="start",
            class_name="bn-copy",
        ),
        rx.box(
            rx.box(
                rx.text("₱79", class_name="bn-figure"),
                rx.text(T("Shipping from"), class_name="bn-cap"),
                class_name="bn-stat",
            ),
            rx.box(
                rx.text("1 to 3", class_name="bn-figure"),
                rx.text(T("Days to deliver"), class_name="bn-cap"),
                class_name="bn-stat",
            ),
            class_name="bn-media bn-stats",
        ),
    )


def _qubie_banner() -> rx.Component:
    return _banner(
        "bn-mint",
        rx.vstack(
            rx.text(T("Meet Qubie"), class_name="bn-label"),
            rx.heading(
                T("Hi, I'm Qubie, your parcel pal!"), as_="h2", class_name="bn-title"
            ),
            rx.text(
                T(
                    "I keep your stock counted and your orders on track. Say hi in Help any time."
                ),
                class_name="bn-sub",
            ),
            _cta(T("Say hi"), "/help"),
            spacing="3",
            align="start",
            class_name="bn-copy",
        ),
        rx.box(qubie("qubie-hero"), class_name="bn-media bn-mascot"),
    )


def _step(icon: str, label: str, delta: int) -> rx.Component:
    return rx.icon_button(
        rx.icon(icon, size=20),
        variant="outline",
        color_scheme="gray",
        aria_label=T(label),
        on_click=PromoState.step_ad(delta),
        class_name=f"bn-arrow {'bn-prev' if delta < 0 else 'bn-next'}",
    )


def shop_hero() -> rx.Component:
    s = PromoState
    slides = rx.match(
        s.ad,
        (
            0,
            _product_banner(
                "bn-paper",
                rx.cond(s.sale_count > 0, T("Top deal"), T("New arrival")),
                s.feature_a,
            ),
        ),
        (1, _delivery_banner()),
        (2, _product_banner("bn-green", T("Customer favourite"), s.feature_b)),
        _qubie_banner(),
    )
    return rx.box(
        rx.box(
            rx.box(slides, key=s.ad.to_string(), class_name="bn-stage"),
            _step("chevron-left", "Previous", -1),
            _step("chevron-right", "Next", 1),
            rx.box(
                *[
                    rx.box(
                        rx.box(class_name="bn-fill"),
                        class_name=rx.cond(s.ad == i, "bn-dot on", "bn-dot"),
                        on_click=s.set_ad(i),
                        role="button",
                        aria_label=f"Ad {i + 1}",
                    )
                    for i in range(4)
                ],
                class_name="bn-dots",
            ),
            class_name="bn-main",
        ),
        rx.box(
            rx.cond(
                s.deals.length() > 1,
                rx.fragment(_deal_tile(s.deals[0]), _deal_tile(s.deals[1])),
                rx.fragment(),
            ),
            class_name="bn-side",
        ),
        class_name="bn-grid",
    )


def shop_page() -> rx.Component:
    s = ShopState
    return shell(
        shop_hero(),
        rx.flex(
            rx.hstack(
                rx.foreach(s.categories, category_pill),
                wrap="wrap",
                spacing="2",
                class_name="pill-row",
            ),
            filter_menu(
                s.category,
                rx.foreach(
                    s.categories,
                    lambda n: menu_choice(n, s.category == n, s.set_category(n)),
                ),
                icon="layout-grid",
            ),
            id="products",
            class_name="shop-toolbar",
        ),
        rx.cond(
            s.visible.length() > 0,
            rx.grid(
                rx.foreach(s.visible, product_card),
                columns=rx.breakpoints(initial="2", sm="3", lg="4"),
                spacing="4",
                class_name="stagger",
            ),
            empty_state("search-x", T("nothing"), T("nothing_sub")),
        ),
        title=T("title_shop"),
        loaded=s.loaded,
        skeleton=skeleton_cards(8),
        poll=s.watch_orders,
    )


def cart_line(line: CartLine) -> rx.Component:
    return rx.box(
        rx.checkbox(
            checked=line.selected,
            on_change=ShopState.toggle_line(line.id),
            size="3",
            color_scheme="green",
            aria_label=T("Select item"),
            class_name="cart-check",
        ),
        rx.link(
            rx.box(
                product_image(line.image_url, line.name), class_name="thumb cart-thumb"
            ),
            href=f"/product/{line.id}",
        ),
        rx.box(
            rx.link(
                rx.text(pn(line.name), size="2", weight="medium"),
                href=f"/product/{line.id}",
                underline="none",
                color="inherit",
            ),
            rx.text(
                line.price_label, size="2", color=MUTED, class_name="cart-info-price"
            ),
            class_name="cart-info",
        ),
        rx.box(rx.text(line.price_label, size="2"), class_name="cart-unit"),
        rx.box(
            qty_stepper(
                line.qty,
                ShopState.change_qty(line.id, -1),
                ShopState.change_qty(line.id, 1),
            ),
            class_name="cart-qty",
        ),
        rx.box(
            rx.text(
                line.subtotal_label, size="2", weight="bold", class_name="cart-total"
            ),
            class_name="cart-sub",
        ),
        rx.icon_button(
            rx.icon("trash-2", size=15),
            variant="ghost",
            color_scheme="gray",
            aria_label=T("Remove"),
            on_click=ShopState.remove(line.id),
            class_name="cart-del",
        ),
        class_name="cart-line",
    )


def _cart_head() -> rx.Component:
    s = ShopState
    return rx.box(
        rx.checkbox(
            checked=s.all_selected,
            on_change=lambda _v: s.toggle_all(),
            size="3",
            color_scheme="green",
            aria_label=T("Select all"),
            class_name="cart-check",
        ),
        rx.text(T("Product"), size="2", class_name="cart-h cart-h-info"),
        rx.text(T("Unit price"), size="2", class_name="cart-h cart-unit"),
        rx.text(T("Quantity"), size="2", class_name="cart-h cart-qty"),
        rx.text(T("Total price"), size="2", class_name="cart-h cart-sub"),
        rx.text(T("Actions"), size="2", class_name="cart-h cart-del"),
        class_name="cart-line cart-head",
    )


def _store_row() -> rx.Component:
    return rx.hstack(
        rx.icon("store", size=18),
        rx.text(T("Quantix Official Store"), weight="bold", size="2"),
        rx.badge(T("Official"), color_scheme="green", variant="soft", size="1"),
        align="center",
        spacing="2",
        padding="0.9rem 1rem",
        border_bottom="1px solid var(--line)",
    )


def _checkout_bar() -> rx.Component:
    s = ShopState
    return rx.box(
        rx.box(
            rx.hstack(
                rx.checkbox(
                    checked=s.all_selected,
                    on_change=lambda _v: s.toggle_all(),
                    size="3",
                    color_scheme="green",
                    aria_label=T("Select all"),
                ),
                rx.text(
                    T("Select all") + " (" + s.cart_lines_count.to_string() + ")",
                    size="2",
                    class_name="bar-all",
                ),
                rx.button(
                    T("Delete"),
                    variant="ghost",
                    color_scheme="gray",
                    size="2",
                    on_click=s.remove_unticked,
                    class_name="bar-del",
                ),
                align="center",
                spacing="3",
            ),
            rx.spacer(),
            rx.box(
                rx.box(
                    rx.text(
                        T("Total")
                        + " ("
                        + s.cart_count.to_string()
                        + " "
                        + T("items")
                        + ")",
                        size="1",
                        color=MUTED,
                    ),
                    rx.text(
                        s.cart_total, size="5", weight="bold", class_name="bar-total"
                    ),
                    class_name="bar-sum",
                ),
                rx.cond(
                    s.nothing_selected,
                    rx.button(
                        T("checkout"), size="3", disabled=True, class_name="bar-go"
                    ),
                    rx.link(
                        rx.button(
                            T("checkout"),
                            size="3",
                            color_scheme="green",
                            class_name="bar-go",
                        ),
                        href="/checkout",
                    ),
                ),
                class_name="bar-right",
            ),
            class_name="bar-inner",
        ),
        class_name="cart-bar",
    )


def cart_page() -> rx.Component:
    s = ShopState
    return shell(
        rx.cond(
            s.lines.length() > 0,
            rx.box(
                rx.box(
                    voucher_dialog(),
                    _cart_head(),
                    card_plain(
                        _store_row(),
                        rx.box(rx.foreach(s.lines, cart_line), class_name="cart-lines"),
                        voucher_select_row(),
                        rx.hstack(
                            rx.icon("truck", size=18),
                            rx.text(T("shipping"), size="2", weight="medium"),
                            rx.spacer(),
                            rx.text(
                                s.cart_shipping
                                + "  ·  "
                                + T("eta_in")
                                + " "
                                + s.cart_eta,
                                size="2",
                                color=MUTED,
                            ),
                            align="center",
                            spacing="3",
                            padding="0.9rem 1rem",
                            border_top="1px solid var(--line)",
                        ),
                    ),
                    class_name="cart-main",
                ),
                _checkout_bar(),
                class_name="cart-wrap",
            ),
            card(empty_state("shopping-cart", T("cart_empty"), T("cart_empty_sub"))),
        ),
        title=T("title_cart"),
        subtitle="",
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.watch_orders,
    )


def order_line(line) -> rx.Component:
    """One purchased item; opens the product page like Shopee does."""
    return rx.link(
        rx.hstack(
            rx.box(
                product_image(line.image_url, line.name), class_name="thumb order-thumb"
            ),
            rx.vstack(
                rx.text(
                    pn(line.name), size="2", weight="medium", class_name="clamp-2"
                ),
                rx.text(f"x{line.qty}", size="1", color=MUTED),
                spacing="1",
                align="start",
                min_width="0",
            ),
            rx.spacer(),
            rx.text(line.unit_label, size="2", weight="medium", class_name="nowrap"),
            align="center",
            spacing="3",
            width="100%",
        ),
        href=f"/product/{line.product_id}",
        underline="none",
        color="inherit",
        class_name="order-line",
    )


def order_card(order: OrderView) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.hstack(
                rx.icon("store", size=16),
                rx.text(T("Quantix Official Store"), size="2", weight="medium"),
                align="center",
                spacing="2",
            ),
            rx.spacer(),
            order_badge(order.status),
            align="center",
            width="100%",
            padding_bottom="0.75rem",
            border_bottom="1px solid var(--line)",
        ),
        rx.vstack(
            rx.foreach(order.lines, order_line),
            spacing="0",
            width="100%",
            align="stretch",
        ),
        rx.flex(
            rx.text(
                T("Order") + " " + order.code + " · " + order.created,
                size="1",
                color=MUTED,
            ),
            rx.spacer(),
            rx.hstack(
                rx.text(
                    T("order_total") + " (" + order.units.to_string() + "):",
                    size="2",
                    color=MUTED,
                ),
                rx.text(order.total_label, weight="bold", size="4"),
                align="baseline",
                spacing="2",
            ),
            wrap="wrap",
            align="center",
            gap="2",
            padding_top="0.75rem",
            border_top="1px solid var(--line)",
        ),
        rx.hstack(
            rx.cond(
                order.can_receive,
                confirm_dialog(
                    rx.button(T("order_received"), size="2", color_scheme="green"),
                    T("Confirm receipt?"),
                    T(
                        "Only confirm once you have received every item in good condition."
                    ),
                    T("Yes, I received it"),
                    ShopState.receive(order.id),
                    "green",
                ),
                rx.fragment(),
            ),
            rx.cond(
                order.can_rate,
                rx.link(
                    rx.button(
                        rx.icon("star", size=15),
                        rx.cond(order.rating > 0, T("Edit review"), T("Rate")),
                        size="2",
                        class_name="rate-btn",
                    ),
                    href="/rate/" + order.id.to_string(),
                ),
                rx.fragment(),
            ),
            rx.link(
                rx.button(
                    T("view_details"), size="2", variant="soft", color_scheme="gray"
                ),
                href=f"/my-orders/{order.id}",
            ),
            justify="end",
            width="100%",
            margin_top="0.9rem",
            spacing="3",
            wrap="wrap",
        ),
        class_name="card hover-lift spot order-card",
    )


def my_orders_page() -> rx.Component:
    s = ShopState
    return shell(
        rx.box(
            segmented(
                [
                    (T("tab_all"), "all"),
                    (T("tab_pay"), "to_pay"),
                    (T("tab_ship"), "pending"),
                    (T("tab_receive"), "shipped"),
                    (T("tab_done"), "completed"),
                    (T("tab_cancel"), "cancelled"),
                ],
                s.order_tab,
                s.set_order_tab,
            ),
            margin_bottom="1.25rem",
        ),
        rx.cond(
            s.visible_orders.length() > 0,
            virtual_list(rx.foreach(s.visible_orders, order_card), row_gap=16),
            card(empty_state("receipt", T("no_orders"), T("no_orders_sub"))),
        ),
        title=T("title_orders"),
        subtitle=T("orders_sub"),
        loaded=s.loaded,
        skeleton=skeleton_list(4),
        poll=s.watch_orders,
    )


_LABEL_KEYS = {
    "Full name": "full_name",
    "Email": "email",
    "Contact number": "phone",
    "Street address, Barangay": "street",
    "City / municipality": "city",
    "Province": "province",
    "Postal code": "postal",
    "Password": "password",
}


def _row(label: str, control: rx.Component) -> rx.Component:
    return rx.box(
        rx.text(T(label), class_name="pf-label"),
        rx.box(control, class_name="pf-value"),
        class_name="pf-row",
    )


def _field(label: str, name: str, value, badge=None, **props) -> rx.Component:
    control = rx.input(name=name, default_value=value, width="100%", size="3", **props)
    if badge is not None:
        control = rx.vstack(control, badge, align="start", spacing="2", width="100%")
    return _row(label, control)


def _password_field(label: str, name: str) -> rx.Component:
    return _row(label, password_input(name, ""))


def _avatar_side() -> rx.Component:
    s = ProfileState
    return rx.vstack(
        rx.box(user_avatar("7"), class_name="avatar-xl"),
        rx.upload.root(
            rx.button(
                T("Choose photo"), size="2", variant="outline", color_scheme="gray"
            ),
            id="avatar",
            accept={
                "image/jpeg": [".jpg", ".jpeg"],
                "image/png": [".png"],
                "image/webp": [".webp"],
                "image/gif": [".gif"],
            },
            max_files=1,
            border="none",
            padding="0",
            on_drop=s.upload_avatar(rx.upload_files(upload_id="avatar")),
        ),
        rx.cond(
            AuthState.avatar != "",
            rx.button(
                T("Remove"),
                size="2",
                variant="ghost",
                color_scheme="red",
                on_click=s.remove_avatar,
            ),
            rx.fragment(),
        ),
        rx.text(
            T("JPG, PNG, GIF or WEBP up to 4 MB. We crop it to a square."),
            size="1",
            color=MUTED,
        ),
        align="center",
        spacing="3",
        class_name="pf-side",
    )


def _profile_form() -> rx.Component:
    s = ProfileState
    p = s.profile
    verified = rx.cond(
        AuthState.email_verified,
        rx.hstack(
            rx.icon("badge-check", size=16, color=GREEN_D),
            rx.text(T("Email verified"), size="2", color=MUTED),
            align="center",
            spacing="2",
        ),
        rx.link(
            T("Verify this email (optional)"),
            href="/verify-email",
            size="2",
            white_space="nowrap",
            class_name="tap-link",
        ),
    )
    return rx.form(
        rx.box(
            _row("Username", rx.text(AuthState.username, size="2", weight="medium")),
            _field("Full name", "full_name", p.full_name),
            _field("Email", "email", p.email, badge=verified, type="email"),
            _field("Contact number", "phone", p.phone, input_mode="tel"),
            _row(
                "Gender",
                rx.select(
                    s.genders,
                    name="gender",
                    default_value=p.gender,
                    placeholder=T("Select gender"),
                    width="100%",
                    position="popper",
                    size="3",
                ),
            ),
            _field("Date of birth", "birthdate", p.birthdate, type="date"),
            rx.cond(
                s.form_error != "",
                _row(
                    "",
                    rx.callout(
                        s.form_error,
                        icon="triangle-alert",
                        color_scheme="red",
                        width="100%",
                    ),
                ),
            ),
            _row("", rx.button(T("save"), type="submit", size="3")),
        ),
        on_submit=s.save,
    )


def _address_form() -> rx.Component:
    s = ProfileState
    p = s.profile
    return rx.form(
        rx.box(
            _field("Street address, Barangay", "address", p.address),
            _field("City / municipality", "city", p.city),
            _field("Province", "province", p.province),
            _field("Postal code", "postal_code", p.postal_code, max_length=4),
            rx.cond(
                s.form_error != "",
                _row(
                    "",
                    rx.callout(
                        s.form_error,
                        icon="triangle-alert",
                        color_scheme="red",
                        width="100%",
                    ),
                ),
            ),
            _row("", rx.button(T("save"), type="submit", size="3")),
        ),
        on_submit=s.save,
    )


def _panel(title: str, hint: str, *body) -> rx.Component:
    return card(
        rx.heading(T(title), size="5"),
        rx.text(T(hint), size="2", color=MUTED),
        rx.divider(margin_block="1.25rem 2.25rem"),
        *body,
        class_name="card pf-card",
    )


def _profile_card() -> rx.Component:
    return _panel(
        "My Profile",
        "Manage and protect your account",
        rx.box(_profile_form(), _avatar_side(), class_name="pf-layout"),
    )


def _address_card() -> rx.Component:
    return _panel("delivery_addr", "Where we send your orders", _address_form())


def _security_card() -> rx.Component:
    s = ProfileState
    return _panel(
        "password",
        "Changing your password signs you out on your other devices.",
        rx.form(
            rx.box(
                _password_field(T("Current password"), "current"),
                _password_field(T("New password (8+ characters)"), "new"),
                _password_field(T("Confirm new password"), "confirm"),
                rx.cond(
                    s.password_error != "",
                    _row(
                        "",
                        rx.callout(
                            s.password_error,
                            icon="triangle-alert",
                            color_scheme="red",
                            width="100%",
                        ),
                    ),
                ),
                _row("", rx.button(T("update_pw"), type="submit", size="3")),
            ),
            on_submit=s.change_password,
            reset_on_submit=True,
        ),
    )


def _account_link(key: str, icon: str, label: str) -> rx.Component:
    s = ProfileState
    return rx.button(
        rx.icon(icon, size=18),
        rx.text(T(label)),
        variant="ghost",
        color_scheme="gray",
        on_click=s.set_section(key),
        class_name=rx.cond(s.section == key, "acct-link on", "acct-link"),
    )


def _account_nav() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(user_avatar("5")),
            rx.vstack(
                rx.text(AuthState.username, weight="bold", size="2"),
                rx.text(T("Manage your account"), size="1", color=MUTED),
                spacing="0",
                align="start",
            ),
            align="center",
            spacing="3",
            class_name="acct-who",
        ),
        rx.box(
            _account_link("profile", "user-round", "My Profile"),
            _account_link("address", "map-pin", "delivery_addr"),
            _account_link("password", "lock-keyhole", "password"),
            class_name="acct-links",
        ),
        class_name="acct-nav",
    )


def profile_page() -> rx.Component:
    s = ProfileState
    return shell(
        rx.box(
            _account_nav(),
            rx.match(
                s.section,
                ("address", _address_card()),
                ("password", _security_card()),
                _profile_card(),
            ),
            class_name="pf-page",
        ),
        title="",
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.tick,
    )
