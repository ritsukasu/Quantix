import reflex as rx

from ..components import (
    dialog_title,
    MUTED,
    card,
    empty_state,
    pill,
    product_image,
    shell,
    skeleton_dashboard,
)
from ..i18n import T, pn
from ..schemas import SaleView, VoucherAdminView
from ..states.promotions import PromotionsState

S = PromotionsState


def _label(text, control) -> rx.Component:
    return rx.vstack(
        rx.text(text, size="2", weight="medium"),
        control,
        spacing="2",
        align="stretch",
        width="100%",
    )


def _sale_row(sale: SaleView) -> rx.Component:
    return rx.hstack(
        rx.box(product_image(sale.image_url, sale.name), class_name="thumb"),
        rx.vstack(
            rx.text(pn(sale.name), size="2", weight="medium", class_name="clamp-1"),
            rx.flex(
                rx.text(sale.now_label, size="2", weight="bold"),
                rx.text(
                    sale.was_label,
                    size="1",
                    color=MUTED,
                    text_decoration="line-through",
                ),
                wrap="wrap",
                align="baseline",
                column_gap="0.5rem",
            ),
            spacing="0",
            align="start",
            min_width="0",
            flex="1",
        ),
        pill(sale.percent_label, "red"),
        rx.button(
            T("End"),
            size="2",
            variant="soft",
            color_scheme="gray",
            on_click=S.end_sale(sale.id),
        ),
        align="center",
        spacing="3",
        width="100%",
        padding_y="0.5rem",
        border_bottom="1px solid var(--line)",
    )


def _sale_card() -> rx.Component:
    return card(
        rx.heading(T("Run a sale"), size="4"),
        rx.text(
            T(
                "Prices drop everywhere at once. Ending a sale puts the original price back."
            ),
            size="2",
            color=MUTED,
            margin_bottom="1rem",
        ),
        rx.vstack(
            _label(
                T("Apply to"),
                rx.select(
                    ["All products", "One category", "One product"],
                    value=S.scope,
                    on_change=S.set_scope,
                    width="100%",
                    position="popper",
                ),
            ),
            rx.match(
                S.scope,
                (
                    "One category",
                    _label(
                        T("Category"),
                        rx.select(
                            S.categories,
                            value=S.category,
                            on_change=S.set_category,
                            width="100%",
                            position="popper",
                        ),
                    ),
                ),
                (
                    "One product",
                    _label(
                        T("Product"),
                        rx.select(
                            S.product_names,
                            value=S.product,
                            on_change=S.set_product,
                            width="100%",
                            position="popper",
                        ),
                    ),
                ),
                rx.fragment(),
            ),
            _label(
                T("Discount (%)"),
                rx.input(
                    value=S.percent,
                    on_change=S.set_percent,
                    input_mode="numeric",
                    width="100%",
                ),
            ),
            rx.cond(
                S.sale_error != "",
                rx.callout(
                    S.sale_error,
                    icon="triangle-alert",
                    color_scheme="red",
                    width="100%",
                ),
            ),
            rx.button(
                rx.icon("badge-percent", size=16),
                T("Start sale"),
                on_click=S.start_sale,
                size="3",
            ),
            spacing="3",
            align="stretch",
        ),
    )


def _active_card() -> rx.Component:
    return card(
        rx.hstack(
            rx.heading(T("Running now"), size="4"),
            rx.spacer(),
            rx.cond(
                S.sales.length() > 0,
                rx.button(
                    T("End all sales"),
                    size="1",
                    variant="soft",
                    color_scheme="red",
                    on_click=S.end_all,
                ),
                rx.fragment(),
            ),
            align="center",
            width="100%",
            margin_bottom="0.5rem",
        ),
        rx.cond(
            S.sales.length() > 0,
            rx.box(
                rx.foreach(S.sales, _sale_row),
                max_height="22rem",
                overflow_y="auto",
                class_name="sale-list",
            ),
            empty_state(
                "badge-percent", T("No sales running"), T("Start one on the left.")
            ),
        ),
    )


def _voucher_row(v: VoucherAdminView) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.hstack(
                rx.text(v.code, size="2", weight="bold"),
                rx.cond(
                    v.active,
                    pill(T("Active"), "green", small=True),
                    pill(T("Paused"), "gray", small=True),
                ),
                spacing="2",
                align="center",
            ),
            rx.text(v.detail, size="1", color=MUTED, class_name="vrow-detail"),
            rx.text(v.limits_label, size="1", color=MUTED, class_name="vrow-detail"),
            spacing="0",
            align="start",
            min_width="0",
        ),
        rx.spacer(),
        rx.button(
            rx.icon("sliders-horizontal", size=14),
            T("Limits"),
            size="1",
            variant="soft",
            color_scheme="gray",
            on_click=S.open_limits(v.id),
        ),
        rx.el.button(
            rx.box(class_name="vsw-knob"),
            type="button",
            role="switch",
            aria_checked=v.active,
            aria_label=T("Active"),
            on_click=S.toggle_voucher(v.id),
            class_name=rx.cond(v.active, "vsw on", "vsw"),
        ),
        rx.icon_button(
            rx.icon("trash-2", size=14),
            size="1",
            variant="ghost",
            color_scheme="red",
            aria_label=T("Remove"),
            class_name="promo-remove",
            on_click=S.delete_voucher(v.id),
        ),
        align="center",
        spacing="3",
        width="100%",
        padding_y="0.6rem",
        border_bottom="1px solid var(--line)",
    )


def _limit_field(label, hint, field) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        field,
        rx.text(hint, size="1", color=MUTED),
        spacing="2",
        align="stretch",
        min_width="0",
    )


