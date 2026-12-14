import reflex as rx

from ..components import (
    dialog_title,
    MUTED,
    card,
    confirm_dialog,
    empty_state,
    pill,
    product_image,
    shell,
    skeleton_dashboard,
    stock_badge,
    thumb,
)
from ..i18n import T, pn
from ..schemas import PurchaseView, SupplierView
from ..states.purchasing import PurchasingState


def po_badge(status) -> rx.Component:
    return rx.match(
        status,
        ("open", pill(T("Open"), "blue")),
        ("received", pill(T("Received"), "green")),
        pill(T("Cancelled"), "gray"),
    )


def supplier_card(s: SupplierView) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(s.name, weight="bold", size="2", class_name="clamp-2"),
                rx.text(s.email, size="1", color=MUTED, class_name="clamp-1"),
                spacing="0",
                align="start",
                min_width="0",
                flex="1",
            ),
            align="center",
            spacing="3",
            width="100%",
        ),
        rx.hstack(
            rx.foreach(
                s.categories,
                lambda c: rx.badge(c, variant="soft", color_scheme="gray", size="1"),
            ),
            wrap="wrap",
            spacing="1",
            margin_top="0.75rem",
        ),
        rx.hstack(
            rx.icon("clock", size=14, color=MUTED),
            rx.text(T("Lead time"), size="1", color=MUTED),
            rx.spacer(),
            rx.text(
                s.lead_days.to_string() + " " + T("days"), size="1", weight="medium"
            ),
            align="center",
            spacing="2",
            width="100%",
            margin_top="0.9rem",
            padding_top="0.7rem",
            border_top="1px solid var(--line)",
        ),
        class_name="card hover-lift spot supplier-card",
    )


def po_card(po: PurchaseView) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                product_image(po.image_url, po.product), class_name="thumb po-thumb"
            ),
            rx.vstack(
                rx.hstack(
                    rx.text(
                        f"PO-{po.id}", size="1", weight="medium", class_name="nowrap"
                    ),
                    po_badge(po.status),
                    align="center",
                    spacing="2",
                ),
                rx.text(
                    pn(po.product), size="2", weight="medium", class_name="clamp-2"
                ),
                rx.text(po.supplier, size="1", color=MUTED, class_name="clamp-1"),
                spacing="1",
                align="start",
                min_width="0",
            ),
            spacing="3",
            align="center",
            min_width="0",
            class_name="po-main",
        ),
        rx.box(
            rx.vstack(
                rx.text(T("Quantity"), size="1", color=MUTED),
                rx.text(
                    po.qty.to_string() + " " + T("units"), size="2", weight="medium"
                ),
                spacing="0",
                align="start",
            ),
            rx.vstack(
                rx.text(T("Unit cost"), size="1", color=MUTED),
                rx.text(po.unit_label, size="2", weight="medium"),
                spacing="0",
                align="start",
            ),
            rx.vstack(
                rx.text(T("Total"), size="1", color=MUTED),
                rx.text(po.total_label, size="3", weight="bold"),
                spacing="0",
                align="start",
            ),
            rx.vstack(
                rx.text(T("Expected"), size="1", color=MUTED),
                rx.text(po.expected, size="2", weight="medium"),
                spacing="0",
                align="start",
            ),
            class_name="po-facts",
        ),
        rx.hstack(
            rx.cond(
                po.status == "open",
                rx.hstack(
                    confirm_dialog(
                        rx.button(
                            rx.icon("package-check", size=14),
                            T("Receive"),
                            size="2",
                            color_scheme="green",
                        ),
                        T("Receive this delivery?"),
                        T(
                            "The ordered quantity is added to your inventory right away."
                        ),
                        T("Yes, receive stock"),
                        PurchasingState.settle(po.id, "received"),
                        "green",
                    ),
                    confirm_dialog(
                        rx.button(
                            T("Cancel"), size="2", variant="soft", color_scheme="red"
                        ),
                        T("Cancel this purchase order?"),
                        T("The supplier order is closed and no stock is added."),
                        T("Yes, cancel order"),
                        PurchasingState.settle(po.id, "cancelled"),
                        "red",
                    ),
                    spacing="2",
                ),
                rx.text(T("Ordered") + " " + po.created, size="1", color=MUTED),
            ),
            justify="end",
            class_name="po-actions",
        ),
        class_name="po-card",
    )


def _page_button(number) -> rx.Component:
    s = PurchasingState
    return rx.cond(
        number == 0,
        rx.text("…", color=MUTED, class_name="pager-gap"),
        rx.button(
            number,
            size="1",
            variant=rx.cond(s.page == number, "solid", "soft"),
            color_scheme="gray",
            high_contrast=rx.cond(s.page == number, True, False),
            on_click=s.set_page(number),
            aria_label=f"Page {number}",
            class_name="pager-btn",
        ),
    )


