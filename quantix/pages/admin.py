import reflex as rx

from ..i18n import T

from ..components import (
    MUTED,
    card,
    confirm_dialog,
    empty_state,
    live_indicator,
    order_badge,
    pill,
    stock_editor,
    shell,
    skeleton_dashboard,
    skeleton_table,
    stat_card,
    stock_badge,
    thumb,
)
from ..schemas import MovementView, OrderView, ProductView
from ..states.admin_orders import OrdersState
from ..states.dashboard import DashboardState
from ..states.inventory import InventoryState
from ..states.auth import AuthState


def _table(headers: list[str], body) -> rx.Component:
    return rx.box(
        rx.table.root(
            rx.table.header(rx.table.row(*[rx.table.column_header_cell(h) for h in headers])),
            rx.table.body(body),
            width="100%",
        ),
        class_name="table-wrap",
    )


def move_row(m: MovementView) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.text(m.when, size="2", color=MUTED)),
        rx.table.cell(
            rx.vstack(
                rx.text(m.product_name, weight="medium", size="2"),
                rx.text(m.sku, size="1", color=MUTED),
                spacing="0",
            )
        ),
        rx.table.cell(
            rx.text(
                m.change_label,
                weight="bold",
                color=rx.cond(m.change > 0, "var(--green-11)", "var(--red-11)"),
            )
        ),
        rx.table.cell(rx.text(m.stock_after)),
        rx.table.cell(m.reason),
        rx.table.cell(rx.text(m.ref, size="2", color=MUTED)),
        rx.table.cell(rx.text(m.actor, size="2", color=MUTED)),
    )


def order_row(order: OrderView, actions: bool) -> rx.Component:
    buttons = rx.hstack(
        rx.cond(
            order.can_ship,
            confirm_dialog(
                rx.button(rx.icon("truck", size=14), T("Ship out"), size="1"),
                T("Ship this order?"),
                T("The customer is notified and courier tracking starts. This can't be undone."),
                T("Yes, ship out"),
                OrdersState.ship(order.id),
            ),
            rx.fragment(),
        ),
        rx.link(
            rx.button(T("View"), size="1", variant="soft", color_scheme="gray"),
            href=f"/orders/{order.id}",
        ),
        spacing="2",
    )
    return rx.table.row(
        rx.table.row_header_cell(rx.text(order.code, size="2", weight="medium")),
        rx.table.cell(
            rx.vstack(
                rx.text(order.customer, size="2"),
                rx.text(order.phone, size="1", color=MUTED),
                spacing="0",
                align="start",
            )
        ),
        rx.table.cell(
            rx.text(order.summary, size="2", color=MUTED, max_width="20rem", truncate=True)
        ),
        rx.table.cell(rx.text(order.total_label, weight="medium")),
        rx.table.cell(order_badge(order.status)),
        rx.table.cell(rx.text(order.created, size="2", color=MUTED, class_name="nowrap")),
        rx.cond(actions, rx.table.cell(buttons), rx.fragment()),
        align="center",
    )


def orders_table(orders, actions: bool) -> rx.Component:
    headers = [T("Order ID"), T("Customer"), T("Items"), T("Total"), T("Status"), T("Placed")]
    return _table(
        headers + ([T("Actions")] if actions else []),
        rx.foreach(orders, lambda o: order_row(o, actions)),
    )


