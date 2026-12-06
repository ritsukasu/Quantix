import asyncio
import time

import reflex as rx

from .. import services


class LiveMixin(rx.State, mixin=True):
    loaded: bool = False
    _scope_seen: str = ""
    _polled: tuple = ()

    def _refresh(self) -> None:
        raise NotImplementedError

    def _scope(self) -> str:
        """Which record the page shows (an order id, a product id). Lists use one scope."""
        return ""

    @rx.event
    async def load(self):
        """Opening a page you have seen before shows it at once and refreshes behind it."""
        if (ended := await self._aexpire()) is not None:
            return ended
        scope = self._scope()
        if scope != self._scope_seen:
            self.loaded, self._scope_seen = False, scope
        await asyncio.to_thread(self._refresh)
        self.loaded = True

    @rx.event
    async def tick(self, _timestamp: str):
        if (ended := await self._aexpire()) is not None:
            return ended
        stamp = (services.data_version(), int(time.time() // 30))
        if stamp == self._polled:
            return
        self._polled = stamp
        await asyncio.to_thread(self._refresh)


def offload(fn):
    """Runs a handler's database work in a worker thread so the server keeps answering other clicks."""
    import functools

    @functools.wraps(fn)
    async def wrapper(self, *args, **kwargs):
        return await asyncio.to_thread(fn, self, *args, **kwargs)

    return wrapper
