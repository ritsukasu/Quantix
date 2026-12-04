import asyncio
import time

import reflex as rx

from ..i18n import say

from .. import services
from ..schemas import NotificationView
from .auth import AuthState, bg_session
from .base import offload


class NotifyState(AuthState):
    items: list[NotificationView] = []
    unread: int = 0
    filter: str = "all"
    last_seen: int = -1
    ready: bool = False
    _polled: tuple = ()

    @rx.var
    def visible(self) -> list[NotificationView]:
        return [n for n in self.items if self.filter == "all" or not n.is_read]

    def _sync(self) -> NotificationView | None:
        self.items, self.unread = services.notification_snapshot(self.user_id)
        return self.items[0] if self.items else None

    @rx.event(background=True)
    async def watch(self, _timestamp: str):
        """Polls without holding the state lock while the database answers."""
        signed_in, ended = await bg_session(self)
        if ended:
            return ended
        if not signed_in:
            return
        async with self:
            user_id = self.user_id
            stamp = (services.data_version(), int(time.time() // 30))
            if stamp == self._polled:
                return
        items, unread = await asyncio.to_thread(services.notification_snapshot, user_id)
        async with self:
            if self.user_id != user_id:
                return
            self._polled = stamp
            if items != self.items:
                self.items = items
            if unread != self.unread:
                self.unread = unread
            latest = items[0] if items else None
            newest = latest.id if latest else 0
            if self.last_seen < 0:
                self.last_seen = newest
            elif latest and newest > self.last_seen:
                self.last_seen = newest
                return rx.toast.info(latest.title, description=latest.body, duration=6000)

    @rx.event
    async def load(self):
        if self.is_authenticated:
            if not self.ready:
                await asyncio.to_thread(self._sync)
            self.ready = True

    @rx.event
    async def refresh_list(self, _timestamp: str):
        if self.is_authenticated:
            await asyncio.to_thread(self._sync)

    @rx.event
    def set_filter(self, value: str | list[str]):
        self.filter = value if isinstance(value, str) else value[0]

    @rx.event
    @offload
    def open_item(self, notification_id: int, link: str):
        services.mark_read(self.user_id, notification_id)
        self._sync()
        if not link:
            return
        path, _, query = link.partition("?")
        if query.startswith("ticket=") and query[7:].isdigit():
            from .support import SupportState

            return [SupportState.open_ticket(int(query[7:])), rx.redirect(path)]
        return rx.redirect(link)

    @rx.event
    @offload
    def mark_all(self):
        services.mark_all_read(self.user_id)
        self._sync()
        return rx.toast.success(say(self, "All notifications marked as read."), duration=1500)
