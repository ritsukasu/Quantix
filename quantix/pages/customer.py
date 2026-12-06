import reflex as rx


from ..i18n import T
from .voucher_ui import voucher_dialog, voucher_select_row

from ..components import (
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
from ..react_libs import motion, virtual_list
from ..schemas import CartLine, OrderView, ProductView
from ..states.auth import AuthState
from ..states.profile import ProfileState
from ..states.promo import PromoState
from ..states.shop import ShopState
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
                radius="full",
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
                p.name,
                href=f"/product/{p.id}",
                weight="medium",
                size="2",
                underline="none",
                color="inherit",
            ),
            rx.cond(
                p.review_count > 0,
                rx.hstack(
                    rx.icon("star", size=12, fill="#f5a524", color="#f5a524"),
                    rx.text(f"{p.rating_label} ({p.review_count})", size="1", color=MUTED),
                    spacing="1",
                    align="center",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                rx.text(p.price_label, weight="medium"),
                rx.cond(
                    p.compare_label != "",
                    rx.text(p.compare_label, size="1", color=MUTED, text_decoration="line-through"),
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
        radius="full",
        variant=rx.cond(ShopState.category == name, "solid", "soft"),
        color_scheme="gray",
        high_contrast=rx.cond(ShopState.category == name, True, False),
        on_click=ShopState.set_category(name),
    )




def _slide(cls: str, *children) -> rx.Component:
    return rx.box(*children, class_name=f"ad-slide {cls}")


def _deal_tile(p: ProductView, tone: str) -> rx.Component:
    return rx.link(
        rx.box(
            rx.vstack(
                rx.cond(
                    p.discount_label != "",
                    rx.badge(p.discount_label, color_scheme="red", variant="solid", size="2"),
                    rx.badge(T("New"), color_scheme="green", variant="solid", size="2"),
                ),
                rx.text(p.name, size="2", weight="bold", class_name="clamp-2 ad-deal-name"),
                rx.cond(p.color != "", rx.text(T("Colour") + ": " + p.color, size="1", class_name="ad-deal-colour"), rx.fragment()),
                rx.text(p.price_label, size="3", weight="bold", class_name="ad-deal-price"),
                spacing="2",
                align="start",
                class_name="ad-deal-copy",
            ),
            rx.box(product_image(p.image_url, p.name), class_name="ad-deal-img"),
            class_name=f"ad-deal {tone}",
        ),
        href=f"/product/{p.id}",
        underline="none",
        color="inherit",
    )


def _go(label: str, href: str | None = None, on_click=None) -> rx.Component:
    button = rx.button(label, size="3", radius="full", class_name="ad-cta", on_click=on_click)
    return rx.link(button, href=href) if href else button


def _ad(cls: str, kicker: str, title, sub, cta, visual=None, art: str = "") -> rx.Component:
    return _slide(
        cls,
        rx.vstack(
            rx.text(kicker, size="2", class_name="ad-kicker ad-anim"),
            rx.heading(title, size="8", class_name="ad-big ad-anim"),
            rx.text(sub, size="3", class_name="ad-sub ad-anim"),
            rx.box(cta, class_name="ad-anim"),
            spacing="3",
            align="start",
            class_name="ad-copy",
        ),
        rx.box(visual, class_name="ad-vis") if visual is not None else rx.fragment(),
        rx.image(src=art, alt="", class_name="ad-art") if art else rx.fragment(),
    )


def _ticket(v) -> rx.Component:
    return rx.box(
        rx.text(v.code, class_name="tk-code"),
        rx.text(v.saving_label, class_name="tk-save"),
        class_name="ad-ticket ad-pop",
    )


def _route_visual() -> rx.Component:
    return rx.box(
        rx.el.svg(
            rx.el.path(d="M12 150 C 90 150, 80 60, 170 70 S 250 130, 330 40", class_name="route-line"),
            rx.el.circle(cx="12", cy="150", r="7", class_name="route-pin"),
            rx.el.circle(cx="330", cy="40", r="7", class_name="route-pin end"),
            view_box="0 0 342 180",
            class_name="route-svg",
        ),
        rx.box(rx.icon("truck", size=22), class_name="route-truck"),
        rx.box(rx.icon("map-pin", size=14), rx.text("1 to 3 days"), class_name="route-tag ad-pop"),
        class_name="route-wrap",
    )


def _feature_ad(cls: str, kicker, p: ProductView, cta_label) -> rx.Component:
    """A product banner: the real photo on a soft halo, name, price and a way in."""
    return _slide(
        f"fx {cls}",
        rx.vstack(
            rx.box(rx.text(kicker), class_name="fx-tag ad-anim"),
            rx.text(p.brand, class_name="fx-brand ad-anim"),
            rx.heading(p.name, class_name="fx-name ad-anim"),
            rx.cond(p.color != "", rx.box(T("Colour") + ": " + p.color, class_name="fx-colour ad-anim"), rx.fragment()),
            rx.hstack(
                rx.text(p.price_label, class_name="fx-price"),
                rx.cond(p.compare_label != "", rx.text(p.compare_label, class_name="fx-was"), rx.fragment()),
                spacing="3",
                align="baseline",
                class_name="ad-anim",
            ),
            rx.box(
                rx.link(
                    rx.button(cta_label, size="3", radius="full", class_name="fx-cta"),
                    href="/product/" + p.id.to_string(),
                ),
                class_name="ad-anim",
            ),
            spacing="3",
            align="start",
            class_name="fx-copy",
        ),
        rx.box(
            rx.box(class_name="fx-halo"),
            rx.box(product_image(p.image_url, p.name), class_name="fx-photo ad-pop"),
            rx.cond(
                p.discount_label != "",
                rx.box(p.discount_label, class_name="fx-sticker ad-pop"),
                rx.fragment(),
            ),
            class_name="fx-stage",
        ),
    )


def shop_hero() -> rx.Component:
    s = PromoState
    slides = rx.match(
        s.ad,
        (0, _feature_ad("fx-red", rx.cond(s.sale_count > 0, T("Top deal"), T("New arrival")), s.feature_a, T("Shop now"))),
        (
            1,
            _ad(
                "s3",
                T("Delivery"),
                T("From ₱79, at your door in 1 to 3 days"),
                T("Track every parcel and cancel any time before it ships."),
                _go(T("Shop now"), "#products"),
                _route_visual(),
            ),
        ),
        (2, _feature_ad("fx-green", T("Customer favourite"), s.feature_b, T("Shop now"))),
        _ad(
            "s7",
            T("Meet Qubie"),
            T("Hi, I'm Qubie, your parcel pal!"),
            T("I keep your stock counted and your orders on track. Say hi in Help any time."),
            _go(T("Say hi"), "/help"),
            art="/qubie.svg",
        ),
    )
    return rx.box(
        rx.box(
            rx.box(slides, key=s.ad.to_string(), class_name="ad-slides"),
            rx.icon_button(
                rx.icon("chevron-left", size=20),
                variant="soft",
                color_scheme="gray",
                radius="full",
                aria_label=T("Previous"),
                on_click=s.step_ad(-1),
                class_name="ad-arrow ad-prev",
            ),
            rx.icon_button(
                rx.icon("chevron-right", size=20),
                variant="soft",
                color_scheme="gray",
                radius="full",
                aria_label=T("Next"),
                on_click=s.step_ad(1),
                class_name="ad-arrow ad-next",
            ),
            rx.box(
                *[
                    rx.box(
                        class_name=rx.cond(s.ad == i, "ad-dot on", "ad-dot"),
                        on_click=s.set_ad(i),
                        role="button",
                        aria_label=f"Ad {i + 1}",
                    )
                    for i in range(4)
                ],
                class_name="ad-dots",
            ),
            rx.moment(interval=7000, on_change=s.next_ad, display="none"),
            class_name="ad-main",
        ),
        rx.box(
            rx.cond(
                s.deals.length() > 1,
                rx.fragment(_deal_tile(s.deals[0], "t1"), _deal_tile(s.deals[1], "t2")),
                rx.fragment(),
            ),
            class_name="ad-side",
        ),
        class_name="ad-grid",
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
            id="products",
            class_name="shop-toolbar",
        ),
        rx.cond(
            s.visible.length() > 0,
            rx.grid(
                rx.foreach(s.visible, product_card),
                columns=rx.breakpoints(initial="2", md="3", lg="4"),
                spacing="4",
                class_name="stagger",
            ),
            empty_state("search-x", T("nothing"), T("nothing_sub")),
        ),
        title=T("title_shop"),
        subtitle=T("shop_sub"),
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
            rx.box(product_image(line.image_url, line.name), class_name="thumb cart-thumb"),
            href=f"/product/{line.id}",
        ),
        rx.box(
            rx.link(
                rx.text(line.name, size="2", weight="medium"),
                href=f"/product/{line.id}",
                underline="none",
                color="inherit",
            ),
            rx.text(line.price_label, size="2", color=MUTED, class_name="cart-info-price"),
            class_name="cart-info",
        ),
        rx.box(rx.text(line.price_label, size="2"), class_name="cart-unit"),
        rx.box(
            qty_stepper(
                line.qty, ShopState.change_qty(line.id, -1), ShopState.change_qty(line.id, 1)
            ),
            class_name="cart-qty",
        ),
        rx.box(
            rx.text(line.subtotal_label, size="2", weight="bold", class_name="cart-total"),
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


def summary_row(label: str, value) -> rx.Component:
    return rx.hstack(
        rx.text(label, size="2", color=MUTED),
        rx.spacer(),
        rx.text(value, size="2"),
        width="100%",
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
                        T("Total") + " (" + s.cart_count.to_string() + " " + T("items") + ")",
                        size="1",
                        color=MUTED,
                    ),
                    rx.text(s.cart_total, size="5", weight="bold", class_name="bar-total"),
                    class_name="bar-sum",
                ),
                rx.cond(
                    s.nothing_selected,
                    rx.button(T("checkout"), size="3", disabled=True, class_name="bar-go"),
                    rx.link(
                        rx.button(T("checkout"), size="3", color_scheme="green", class_name="bar-go"),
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
                                s.cart_shipping + "  ·  " + T("eta_in") + " " + s.cart_eta,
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
            rx.box(product_image(line.image_url, line.name), class_name="thumb order-thumb"),
            rx.vstack(
                rx.text(line.name, size="2", weight="medium"),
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
            rx.text(T("Order") + " " + order.code + " · " + order.created, size="1", color=MUTED),
            rx.spacer(),
            rx.hstack(
                rx.text(T("order_total") + " (" + order.units.to_string() + "):", size="2", color=MUTED),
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
                    T("Only confirm once you have received every item in good condition."),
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
                rx.button(T("view_details"), size="2", variant="soft", color_scheme="gray"),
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
        rx.segmented_control.root(
            rx.segmented_control.item(T("tab_all"), value="all"),
            rx.segmented_control.item(T("tab_pay"), value="to_pay"),
            rx.segmented_control.item(T("tab_ship"), value="pending"),
            rx.segmented_control.item(T("tab_receive"), value="shipped"),
            rx.segmented_control.item(T("tab_done"), value="completed"),
            rx.segmented_control.item(T("tab_cancel"), value="cancelled"),
            value=s.order_tab,
            on_change=s.set_order_tab,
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


def _field(label: str, name: str, value, badge=None, **props) -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.text(T(label), size="2", weight="medium"), badge or rx.fragment(), align="center", spacing="2"),
        rx.input(name=name, default_value=value, width="100%", **props),
        spacing="1",
        align="stretch",
        width="100%",
    )


def _password_field(label: str, name: str) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        password_input(name, ""),
        spacing="1",
        align="stretch",
        width="100%",
    )


def _picture_card() -> rx.Component:
    s = ProfileState
    return card(
        rx.hstack(
            rx.box(user_avatar("7"), class_name="avatar-xl"),
            rx.vstack(
                rx.text(T("Profile picture"), weight="medium"),
                rx.text(
                    T("JPG, PNG, GIF or WEBP up to 4 MB. We crop it to a square."), size="2", color=MUTED
                ),
                rx.hstack(
                    rx.upload.root(
                        rx.button(
                            rx.icon("upload", size=14), T("Choose photo"), size="2", variant="soft"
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
                    spacing="3",
                    align="center",
                ),
                spacing="2",
                align="start",
            ),
            spacing="5",
            align="center",
            wrap="wrap",
        ),
    )


def _details_card() -> rx.Component:
    s = ProfileState
    p = s.profile
    return card(
        rx.form(
            rx.vstack(
                rx.heading(T("personal"), size="4"),
                _field("Full name", "full_name", p.full_name),
                rx.grid(
                    rx.vstack(
                        _field(
                            "Email",
                            "email",
                            p.email,
                            badge=rx.cond(
                                AuthState.email_verified,
                                rx.box(rx.icon("badge-check", size=17, color="#0f9d58"), title=T("Email verified"), aria_label=T("Email verified")),
                                rx.fragment(),
                            ),
                            type="email",
                        ),
                        rx.cond(
                            AuthState.email_verified,
                            rx.fragment(),
                            rx.link(T("Verify this email (optional)"), href="/verify-email", size="1"),
                        ),
                        spacing="1",
                        align="stretch",
                        width="100%",
                    ),
                    _field("Contact number", "phone", p.phone, input_mode="tel"),
                    columns=rx.breakpoints(initial="1", md="2"),
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text(T("Gender"), size="2", weight="medium"),
                        rx.select(
                            s.genders,
                            name="gender",
                            default_value=p.gender,
                            placeholder=T("Select gender"),
                            width="100%",
                         position="popper"),
                        spacing="1",
                        align="stretch",
                        width="100%",
                    ),
                    _field("Date of birth", "birthdate", p.birthdate, type="date"),
                    columns=rx.breakpoints(initial="1", md="2"),
                    spacing="3",
                    width="100%",
                ),
                rx.heading(T("delivery_addr"), size="4", margin_top="0.5rem"),
                _field("Street address, Barangay", "address", p.address),
                rx.grid(
                    _field("City / municipality", "city", p.city),
                    _field("Province", "province", p.province),
                    _field("Postal code", "postal_code", p.postal_code, max_length=4),
                    columns=rx.breakpoints(initial="1", md="3"),
                    spacing="3",
                    width="100%",
                ),
                rx.cond(
                    s.form_error != "",
                    rx.callout(
                        s.form_error, icon="triangle-alert", color_scheme="red", width="100%"
                    ),
                ),
                rx.button(T("save"), type="submit", size="3"),
                spacing="4",
                align="start",
                width="100%",
            ),
            on_submit=s.save,
        ),
    )


def _security_card() -> rx.Component:
    s = ProfileState
    return card(
        rx.form(
            rx.vstack(
                rx.heading(T("password"), size="4"),
                rx.text(
                    T("Changing your password signs you out on your other devices."),
                    size="2",
                    color=MUTED,
                ),
                _password_field(T("Current password"), "current"),
                rx.grid(
                    _password_field(T("New password (8+ characters)"), "new"),
                    _password_field(T("Confirm new password"), "confirm"),
                    columns=rx.breakpoints(initial="1", md="2"),
                    spacing="3",
                    width="100%",
                ),
                rx.cond(
                    s.password_error != "",
                    rx.callout(
                        s.password_error, icon="triangle-alert", color_scheme="red", width="100%"
                    ),
                ),
                rx.button(T("update_pw"), type="submit", size="3", variant="soft"),
                spacing="3",
                align="start",
                width="100%",
            ),
            on_submit=s.change_password,
            reset_on_submit=True,
        ),
    )


def profile_page() -> rx.Component:
    s = ProfileState
    return shell(
        rx.vstack(
            _picture_card(),
            _details_card(),
            _security_card(),
            spacing="4",
            align="stretch",
            width="100%",
            max_width="46rem",
            class_name="stagger",
        ),
        title=T("title_profile"),
        subtitle=T("profile_sub"),
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.tick,
    )
