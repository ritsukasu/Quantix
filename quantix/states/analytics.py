"""Admin analytics: charts fed by a background handler that never holds the state lock while the database works."""

import asyncio
import logging
import time
from typing import Any

import reflex as rx

from .. import services
from ..i18n import LANGS, TEXT, LangState
from .auth import AuthState, bg_session

log = logging.getLogger("quantix.analytics")

STATUS_LABELS = {
    "to_pay": "tab_pay",
    "pending": "tab_ship",
    "shipped": "st_shipped",
    "delivered": "st_delivered",
    "completed": "tab_done",
    "cancelled": "tab_cancel",
}
RANGES = {"7": 7, "14": 14, "30": 30}


def _tr(lang: str, text: str) -> str:
    return TEXT.get(text, {}).get(lang if lang in LANGS else "en", text)


class AnalyticsState(AuthState):
    days: int = 14
    loaded: bool = False
    loading: bool = True
    error: str = ""
    updated: str = ""
    revenue: str = "₱0.00"
    average: str = "₱0.00"
    orders: int = 0
    units: int = 0
    trend: list[dict[str, Any]] = []
    statuses: list[dict[str, Any]] = []
    top: list[dict[str, Any]] = []
    categories: list[dict[str, Any]] = []
    _busy: bool = False
    _stamp: tuple = ()

    @rx.var(cache=True)
    def range_value(self) -> str:
        return str(self.days)

    @rx.var(cache=True)
    def has_sales(self) -> bool:
        return self.orders > 0

    @rx.event
    def open(self):
        self._stamp = ()
        return AnalyticsState.stream

    @rx.event
    def tick(self, _timestamp: str):
        return AnalyticsState.stream

    @rx.event
    def set_range(self, value: str | list[str]):
        value = value if isinstance(value, str) else value[0]
        if value in RANGES and RANGES[value] != self.days:
            self.days, self._stamp = RANGES[value], ()
            return AnalyticsState.stream

    @rx.event
    def retry(self):
        self._stamp = ()
        return AnalyticsState.stream

    @rx.event(background=True)
    async def stream(self):
        signed_in, ended = await bg_session(self)
        if ended:
            return ended
        if not signed_in:
            return
        async with self:
            if not self.is_admin or self._busy:
                return
            days = self.days
            stamp = (services.data_version(), days, int(time.time() // 30))
            if stamp == self._stamp:
                return
            self._busy = True
            self.loading = not self.loaded
            self.error = ""
        try:
            view = await asyncio.to_thread(services.analytics.snapshot, days)
        except Exception as exc:
            log.warning("analytics refresh failed: %s", type(exc).__name__)
            async with self:
                lang = (await self.get_state(LangState)).lang
                self._busy, self.loading = False, False
                self.error = _tr(
                    lang, "Charts could not refresh. Showing the last data we have."
                )
            return
        async with self:
            lang = (await self.get_state(LangState)).lang
            self._busy = False
            if self.days != days:
                return
            self._apply(view, lang)
            self._stamp = stamp

    def _apply(self, view, lang: str) -> None:
        average = view.revenue / view.orders if view.orders else 0.0
        updates = {
            "revenue": services.money(view.revenue),
            "average": services.money(average),
            "orders": view.orders,
            "units": view.units,
            "trend": view.trend,
            "statuses": [
                {"name": _tr(lang, STATUS_LABELS[s["key"]]), "orders": s["orders"]}
                for s in view.statuses
            ],
            "top": view.top,
            "categories": view.categories,
        }
        for name, value in updates.items():
            if getattr(self, name) != value:
                setattr(self, name, value)
        self.updated = time.strftime("%H:%M:%S")
        self.loaded, self.loading = True, False
