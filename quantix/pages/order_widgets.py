import reflex as rx

from ..theme import AMBER, STAR_OFF, RED

from ..components import MUTED, card, confirm_dialog, product_image, dialog_title
from ..i18n import T, pn
from ..schemas import OrderLine, TrackingEvent
from ..states.orders import OrderDetailState

STEP_ICONS = ("receipt", "banknote", "truck", "package-check", "star")


def steps_bar(order) -> rx.Component:
    def step(index: int, icon: str) -> rx.Component:
        s = order.steps[index]
        return rx.box(
            rx.box(rx.icon(icon, size=20), class_name="step-dot"),
            rx.text(s.label, size="2", weight="medium"),
            rx.text(s.when, size="1", color=MUTED),
            class_name=rx.cond(
                s.done, "step done", rx.cond(s.current, "step current", "step")
            ),
        )

    return rx.cond(
        order.steps.length() == 5,
        rx.box(
            *[step(i, icon) for i, icon in enumerate(STEP_ICONS)], class_name="steps"
        ),
        rx.fragment(),
    )


def tracking_item(event: TrackingEvent) -> rx.Component:
    return rx.box(
        rx.text(event.title, weight="medium", size="2"),
        rx.text(event.detail, size="2", color=MUTED),
        rx.text(event.when, size="1", color=MUTED),
        class_name=rx.cond(event.latest, "track-item latest", "track-item"),
    )


def tracking_card(order) -> rx.Component:
    return card(
        rx.hstack(
            rx.heading(T("Shipment tracking"), size="4"),
            rx.spacer(),
            rx.cond(
                order.courier != "",
                rx.vstack(
                    rx.text(order.courier, size="2", weight="medium"),
                    rx.text(order.tracking_no, size="1", color=MUTED),
                    spacing="0",
                    align="end",
                ),
                rx.fragment(),
            ),
            width="100%",
            margin_bottom="1rem",
        ),
        rx.cond(
            order.eta != "",
            rx.hstack(
                rx.icon("calendar-clock", size=16),
                rx.text(
                    T("Estimated delivery") + " " + order.eta, size="2", weight="medium"
                ),
                align="center",
                spacing="2",
                margin_bottom="1rem",
            ),
            rx.fragment(),
        ),
        rx.cond(
            order.tracking.length() > 0,
            rx.box(rx.foreach(order.tracking, tracking_item), class_name="track"),
            rx.text(
                T("The seller hasn't shipped this order yet."), color=MUTED, size="2"
            ),
        ),
    )


def address_card(order, title: str = "Delivery address") -> rx.Component:
    return card(
        rx.heading(T(title), size="4", margin_bottom="0.75rem"),
        rx.text(order.customer, weight="medium"),
        rx.text(order.phone, size="2", color=MUTED),
        rx.text(order.email, size="2", color=MUTED),
        rx.text(order.address, size="2", margin_top="0.5rem"),
    )


def line_row(line: OrderLine, reviewable) -> rx.Component:
    return rx.hstack(
        rx.link(
            rx.hstack(
                rx.box(
                    product_image(line.image_url, line.name),
                    class_name="thumb",
                    width="56px",
                    height="56px",
                ),
                rx.vstack(
                    rx.text(pn(line.name), size="2", weight="medium"),
                    rx.text(line.sku, size="1", color=MUTED),
                    rx.text(f"{line.unit_label} × {line.qty}", size="1", color=MUTED),
                    spacing="0",
                    align="start",
                ),
                align="center",
                spacing="3",
            ),
            href=f"/product/{line.product_id}",
            underline="none",
            color="inherit",
            class_name="order-line",
        ),
        rx.spacer(),
        rx.vstack(
            rx.text(line.total_label, size="2", weight="medium"),
            rx.cond(
                reviewable,
                rx.link(
                    rx.button(
                        rx.icon("star", size=12),
                        T("Review"),
                        size="1",
                        variant="soft",
                        color_scheme="gray",
                    ),
                    href=f"/product/{line.product_id}#reviews",
                ),
                rx.fragment(),
            ),
            spacing="2",
            align="end",
        ),
        align="center",
        width="100%",
        padding_y="0.6rem",
        border_bottom="1px solid var(--line)",
    )