def _limits_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("Voucher limits")),
            rx.dialog.description(
                T(
                    "Each customer can use a voucher this many times. The total caps it for everyone."
                ),
                size="2",
                color=MUTED,
                margin_top="0.5rem",
            ),
            rx.form(
                rx.grid(
                    _limit_field(
                        T("Uses per customer"),
                        T("Times one customer can use it"),
                        rx.input(
                            name="per_user",
                            value=S.limit_per,
                            on_change=S.set_limit_per,
                            input_mode="numeric",
                            size="3",
                        ),
                    ),
                    _limit_field(
                        T("Total available"),
                        T("0 = unlimited"),
                        rx.input(
                            name="quota",
                            value=S.limit_quota,
                            on_change=S.set_limit_quota,
                            input_mode="numeric",
                            size="3",
                        ),
                    ),
                    columns="2",
                    spacing="4",
                    width="100%",
                    margin_top="1.25rem",
                ),
                rx.button(
                    T("Save limits"), type="submit", size="3", margin_top="1.25rem"
                ),
                on_submit=S.save_limits,
            ),
            rx.divider(margin_y="1.5rem"),
            rx.text(T("Give one customer extra uses"), size="2", weight="medium"),
            rx.form(
                rx.grid(
                    rx.input(
                        name="username",
                        placeholder=T("Customer username"),
                        size="3",
                        class_name="give-user",
                    ),
                    rx.input(
                        name="extra",
                        placeholder=T("Extra uses"),
                        input_mode="numeric",
                        size="3",
                    ),
                    rx.button(
                        T("Give"),
                        type="submit",
                        variant="soft",
                        color_scheme="gray",
                        size="3",
                    ),
                    columns=rx.breakpoints(initial="1", sm="1fr 7rem auto"),
                    spacing="3",
                    width="100%",
                    margin_top="0.75rem",
                    class_name="give-grid",
                ),
                on_submit=S.grant_uses,
                reset_on_submit=True,
            ),
            rx.cond(
                S.limit_error != "",
                rx.callout(
                    S.limit_error,
                    icon="triangle-alert",
                    color_scheme="red",
                    margin_top="1rem",
                ),
            ),
            max_width="30rem",
            padding="1.5rem",
        ),
        open=S.limit_id > 0,
        on_open_change=S.close_limits,
    )


def _voucher_card() -> rx.Component:
    return card(
        rx.heading(T("Vouchers"), size="4"),
        rx.text(
            T("Free for every customer. One per order."),
            size="2",
            color=MUTED,
            margin_bottom="0.75rem",
        ),
        rx.box(rx.foreach(S.vouchers, _voucher_row)),
        rx.box(
            rx.box(
                rx.icon("plus", size=16),
                rx.text(T("New voucher"), weight="medium"),
                rx.spacer(),
                rx.icon(
                    "chevron-down",
                    size=18,
                    class_name=rx.cond(S.v_form_open, "chev open", "chev"),
                ),
                on_click=S.toggle_v_form,
                role="button",
                class_name="drop-head flat",
            ),
            rx.box(
                rx.box(
                    rx.form(
                        rx.vstack(
                            rx.grid(
                                rx.input(
                                    name="code", placeholder=T("Code, like SAVE20")
                                ),
                                rx.input(
                                    name="title", placeholder=T("Name customers see")
                                ),
                                rx.select(
                                    ["fixed", "percent", "shipping"],
                                    value=S.v_kind,
                                    on_change=S.set_v_kind,
                                    position="popper",
                                ),
                                rx.input(
                                    name="value",
                                    placeholder=T("Amount or %"),
                                    input_mode="numeric",
                                ),
                                rx.input(
                                    name="min_spend",
                                    placeholder=T("Minimum spend"),
                                    input_mode="numeric",
                                ),
                                rx.input(
                                    name="cap",
                                    placeholder=T("Largest discount (optional)"),
                                    input_mode="numeric",
                                ),
                                rx.input(
                                    name="uses",
                                    placeholder=T("Uses per customer (default 1)"),
                                    input_mode="numeric",
                                ),
                                rx.input(
                                    name="quota",
                                    placeholder=T(
                                        "Total available (blank = unlimited)"
                                    ),
                                    input_mode="numeric",
                                ),
                                columns=rx.breakpoints(initial="1", sm="2"),
                                spacing="2",
                                width="100%",
                            ),
                            rx.cond(
                                S.v_error != "",
                                rx.callout(
                                    S.v_error,
                                    icon="triangle-alert",
                                    color_scheme="red",
                                    width="100%",
                                ),
                            ),
                            rx.button(
                                rx.icon("plus", size=16),
                                T("Create voucher"),
                                type="submit",
                                class_name="short-btn",
                            ),
                            spacing="3",
                            align="start",
                        ),
                        on_submit=S.add_voucher,
                        reset_on_submit=True,
                    ),
                    class_name="drop-inner",
                ),
                class_name=rx.cond(S.v_form_open, "drop-body open", "drop-body"),
            ),
            class_name="drop-inline",
        ),
    )


def promotions_page() -> rx.Component:
    return shell(
        rx.grid(
            _sale_card(),
            _active_card(),
            columns=rx.breakpoints(initial="1", lg="1fr 1.4fr"),
            spacing="4",
            align_items="start",
        ),
        rx.box(_voucher_card(), margin_top="1rem"),
        _limits_dialog(),
        title=T("Promotions"),
        admin=True,
        loaded=S.loaded,
        skeleton=skeleton_dashboard(),
        poll=S.tick,
    )
