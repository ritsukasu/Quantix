import reflex as rx

from ..theme import AMBER, GREEN_INK

from ..components import (
    dialog_title,
    MUTED,
    card,
    confirm_dialog,
    product_image,
    shell,
    skeleton_list,
)
from ..i18n import T, pn
from ..schemas import CartLine, PaymentOption
from ..states.checkout import CheckoutState
from ..states.orders import OrderDetailState
from ..states.shop import ShopState
from .voucher_ui import voucher_dropdown


def _address_form() -> rx.Component:
    s = CheckoutState

    def field(label: str, name: str, **props) -> rx.Component:
        return rx.vstack(
            rx.text(label, size="2", weight="medium"),
            rx.input(
                name=name,
                default_value=s.address_draft[name],
                width="100%",
                required=True,
                **props,
            ),
            spacing="1",
            width="100%",
        )

    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("Delivery address")),
            rx.dialog.description(
                T(
                    "Changes apply to this order only. Edit your profile to change the saved address."
                ),
                size="2",
                color=MUTED,
                margin_bottom="1rem",
            ),
            rx.form(
                rx.vstack(
                    field(T("Full name"), "full_name"),
                    field(T("Contact number"), "phone", input_mode="tel"),
                    field(T("Street address, Barangay"), "address"),
                    rx.grid(
                        field(T("City / municipality"), "city"),
                        field(T("Province"), "province"),
                        field(
                            T("Postal code"),
                            "postal_code",
                            max_length=4,
                            input_mode="numeric",
                        ),
                        columns=rx.breakpoints(initial="1", sm="3"),
                        spacing="3",
                        width="100%",
                    ),
                    rx.cond(
                        s.address_error != "",
                        rx.callout(
                            s.address_error,
                            icon="triangle-alert",
                            color_scheme="red",
                            width="100%",
                        ),
                    ),
                    rx.hstack(
                        rx.dialog.close(
                            rx.button(
                                T("Cancel"),
                                type="button",
                                variant="soft",
                                color_scheme="gray",
                            )
                        ),
                        rx.button(T("Use this address"), type="submit"),
                        justify="end",
                        width="100%",
                    ),
                    spacing="3",
                ),
                on_submit=s.save_address,
            ),
            max_width="34rem",
        ),
        open=s.address_open,
        on_open_change=s.set_address_open,
    )


def _section(
    icon: str,
    title: str,
    *children,
    action: rx.Component | None = None,
    klass: str = "",
) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon(icon, size=18),
            rx.text(title, weight="medium"),
            rx.spacer(),
            action or rx.fragment(),
            align="center",
            width="100%",
            margin_bottom="0.9rem",
        ),
        *children,
        class_name=f"card {klass}".strip(),
    )


def _address_card() -> rx.Component:
    s = CheckoutState
    return _section(
        "map-pin",
        T("delivery_addr"),
        rx.cond(
            s.address_ready,
            rx.vstack(
                rx.text(
                    f"{s.address['full_name']} · {s.address['phone']}",
                    weight="medium",
                    size="2",
                ),
                rx.text(s.address_summary, size="2", color=MUTED),
                spacing="1",
                align="start",
            ),
            rx.hstack(
                rx.icon("triangle-alert", size=16, color=AMBER),
                rx.text(T("Add a complete delivery address to continue."), size="2"),
                align="center",
            ),
        ),
        action=rx.button(
            rx.icon("pencil", size=14),
            T("Change"),
            size="1",
            variant="soft",
            color_scheme="gray",
            on_click=s.set_address_open(True),
        ),
        klass="addr-card",
    )


def _line(line: CartLine) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(product_image(line.image_url, line.name), class_name="thumb lg"),
            rx.text(pn(line.name), size="2", weight="medium"),
            spacing="3",
            align="center",
            min_width="0",
        ),
        rx.text(line.price_label, size="2", class_name="co-unit"),
        rx.text(line.qty, size="2", class_name="co-qty"),
        rx.text(line.subtotal_label, size="2", weight="medium", class_name="co-sub"),
        class_name="co-line",
    )