def dashboard_page() -> rx.Component:
    s = DashboardState
    return shell(
        rx.grid(
            stat_card(T("Revenue"), "banknote", s.stats.revenue, dark=True),
            stat_card(T("Open orders"), "clipboard-list", s.stats.open_orders),
            stat_card(T("Needs restock"), "triangle-alert", s.stats.attention),
            stat_card(T("Inventory value"), "warehouse", s.stats.inventory_value),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            spacing="4",
            class_name="stagger",
        ),
        rx.grid(
            card(
                rx.heading(T("Stock levels"), size="4"),
                rx.text(
                    T("The 10 products closest to running out. When the black bar (in stock) falls to the green bar (reorder point), it is time to restock."),
                    size="2",
                    color=MUTED,
                    margin_bottom="1rem",
                ),
                rx.recharts.bar_chart(
                    rx.recharts.bar(data_key="stock", name=T("In stock"), fill="#0a0a0a", radius=6),
                    rx.recharts.bar(data_key="reorder", name=T("Reorder point"), fill="#16c172", radius=6),
                    rx.recharts.legend(vertical_align="bottom", wrapper_style={"bottom": "0px", "paddingTop": "0px"}),
                    rx.recharts.x_axis(
                        data_key="name",
                        interval=0,
                        font_size=10,
                        angle=-40,
                        text_anchor="end",
                        height=64,
                    ),
                    rx.recharts.y_axis(),
                    rx.recharts.graphing_tooltip(),
                    data=s.chart,
                    height=392,
                    margin={"top": 8, "right": 8, "left": 0, "bottom": 64},
                    width="100%",
                ),
                grid_column=rx.breakpoints(initial="auto", lg="span 2"),
            ),
            card(
                rx.heading(T("Needs attention"), size="4", margin_bottom="1rem"),
                rx.cond(
                    s.attention.length() > 0,
                    rx.vstack(
                        rx.foreach(
                            s.attention,
                            lambda p: rx.hstack(
                                thumb(p),
                                rx.vstack(
                                    rx.text(p.name, size="2", weight="medium"),
                                    rx.text(
                                        p.stock.to_string() + " " + T("left") + " · " + T("reorder at") + " " + p.min_stock.to_string(),
                                        size="1",
                                        color=MUTED,
                                    ),
                                    spacing="0",
                                ),
                                rx.spacer(),
                                stock_badge(p.status),
                                align="center",
                                width="100%",
                            ),
                        ),
                        spacing="3",
                        class_name="stagger",
                    ),
                    empty_state("circle-check", T("All stocked up"), T("Nothing needs reordering.")),
                ),
            ),
            columns=rx.breakpoints(initial="1", lg="3"),
            spacing="4",
            margin_top="1rem",
        ),
        card(
            rx.hstack(
                rx.heading(T("Recent orders"), size="4"),
                rx.spacer(),
                live_indicator(),
                margin_bottom="0.5rem",
            ),
            orders_table(s.recent, False),
            margin_top="1rem",
        ),
        title=T("Dashboard"),
        loaded=s.loaded,
        skeleton=skeleton_dashboard(),
        subtitle=T("Welcome back,") + " " + AuthState.username + ". " + T("Here is your operation at a glance."),
        admin=True,
        poll=s.tick,
    )


def _field(label: str, name: str, key: str, type: str = "text") -> rx.Component:
    return rx.vstack(
        rx.text(T(label), size="2", weight="medium"),
        rx.input(
            name=name,
            type=type,
            step="any" if type == "number" else None,
            default_value=InventoryState.draft[key],
            width="100%",
        ),
        spacing="1",
        width="100%",
    )


