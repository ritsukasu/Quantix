"""Voucher picker used by the cart (Shopee-style dialog) and the checkout (collapsed dropdown)."""

import reflex as rx

from ..theme import GREEN_D

from ..components import MUTED, dialog_title
from ..i18n import T
from ..states.shop import ShopState


def _pick_tile(v) -> rx.Component:
    s = ShopState
    chosen = s.voucher_draft == v.code
    return rx.box(
        rx.box(rx.icon("ticket-percent", size=22), class_name="vt-art"),
        rx.vstack(
            rx.text(v.title, size="2", weight="medium"),
            rx.text(v.detail, size="1", color=MUTED),
            rx.cond(
                v.eligible,
                rx.fragment(),
                rx.text(v.reason, size="1", class_name="vt-warn"),
            ),
            spacing="1",
            align="start",
            class_name="vt-copy",
        ),
        rx.cond(
            v.eligible,
            rx.box(
                rx.cond(chosen, rx.icon("check", size=14), rx.fragment()),
                class_name=rx.cond(chosen, "vt-radio on", "vt-radio"),
            ),
            rx.fragment(),
        ),
        rx.text(v.left_label, size="1", class_name="vt-count"),
        class_name=rx.cond(chosen, "vt chosen", rx.cond(v.eligible, "vt", "vt off")),
        on_click=rx.cond(v.eligible, s.draft_voucher(v.code), rx.noop()),
        role="radio",
    )


def voucher_dialog() -> rx.Component:
    s = ShopState
    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("Select Quantix voucher")),
            rx.dialog.description(T("v_hint"), size="1", color=MUTED),
            rx.hstack(
                rx.input(
                    placeholder=T("Quantix voucher code"),
                    value=s.voucher_code,
                    on_change=s.set_voucher_code,
                    on_key_down=lambda k: rx.cond(
                        k == "Enter", s.apply_voucher_code(), rx.noop()
                    ),
                    class_name="vt-input",
                    flex="1",
                ),
                rx.button(
                    T("Apply"),
                    on_click=s.apply_voucher_code,
                    disabled=s.voucher_code == "",
                    variant="soft",
                    color_scheme="gray",
                ),
                class_name="vt-add",
                spacing="2",
            ),
            rx.cond(
                s.voucher_error != "",
                rx.text(
                    s.voucher_error, size="1", class_name="vt-warn", margin_top="0.4rem"
                ),
                rx.fragment(),
            ),
            rx.box(rx.foreach(s.vouchers, _pick_tile), class_name="vt-list"),
            rx.hstack(
                rx.dialog.close(
                    rx.button(T("Back"), variant="soft", color_scheme="gray", size="3")
                ),
                rx.button(
                    T("OK"), on_click=s.confirm_vouchers, size="3", color_scheme="green"
                ),
                justify="end",
                spacing="3",
                margin_top="1rem",
            ),
            max_width="30rem",
            class_name="vt-dialog",
        ),
        open=s.voucher_open,
        on_open_change=s.set_voucher_open,
    )


def voucher_select_row() -> rx.Component:
    """Cart row: shows the chosen voucher and opens the picker."""
    s = ShopState
    return rx.hstack(
        rx.icon("ticket-percent", size=18, color=GREEN_D),
        rx.text(T("Quantix Voucher"), size="2", weight="medium"),
        rx.spacer(),
        rx.cond(
            s.has_voucher,
            rx.text(
                s.voucher + "  " + s.cart_discount,
                size="2",
                color=GREEN_D,
                weight="medium",
            ),
            rx.fragment(),
        ),
        rx.button(
            rx.cond(s.has_voucher, T("Change"), T("Select voucher")),
            variant="ghost",
            size="2",
            color_scheme="green",
            on_click=s.open_vouchers,
        ),
        align="center",
        spacing="3",
        padding="0.9rem 1rem",
        border_top="1px solid var(--line)",
    )


def _checkout_tile(v) -> rx.Component:
    s = ShopState
    chosen = (s.voucher == v.code) & s.has_voucher
    return rx.box(
        rx.vstack(
            rx.text(v.title, size="2", weight="medium"),
            rx.hstack(
                rx.text(v.code, size="1", class_name="voucher-code"),
                rx.text(v.left_label, size="1", class_name="vt-count inline"),
                spacing="2",
                align="center",
            ),
            rx.text(v.detail, size="1", color=MUTED),
            rx.cond(
                v.eligible,
                rx.fragment(),
                rx.text(v.reason, size="1", class_name="vt-warn"),
            ),
            spacing="1",
            align="start",
        ),
        rx.spacer(),
        rx.vstack(
            rx.cond(
                v.eligible,
                rx.text(v.saving_label, size="3", weight="bold"),
                rx.fragment(),
            ),
            rx.button(
                rx.cond(chosen, T("v_applied"), T("v_use")),
                size="1",
                radius="medium",
                variant=rx.cond(chosen, "solid", "soft"),
                color_scheme=rx.cond(chosen, "green", "gray"),
                disabled=~v.eligible,
                on_click=s.pick_voucher(v.code),
            ),
            align="end",
            spacing="2",
        ),
        class_name=rx.cond(
            chosen, "voucher chosen", rx.cond(v.eligible, "voucher", "voucher off")
        ),
    )


def voucher_dropdown() -> rx.Component:
    """Checkout: one collapsed row; the list opens below it so payment methods stay in view."""
    s = ShopState
    return rx.box(
        rx.box(
            rx.icon("ticket-percent", size=18),
            rx.text(T("v_title"), weight="medium"),
            rx.spacer(),
            rx.cond(
                s.has_voucher,
                rx.text(
                    s.voucher + "  " + s.cart_discount,
                    size="2",
                    color=GREEN_D,
                    weight="medium",
                ),
                rx.text(T("Select voucher"), size="2", color=MUTED),
            ),
            rx.icon(
                "chevron-down",
                size=18,
                class_name=rx.cond(s.voucher_panel, "chev open", "chev"),
            ),
            on_click=s.toggle_voucher_panel,
            role="button",
            class_name="drop-head",
        ),
        rx.box(
            rx.box(
                rx.text(T("v_hint"), size="1", color=MUTED, margin_bottom="0.6rem"),
                rx.vstack(
                    rx.foreach(s.vouchers, _checkout_tile),
                    spacing="2",
                    align="stretch",
                    width="100%",
                ),
                class_name="drop-inner",
            ),
            class_name=rx.cond(s.voucher_panel, "drop-body open", "drop-body"),
        ),
        class_name="card drop",
    )
