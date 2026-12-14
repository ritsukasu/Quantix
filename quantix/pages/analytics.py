import reflex as rx

from ..theme import CHART_INK, CHART_GREEN, CHART_GRID, CHART_TICK

from ..components import (
    segmented,
    MUTED,
    card,
    empty_state,
    shell,
    skeleton_dashboard,
    stat_card,
)
from ..i18n import T
from ..states.analytics import AnalyticsState

INK, GREEN, GRID = CHART_INK, CHART_GREEN, CHART_GRID
TICK = {"fontSize": 11, "fill": CHART_TICK}


def _chart_card(title: str, hint: str, chart: rx.Component) -> rx.Component:
    return card(
        rx.heading(title, size="4"),
        rx.text(hint, size="2", color=MUTED, margin_bottom="1rem"),
        chart,
        class_name="card chart-card",
    )


def _grid() -> rx.Component:
    return rx.recharts.cartesian_grid(
        stroke_dasharray="3 3", stroke=GRID, vertical=False
    )


def _horizontal_bars(
    data, key: str, name: str, fill: str, label_width: int
) -> rx.Component:
    return rx.recharts.bar_chart(
        rx.recharts.cartesian_grid(
            stroke_dasharray="3 3", stroke=GRID, horizontal=False
        ),
        rx.recharts.bar(data_key=key, name=name, fill=fill, radius=6, max_bar_size=22),
        rx.recharts.x_axis(type_="number", allow_decimals=False, tick=TICK),
        rx.recharts.y_axis(
            data_key="name",
            type_="category",
            width=label_width,
            tick=TICK,
            tick_line=False,
        ),
        rx.recharts.graphing_tooltip(),
        data=data,
        layout="vertical",
        height=280,
        width="100%",
        margin={"top": 4, "right": 12, "left": 0, "bottom": 0},
    )


def _trend() -> rx.Component:
    return rx.recharts.area_chart(
        _grid(),
        rx.recharts.area(
            data_key="revenue",
            name=T("Revenue"),
            type_="monotone",
            stroke=INK,
            stroke_width=2,
            fill=GREEN,
            fill_opacity=0.2,
            dot=False,
        ),
        rx.recharts.x_axis(data_key="day", tick=TICK, tick_line=False, min_tick_gap=28),
        rx.recharts.y_axis(tick=TICK, width=56, tick_line=False, axis_line=False),
        rx.recharts.graphing_tooltip(),
        data=AnalyticsState.trend,
        height=280,
        width="100%",
        margin={"top": 4, "right": 12, "left": 0, "bottom": 0},
    )


def _categories() -> rx.Component:
    return rx.recharts.bar_chart(
        _grid(),
        rx.recharts.bar(
            data_key="value", name=T("Stock value"), fill=INK, radius=6, max_bar_size=40
        ),
        rx.recharts.x_axis(
            data_key="name",
            tick=TICK,
            tick_line=False,
            interval=0,
            angle=-30,
            text_anchor="end",
            height=56,
        ),
        rx.recharts.y_axis(tick=TICK, width=44, tick_line=False, axis_line=False),
        rx.recharts.graphing_tooltip(),
        data=AnalyticsState.categories,
        height=280,
        width="100%",
        margin={"top": 4, "right": 12, "left": 0, "bottom": 0},
    )


def _notice() -> rx.Component:
    return rx.cond(
        AnalyticsState.error != "",
        rx.hstack(
            rx.icon("triangle-alert", size=16),
            rx.text(AnalyticsState.error, size="2"),
            rx.spacer(),
            rx.button(
                T("Try again"),
                on_click=AnalyticsState.retry,
                size="1",
                variant="soft",
                color_scheme="gray",
            ),
            class_name="card",
            align="center",
            width="100%",
            margin_bottom="1rem",
        ),
        rx.fragment(),
    )


def _controls() -> rx.Component:
    return rx.hstack(
        rx.text(AnalyticsState.updated, size="1", color=MUTED),
        segmented(
            [(T("7 days"), "7"), (T("14 days"), "14"), (T("30 days"), "30")],
            AnalyticsState.range_value,
            AnalyticsState.set_range,
        ),
        align="center",
        spacing="3",
        wrap="wrap",
    )


def analytics_page() -> rx.Component:
    s = AnalyticsState
    return shell(
        _notice(),
        rx.grid(
            stat_card(T("Revenue"), s.revenue, dark=True),
            stat_card(T("Orders"), s.orders),
            stat_card(T("Average order"), s.average),
            stat_card(T("Units sold"), s.units),
            columns=rx.breakpoints(initial="2", lg="4"),
            spacing="3",
            class_name="stagger kpi-grid",
        ),
        rx.cond(
            s.has_sales,
            rx.grid(
                _chart_card(
                    T("Revenue per day"),
                    T("Sales from orders that are paid or on their way."),
                    _trend(),
                ),
                _chart_card(
                    T("Orders by status"),
                    T("Where every order in this period currently stands."),
                    _horizontal_bars(s.statuses, "orders", T("Orders"), INK, 92),
                ),
                _chart_card(
                    T("Top sellers"),
                    T("Products with the most units sold."),
                    _horizontal_bars(s.top, "units", T("Units sold"), GREEN, 128),
                ),
                _chart_card(
                    T("Stock value by category"),
                    T("Value of the stock on hand, in thousands of pesos."),
                    _categories(),
                ),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                margin_top="1rem",
            ),
            card(
                empty_state(
                    "chart-line",
                    T("No sales in this period"),
                    T("Charts fill in as customers check out."),
                ),
                margin_top="1rem",
            ),
        ),
        title=T("Analytics"),
        actions=_controls(),
        loaded=s.loaded,
        skeleton=skeleton_dashboard(),
        admin=True,
        poll=s.tick,
    )