def product_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(rx.cond(InventoryState.editing_id > 0, T("Edit product"), T("New product"))),
            rx.form(
                rx.vstack(
                    rx.grid(
                        _field("SKU", "sku", "sku"),
                        _field("Brand", "brand", "brand"),
                        _field("Category", "category", "category"),
                        columns=rx.breakpoints(initial="1", sm="3"),
                        spacing="3",
                        width="100%",
                    ),
                    _field("Name", "name", "name"),
                    _field("Main image URL", "image_url", "image_url"),
                    rx.vstack(
                        rx.text(T("More photos (side, back, detail)"), size="2", weight="medium"),
                        rx.text_area(
                            name="gallery",
                            default_value=InventoryState.draft["gallery"],
                            placeholder=T("One image URL per line"),
                            rows="3",
                            width="100%",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(T("Description"), size="2", weight="medium"),
                        rx.text_area(
                            name="description",
                            default_value=InventoryState.draft["description"],
                            placeholder=T("One intro line, then one feature per line starting with •"),
                            rows="5",
                            width="100%",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.grid(
                        _field("Price (₱)", "price", "price", "number"),
                        _field("Original price (₱)", "compare_at", "compare_at", "number"),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.grid(
                        _field("Stock", "stock", "stock", "number"),
                        _field("Low at", "min_stock", "min_stock", "number"),
                        _field("Over at", "max_stock", "max_stock", "number"),
                        columns=rx.breakpoints(initial="1", sm="3"),
                        spacing="3",
                        width="100%",
                    ),
                    rx.cond(
                        InventoryState.form_error != "",
                        rx.callout(
                            InventoryState.form_error,
                            icon="triangle-alert",
                            color_scheme="red",
                            width="100%",
                        ),
                    ),
                    rx.hstack(
                        rx.dialog.close(
                            rx.button(T("Cancel"), type="button", variant="soft", color_scheme="gray")
                        ),
                        rx.button(T("Save product"), type="submit"),
                        justify="end",
                        width="100%",
                    ),
                    spacing="3",
                ),
                on_submit=InventoryState.save,
            ),
            max_width="38rem",
        ),
        open=InventoryState.dialog_open,
        on_open_change=InventoryState.set_dialog_open,
    )


def product_row(p: ProductView) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.hstack(
                thumb(p),
                rx.vstack(
                    rx.link(
                        p.name,
                        href=f"/product/{p.id}",
                        weight="medium",
                        underline="none",
                        color="inherit",
                            ),
                    rx.text(p.sku, size="1", color=MUTED),
                    spacing="0",
                ),
                align="center",
                spacing="3",
            )
        ),
        rx.table.cell(rx.badge(p.category, variant="soft", color_scheme="gray")),
        rx.table.cell(p.price_label),
        rx.table.cell(
            rx.vstack(
                stock_editor(
                    p.id.to_string() + "-" + p.stock.to_string(),
                    p.stock.to_string(),
                    InventoryState.adjust(p.id, -1),
                    InventoryState.adjust(p.id, 1),
                    lambda value: InventoryState.set_stock(p.id, value),
                ),
                rx.progress(value=p.fill, max=100, size="1", width="7.5rem"),
                spacing="2",
                align="start",
            )
        ),
        rx.table.cell(rx.cond(p.archived, pill(T("Archived"), "gray"), stock_badge(p.status))),
        rx.table.cell(
            rx.hstack(
                rx.icon_button(
                    rx.icon("pencil", size=15),
                    variant="ghost",
                    aria_label=T("Edit"),
                    on_click=InventoryState.open_edit(p.id),
                ),
                rx.icon_button(
                    rx.cond(p.archived, rx.icon("archive-restore", size=15), rx.icon("archive", size=15)),
                    variant="ghost",
                    color_scheme="gray",
                    aria_label=rx.cond(p.archived, T("Restore to storefront"), T("Archive")),
                    title=rx.cond(p.archived, T("Restore to storefront"), T("Archive (hide from shop)")),
                    on_click=InventoryState.archive(p.id, ~p.archived),
                ),
                rx.alert_dialog.root(
                    rx.alert_dialog.trigger(
                        rx.icon_button(
                            rx.icon("trash-2", size=15),
                            variant="ghost",
                            color_scheme="red",
                            aria_label=T("Delete"),
                        )
                    ),
                    rx.alert_dialog.content(
                        rx.alert_dialog.title(T("Delete product?")),
                        rx.alert_dialog.description(p.name + " " + T("will be removed from inventory.")),
                        rx.hstack(
                            rx.alert_dialog.cancel(
                                rx.button(T("Cancel"), variant="soft", color_scheme="gray")
                            ),
                            rx.alert_dialog.action(
                                rx.button(
                                    T("Delete"),
                                    color_scheme="red",
                                    on_click=InventoryState.remove(p.id),
                                )
                            ),
                            justify="end",
                            margin_top="1rem",
                        ),
                    ),
                ),
                spacing="3",
            )
        ),
        align="center",
    )


def _count_tile(label: str, value, icon: str) -> rx.Component:
    return rx.box(
        rx.box(rx.icon(icon, size=18), class_name="stat-icon"),
        rx.vstack(
            rx.text(value, class_name="count-num"),
            rx.text(label, size="1", color=MUTED),
            spacing="0",
            align="start",
        ),
        class_name="count-tile",
    )