def pager() -> rx.Component:
    s = PurchasingState
    return rx.cond(
        s.page_count > 1,
        rx.hstack(
            rx.text(
                s.purchases.length().to_string() + " " + T("purchase orders"),
                size="1",
                color=MUTED,
            ),
            rx.spacer(),
            rx.hstack(
                rx.icon_button(
                    rx.icon("chevron-left", size=15),
                    size="1",
                    variant="soft",
                    color_scheme="gray",
                    disabled=s.page <= 1,
                    on_click=s.set_page(s.page - 1),
                    aria_label=T("Previous page"),
                    class_name="pager-btn",
                ),
                rx.foreach(s.page_numbers, _page_button),
                rx.icon_button(
                    rx.icon("chevron-right", size=15),
                    size="1",
                    variant="soft",
                    color_scheme="gray",
                    disabled=s.page >= s.page_count,
                    on_click=s.set_page(s.page + 1),
                    aria_label=T("Next page"),
                    class_name="pager-btn",
                ),
                spacing="1",
                align="center",
            ),
            align="center",
            width="100%",
            margin_top="1rem",
        ),
        rx.fragment(),
    )


def _field(label: str, control: rx.Component, hint=None) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        control,
        rx.text(hint, size="1", color=MUTED) if hint is not None else rx.fragment(),
        spacing="2",
        width="100%",
        align="stretch",
    )


def po_dialog() -> rx.Component:
    s = PurchasingState
    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("New purchase order")),
            rx.dialog.description(
                T("Each supplier only carries certain categories."),
                size="2",
                color=MUTED,
            ),
            rx.vstack(
                _field(
                    T("Supplier"),
                    rx.select(
                        s.supplier_names,
                        value=s.po_supplier,
                        on_change=s.pick_supplier,
                        width="100%",
                        position="popper",
                        side="bottom",
                    ),
                    s.supplier_note,
                ),
                _field(
                    T("Product"),
                    rx.select(
                        s.product_names,
                        value=s.po_product,
                        on_change=s.set_po_product,
                        width="100%",
                        position="popper",
                        side="bottom",
                    ),
                ),
                _field(
                    T("Quantity"),
                    rx.input(
                        value=s.po_qty,
                        on_change=s.set_po_qty,
                        input_mode="numeric",
                        placeholder="e.g. 25",
                        width="100%",
                    ),
                    rx.cond(
                        s.po_total != "", T("Estimated cost") + " " + s.po_total, ""
                    ),
                ),
                rx.cond(
                    s.form_error != "",
                    rx.callout(
                        s.form_error,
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
                    rx.button(T("Create order"), on_click=s.save),
                    justify="end",
                    width="100%",
                ),
                spacing="3",
                margin_top="1rem",
            ),
            max_width="28rem",
        ),
        open=s.dialog_open,
        on_open_change=s.set_dialog_open,
    )


def _po_section() -> rx.Component:
    s = PurchasingState
    return card(
        rx.hstack(
            rx.heading(T("Purchase orders"), size="5"),
            rx.spacer(),
            margin_bottom="0.75rem",
        ),
        rx.cond(
            s.purchases.length() > 0,
            rx.box(
                rx.vstack(
                    rx.foreach(s.page_items, po_card),
                    spacing="3",
                    width="100%",
                    align="stretch",
                ),
                pager(),
            ),
            empty_state(
                "truck", T("No purchase orders"), T("Draft one from a suggestion.")
            ),
        ),
    )


def _suggestions_section() -> rx.Component:
    s = PurchasingState
    return card(
        rx.heading(T("Replenishment suggestions"), size="4"),
        rx.text(
            T("Items at or below their reorder point."),
            size="2",
            color=MUTED,
            margin_bottom="1rem",
        ),
        rx.cond(
            s.suggestions.length() > 0,
            rx.vstack(
                rx.foreach(
                    s.suggestions,
                    lambda p: rx.hstack(
                        thumb(p),
                        rx.vstack(
                            rx.text(pn(p.name), size="2", weight="medium"),
                            rx.text(
                                p.stock.to_string()
                                + " "
                                + T("on hand")
                                + " · "
                                + T("order")
                                + " "
                                + p.reorder_qty.to_string(),
                                size="1",
                                color=MUTED,
                            ),
                            spacing="0",
                        ),
                        rx.spacer(),
                        stock_badge(p.status),
                        rx.icon_button(
                            rx.icon("plus", size=14),
                            size="1",
                            aria_label=T("Draft purchase order"),
                            on_click=s.open_draft(p.id),
                        ),
                        align="center",
                        width="100%",
                    ),
                ),
                spacing="3",
                class_name="stagger",
            ),
            empty_state(
                "circle-check", T("Fully stocked"), T("No replenishment needed.")
            ),
        ),
    )


def _suppliers_section() -> rx.Component:
    s = PurchasingState
    return rx.vstack(
        rx.heading(T("Suppliers"), size="4"),
        rx.grid(
            rx.foreach(s.suppliers, supplier_card),
            columns=rx.breakpoints(initial="1", sm="2", xl="3"),
            spacing="3",
            width="100%",
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def purchasing_page() -> rx.Component:
    s = PurchasingState
    return shell(
        _po_section(),
        rx.grid(
            _suggestions_section(),
            _suppliers_section(),
            columns=rx.breakpoints(initial="1", lg="1fr 1.4fr"),
            spacing="4",
            margin_top="1rem",
            align_items="start",
        ),
        po_dialog(),
        title=T("Purchasing"),
        loaded=s.loaded,
        skeleton=skeleton_dashboard(),
        actions=rx.button(
            rx.icon("plus", size=16), T("New purchase order"), on_click=s.open_new
        ),
        admin=True,
        poll=s.tick,
    )