def total_row(label: str, value, bold: bool = False) -> rx.Component:
    return rx.hstack(
        rx.text(
            label, size="2", color=MUTED, weight="regular" if not bold else "medium"
        ),
        rx.spacer(),
        rx.text(value, size="3" if bold else "2", weight="bold" if bold else "regular"),
        width="100%",
    )


def items_card(order, admin: bool = False) -> rx.Component:
    return card(
        rx.heading(T("Items"), size="4", margin_bottom="0.5rem"),
        rx.vstack(
            rx.foreach(
                order.lines,
                lambda line: line_row(
                    line, (order.status == "completed") & (not admin)
                ),
            ),
            spacing="0",
            width="100%",
            align="stretch",
        ),
        rx.vstack(
            total_row(T("Merchandise subtotal"), order.subtotal_label),
            total_row(T("Shipping fee"), order.shipping_label),
            rx.cond(
                order.voucher_code != "",
                total_row(
                    T("Voucher") + " " + order.voucher_code, order.discount_label
                ),
                rx.fragment(),
            ),
            total_row(T("Order total"), order.total_label, bold=True),
            total_row(T("Payment method"), order.payment_method),
            spacing="2",
            width="100%",
            margin_top="1rem",
        ),
    )


def cancel_dialog() -> rx.Component:
    s = OrderDetailState
    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("Cancel this order?")),
            rx.dialog.description(
                T("Items return to stock and the order can't be reopened."),
                size="2",
                color=MUTED,
            ),
            rx.vstack(
                rx.text(T("Reason"), size="2", weight="medium", margin_top="1rem"),
                rx.select(
                    s.reasons,
                    value=s.cancel_reason,
                    on_change=s.set_cancel_reason,
                    width="100%",
                    position="popper",
                ),
                rx.hstack(
                    rx.dialog.close(
                        rx.button(
                            T("Keep order"),
                            variant="soft",
                            color_scheme="gray",
                            type="button",
                        )
                    ),
                    rx.button(
                        T("Cancel order"), color_scheme="red", on_click=s.confirm_cancel
                    ),
                    justify="end",
                    width="100%",
                    margin_top="0.75rem",
                ),
                spacing="1",
                align="start",
            ),
            max_width="28rem",
        ),
        open=s.cancel_open,
        on_open_change=s.set_cancel_open,
    )


def rating_block(order) -> rx.Component:
    shown = rx.hstack(
        *[
            rx.icon(
                "star",
                size=22,
                fill=rx.cond(order.rating >= i, AMBER, "none"),
                color=rx.cond(order.rating >= i, AMBER, STAR_OFF),
            )
            for i in range(1, 6)
        ],
        spacing="1",
    )
    return rx.cond(
        order.can_rate,
        card(
            rx.flex(
                rx.vstack(
                    rx.heading(
                        rx.cond(
                            order.rating > 0, T("Your review"), T("Rate your order")
                        ),
                        size="4",
                    ),
                    rx.cond(
                        order.rating > 0,
                        shown,
                        rx.text(
                            T(
                                "Add stars, a comment and photos. It also appears on the product reviews."
                            ),
                            size="2",
                            color=MUTED,
                        ),
                    ),
                    spacing="2",
                    align="start",
                ),
                rx.spacer(),
                rx.link(
                    rx.button(
                        rx.icon("star", size=16),
                        rx.cond(order.rating > 0, T("Edit review"), T("Rate")),
                        size="3",
                        class_name="rate-btn",
                    ),
                    href="/rate/" + order.id.to_string(),
                ),
                align="center",
                wrap="wrap",
                gap="3",
            ),
        ),
        rx.fragment(),
    )