def inventory_page() -> rx.Component:
    s = InventoryState
    return shell(
        rx.box(
            _count_tile(T("Products"), s.product_count, "package"),
            _count_tile(T("Units in stock"), s.unit_count, "layers"),
            _count_tile(T("Low stock"), s.low_count, "triangle-alert"),
            _count_tile(T("Out of stock"), s.out_count, "circle-slash"),
            class_name="count-strip",
        ),
        card(
            rx.flex(
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder=T("Search name or SKU"),
                    value=s.query,
                    on_change=s.set_query,
                    width=rx.breakpoints(initial="100%", sm="18rem"),
                ),
                rx.cond(
                    s.view == "products",
                    rx.segmented_control.root(
                        rx.segmented_control.item(T("All"), value="all"),
                        rx.segmented_control.item(T("Low"), value="low"),
                        rx.segmented_control.item(T("Out"), value="out"),
                        rx.segmented_control.item(T("Over"), value="over"),
                        value=s.status_filter,
                        on_change=s.set_status_filter,
                    ),
                    rx.fragment(),
                ),
                rx.spacer(),
                rx.segmented_control.root(
                    rx.segmented_control.item(T("Products"), value="products"),
                    rx.segmented_control.item(T("Stock history"), value="history"),
                    value=s.view,
                    on_change=s.set_view,
                ),
                rx.button(
                    rx.icon("download", size=15),
                    T("Export CSV"),
                    variant="soft",
                    color_scheme="gray",
                    on_click=rx.cond(s.view == "history", s.export_history, s.export_stock),
                ),
                live_indicator(),
                align="center",
                wrap="wrap",
                class_name="toolbar",
                margin_bottom="1.25rem",
            ),
            rx.cond(
                s.view == "history",
                rx.cond(
                    s.moves.length() > 0,
                    _table(
                        [T("When"), T("Product"), T("Change"), T("Stock after"), T("Reason"), T("Reference"), T("By")],
                        rx.foreach(s.moves, move_row),
                    ),
                    empty_state("history", T("No stock changes yet"), T("Adjustments, orders and deliveries show up here.")),
                ),
                rx.cond(
                    s.visible.length() > 0,
                    _table(
                        [T("Product"), T("Category"), T("Price"), T("Stock"), T("Status"), ""],
                        rx.foreach(s.visible, product_row),
                    ),
                    empty_state(
                        "package-search", T("No products found"), T("Adjust the filters or add a product.")
                    ),
                ),
            ),
        ),
        product_dialog(),
        title=T("Inventory"),
        loaded=s.loaded,
        skeleton=skeleton_table(8),
        subtitle=T("Create, edit and monitor every item."),
        actions=rx.button(rx.icon("plus", size=16), T("Add product"), on_click=s.open_new),
        admin=True,
        poll=s.tick,
    )


def orders_page() -> rx.Component:
    s = OrdersState
    return shell(
        card(
            rx.flex(
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder=T("Search order ID, name or phone"),
                    value=s.query,
                    on_change=s.set_query,
                    width=rx.breakpoints(initial="100%", sm="20rem"),
                ),
                rx.segmented_control.root(
                    rx.segmented_control.item(T("All"), value="all"),
                    rx.segmented_control.item(T("To pay"), value="to_pay"),
                    rx.segmented_control.item(T("To ship"), value="pending"),
                    rx.segmented_control.item(T("Shipped"), value="shipped"),
                    rx.segmented_control.item(T("Delivered"), value="delivered"),
                    rx.segmented_control.item(T("Completed"), value="completed"),
                    rx.segmented_control.item(T("Cancelled"), value="cancelled"),
                    value=s.status_filter,
                    on_change=s.set_status_filter,
                ),
                rx.spacer(),
                live_indicator(),
                align="center",
                wrap="wrap",
                class_name="toolbar",
                margin_bottom="1.25rem",
            ),
            rx.cond(
                s.visible.length() > 0,
                orders_table(s.visible, True),
                empty_state(
                    "inbox", T("No orders found"), T("Customer checkouts appear here instantly.")
                ),
            ),
        ),
        title=T("Orders"),
        subtitle=T("Ship, track and review every customer order."),
        admin=True,
        loaded=s.loaded,
        skeleton=skeleton_table(6),
        poll=s.tick,
    )