def _products_card() -> rx.Component:
    s, c = ShopState, CheckoutState
    return rx.box(
        rx.hstack(
            rx.icon("store", size=18),
            rx.text(T("Quantix Official Store"), weight="bold", size="2"),
            rx.badge(T("Official"), color_scheme="green", variant="soft", size="1"),
            align="center",
            spacing="2",
            padding="0.9rem 1.1rem",
            border_bottom="1px solid var(--line)",
        ),
        rx.box(
            rx.text(T("Products ordered"), size="2", color=MUTED),
            rx.text(T("Unit price"), size="2", color=MUTED, class_name="co-unit"),
            rx.text(T("Quantity"), size="2", color=MUTED, class_name="co-qty"),
            rx.text(T("Item subtotal"), size="2", color=MUTED, class_name="co-sub"),
            class_name="co-line co-head",
        ),
        rx.foreach(s.chosen_lines, _line),
        rx.box(
            rx.hstack(
                rx.text(T("Message for the seller"), size="2"),
                rx.input(
                    placeholder=T("Optional: leave a note about this order"),
                    value=c.note,
                    on_change=c.set_note,
                    width="100%",
                    max_width="26rem",
                ),
                align="center",
                spacing="3",
                width="100%",
                wrap="wrap",
            ),
            class_name="co-row",
        ),
        rx.box(
            rx.hstack(
                rx.icon("truck", size=18),
                rx.vstack(
                    rx.text(T("Standard delivery"), size="2", weight="medium"),
                    rx.text(T("eta_in") + " " + s.cart_eta, size="1", color=MUTED),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                rx.text(s.cart_shipping, size="2", weight="medium"),
                align="center",
                spacing="3",
                width="100%",
            ),
            class_name="co-row",
        ),
        rx.box(
            rx.hstack(
                rx.text(
                    T("Order total")
                    + " ("
                    + s.cart_count.to_string()
                    + " "
                    + T("items")
                    + ")",
                    size="2",
                ),
                rx.spacer(),
                rx.text(s.cart_total, size="4", weight="bold", color=GREEN_INK),
                align="center",
                width="100%",
            ),
            class_name="co-row",
        ),
        class_name="card co-card",
    )


def _payment_option(option: PaymentOption) -> rx.Component:
    selected = CheckoutState.payment == option.code
    return rx.box(
        rx.hstack(
            rx.cond(
                option.logo != "",
                rx.image(src=option.logo, alt=option.label, class_name="pay-logo"),
                rx.match(
                    option.code,
                    ("gcash", rx.box("GCash", class_name="pay-tile t-gcash")),
                    ("maya", rx.box("maya", class_name="pay-tile t-maya")),
                    (
                        "card",
                        rx.box(
                            rx.icon("credit-card", size=20),
                            class_name="pay-tile t-card",
                        ),
                    ),
                    (
                        "bank",
                        rx.box(
                            rx.icon("landmark", size=20), class_name="pay-tile t-bank"
                        ),
                    ),
                    rx.box(rx.icon("banknote", size=20), class_name="pay-tile t-cod"),
                ),
            ),
            rx.vstack(
                rx.text(option.label, size="2", weight="medium"),
                rx.text(option.hint, size="1", color=MUTED),
                spacing="0",
                align="start",
            ),
            rx.spacer(),
            rx.box(class_name=rx.cond(selected, "radio-dot on", "radio-dot")),
            align="center",
            spacing="3",
            width="100%",
        ),
        class_name=rx.cond(selected, "pay-option selected", "pay-option"),
        on_click=CheckoutState.set_payment(option.code),
        role="radio",
        aria_checked=selected,
        tab_index=0,
    )


def _row(label: str, value) -> rx.Component:
    return rx.hstack(
        rx.text(label, size="2", class_name="lbl"),
        rx.spacer(),
        rx.text(value, size="2"),
        width="100%",
    )


def _summary() -> rx.Component:
    c, s = CheckoutState, ShopState
    return card(
        rx.hstack(
            rx.spacer(),
            rx.vstack(
                _row(T("Merchandise subtotal"), s.cart_subtotal),
                _row(T("Shipping fee"), s.cart_shipping),
                rx.cond(
                    s.has_voucher,
                    _row(T("v_row") + " " + s.voucher, s.cart_discount),
                    rx.fragment(),
                ),
                rx.hstack(
                    rx.text(T("Total payment"), size="2", color=MUTED),
                    rx.spacer(),
                    rx.heading(s.cart_total, size="7", color=GREEN_INK),
                    align="center",
                    width="100%",
                ),
                spacing="2",
                align="stretch",
                width="100%",
                max_width="22rem",
            ),
            width="100%",
        ),
        rx.divider(margin_y="1rem"),
        rx.flex(
            rx.text(
                T(
                    "You agree to Quantix's terms when you order. Cancel any time before it ships."
                ),
                size="1",
                color=MUTED,
                class_name="terms-note",
            ),
            rx.spacer(),
            confirm_dialog(
                rx.button(
                    rx.icon("check", size=18),
                    T("co_place"),
                    size="3",
                    color_scheme="green",
                    loading=c.placing,
                    disabled=~c.address_ready | (s.cart_count == 0),
                    class_name="place-btn",
                ),
                T("Place this order?"),
                T(
                    "You can still cancel it while it is waiting for payment or shipment."
                ),
                T("Yes, place order"),
                c.place_order,
                "green",
            ),
            align="center",
            gap="4",
            wrap="wrap",
        ),
    )


def checkout_page() -> rx.Component:
    s = ShopState
    c = CheckoutState
    return shell(
        rx.cond(
            s.chosen_lines.length() > 0,
            rx.vstack(
                _address_card(),
                _products_card(),
                voucher_dropdown(),
                _section(
                    "wallet",
                    T("co_payment"),
                    rx.vstack(
                        rx.foreach(c.payment_options, _payment_option),
                        spacing="2",
                        align="stretch",
                        width="100%",
                    ),
                ),
                _summary(),
                spacing="3",
                align="stretch",
                width="100%",
                max_width="64rem",
            ),
            card(
                rx.center(
                    rx.vstack(
                        rx.text(T("Your cart is empty"), weight="medium"),
                        rx.link(
                            rx.button(T("Go to the shop"), variant="soft"), href="/shop"
                        ),
                        align="center",
                    ),
                    padding="2.5rem",
                )
            ),
        ),
        _address_form(),
        title=T("title_checkout"),
        subtitle=T("co_sub"),
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.watch_orders,
    )


def _pay_dialog() -> rx.Component:
    s = OrderDetailState
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(T("Confirm payment")),
            rx.alert_dialog.description(
                T("This is a demo. No real money moves; the order is marked as paid."),
                size="2",
                color=MUTED,
            ),
            rx.hstack(
                rx.alert_dialog.cancel(
                    rx.button(T("Not now"), variant="soft", color_scheme="gray")
                ),
                rx.alert_dialog.action(
                    rx.button(
                        T("Pay") + " " + s.order.total_label,
                        on_click=s.pay,
                        color_scheme="green",
                    )
                ),
                justify="end",
                margin_top="1.25rem",
            ),
            max_width="26rem",
        ),
        open=s.pay_open,
        on_open_change=s.set_pay_open,
    )