def actions(order, admin: bool) -> rx.Component:
    s = OrderDetailState
    buttons = [
        rx.cond(
            order.can_cancel,
            rx.button(
                rx.icon("x", size=16),
                T("Cancel order"),
                variant="soft",
                color_scheme="red",
                on_click=s.set_cancel_open(True),
            ),
            rx.fragment(),
        )
    ]
    if admin:
        buttons.insert(
            0,
            rx.cond(
                order.can_ship,
                confirm_dialog(
                    rx.button(rx.icon("truck", size=16), T("Ship out")),
                    T("Ship this order?"),
                    T(
                        "The customer is notified and courier tracking starts. This can't be undone."
                    ),
                    T("Yes, ship out"),
                    s.ship,
                ),
                rx.fragment(),
            ),
        )
    else:
        buttons.insert(
            0,
            rx.cond(
                order.can_receive,
                confirm_dialog(
                    rx.button(
                        rx.icon("package-check", size=16),
                        T("Confirm receipt"),
                        color_scheme="green",
                    ),
                    T("Confirm receipt?"),
                    T(
                        "Only confirm once you have received every item in good condition."
                    ),
                    T("Yes, I received it"),
                    s.receive,
                    "green",
                ),
                rx.fragment(),
            ),
        )
    note = rx.cond(
        (order.status == "shipped") | (order.status == "delivered"),
        rx.text(
            T("Orders can't be cancelled once the seller ships them."),
            size="1",
            color=MUTED,
        ),
        rx.fragment(),
    )
    return rx.vstack(
        rx.hstack(*buttons, spacing="3", wrap="wrap"), note, spacing="2", align="end"
    )


def order_detail_body(admin: bool) -> rx.Component:
    s = OrderDetailState
    order = s.order
    back = "/orders" if admin else "/my-orders"
    return rx.cond(
        s.found,
        rx.vstack(
            rx.link(
                rx.hstack(
                    rx.icon("arrow-left", size=16),
                    rx.text(T("Back to orders"), size="2"),
                    align="center",
                    spacing="2",
                ),
                href=back,
                underline="none",
                color=MUTED,
            ),
            card(
                rx.flex(
                    rx.vstack(
                        rx.text(T("Order ID"), size="1", class_name="lbl"),
                        rx.heading(order.code, size="6", letter_spacing="-0.03em"),
                        rx.text(
                            T("Placed") + " " + order.created, size="2", color=MUTED
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.vstack(
                        rx.match(
                            order.status,
                            (
                                "pending",
                                rx.badge(T("To ship"), color_scheme="amber", size="2"),
                            ),
                            (
                                "shipped",
                                rx.badge(T("Shipped"), color_scheme="blue", size="2"),
                            ),
                            (
                                "delivered",
                                rx.badge(
                                    T("Delivered"), color_scheme="green", size="2"
                                ),
                            ),
                            (
                                "completed",
                                rx.badge(
                                    T("Completed"),
                                    color_scheme="gray",
                                    high_contrast=True,
                                    size="2",
                                ),
                            ),
                            rx.badge(T("Cancelled"), color_scheme="gray", size="2"),
                        ),
                        actions(order, admin),
                        align="end",
                        spacing="3",
                    ),
                    wrap="wrap",
                    gap="4",
                    align="start",
                ),
            ),
            rx.cond(
                order.status == "cancelled",
                card(
                    rx.hstack(
                        rx.icon("circle-x", size=20, color=RED),
                        rx.vstack(
                            rx.text(T("This order was cancelled"), weight="medium"),
                            rx.text(
                                T("Reason:") + " " + order.cancel_reason,
                                size="2",
                                color=MUTED,
                            ),
                            spacing="0",
                            align="start",
                        ),
                        align="center",
                    )
                ),
                card(steps_bar(order)),
            ),
            rating_block(order) if not admin else rx.fragment(),
            rx.grid(
                rx.vstack(
                    tracking_card(order),
                    address_card(
                        order, "Customer and delivery" if admin else "Delivery address"
                    ),
                    spacing="4",
                    align="stretch",
                ),
                items_card(order, admin),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                width="100%",
            ),
            cancel_dialog(),
            spacing="4",
            align="stretch",
            width="100%",
            class_name="stagger",
        ),
        card(rx.center(rx.text(T("Order not found."), color=MUTED), padding="2rem")),
    )