def _result(kind: str, icon: str, title: str, body) -> rx.Component:
    return rx.vstack(
        rx.box(rx.icon(icon, size=34), class_name=f"result-icon {kind}"),
        rx.heading(title, size="7", letter_spacing="-0.04em", text_align="center"),
        rx.text(body, color=MUTED, text_align="center", max_width="44rem"),
        align="center",
        spacing="3",
    )


def _facts(order) -> rx.Component:
    return rx.vstack(
        _row(T("Order ID"), order.code),
        _row(T("Payment method"), order.payment_method),
        _row(T("Total"), order.total_label),
        rx.cond(
            order.payment_ref != "",
            _row(T("Reference no."), order.payment_ref),
            rx.fragment(),
        ),
        rx.cond(order.pay_by != "", _row(T("Pay before"), order.pay_by), rx.fragment()),
        spacing="2",
        width="100%",
        padding="1rem 1.1rem",
        border="1px solid var(--line)",
        border_radius="14px",
    )


def order_placed_page() -> rx.Component:
    s = OrderDetailState
    order = s.order
    return shell(
        rx.cond(
            s.found,
            rx.vstack(
                rx.cond(
                    order.status == "to_pay",
                    _result(
                        "wait",
                        "clock",
                        T("Pending Payment"),
                        T("co_reserved"),
                    ),
                    rx.cond(
                        order.status == "cancelled",
                        _result(
                            "wait",
                            "circle-x",
                            T("Order cancelled"),
                            order.cancel_reason,
                        ),
                        _result(
                            "ok",
                            "circle-check",
                            T("Order Approved"),
                            T("Thank you! The seller is now preparing your parcel."),
                        ),
                    ),
                ),
                _facts(order),
                rx.cond(
                    order.can_pay,
                    rx.vstack(
                        rx.text(
                            T(
                                "Open your payment app, use the reference number above, then confirm below."
                            ),
                            size="2",
                            color=MUTED,
                            text_align="center",
                        ),
                        rx.button(
                            rx.icon("badge-check", size=18),
                            T("I have paid · Pay now (demo)"),
                            size="3",
                            color_scheme="green",
                            width="100%",
                            on_click=s.set_pay_open(True),
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                rx.hstack(
                    rx.link(
                        rx.button(
                            T("Continue shopping"), variant="soft", color_scheme="gray"
                        ),
                        href="/shop",
                    ),
                    rx.link(rx.button(T("View my purchases")), href="/my-orders"),
                    spacing="3",
                    wrap="wrap",
                    justify="center",
                ),
                _pay_dialog(),
                align="center",
                spacing="5",
                width="100%",
                max_width="34rem",
                margin="0 auto",
                class_name="stagger",
            ),
            card(
                rx.center(rx.text(T("Order not found."), color=MUTED), padding="2rem")
            ),
        ),
        title=T("Order placed"),
        subtitle="",
        loaded=s.loaded,
        skeleton=skeleton_list(2),
        poll=s.tick,
    )
