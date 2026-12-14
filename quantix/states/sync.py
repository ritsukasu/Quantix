"""Live updates for the admin: customer actions push fresh data straight to every open admin tab."""

import asyncio
import os
import time
import uuid

import reflex as rx
from reflex.utils.prerequisites import get_app

from .. import services
from .auth import AuthState

_tasks: set = set()
_loop: asyncio.AbstractEventLoop | None = None
_listener: asyncio.Task | None = None
_publisher = None
CHANNEL = "quantix:push"
INSTANCE = uuid.uuid4().hex
REDIS_URL = os.getenv("REFLEX_REDIS_URL", "")


class AdminSync(AuthState):
    ping: int = 0

    @rx.event
    async def watch_now(self):
        """Runs on page load and whenever the server pushes."""
        _remember_loop()
        return await asyncio.to_thread(self._announce)

    @rx.event
    async def watch(self, _timestamp: str):
        """Polling fallback."""
        _remember_loop()
        return await asyncio.to_thread(self._announce)

    def _announce(self):
        """Registers this admin tab so server pushes reach it."""
        if self.is_admin:
            services.live.register(self.router.session.client_token)


async def _push() -> None:
    from .admin_orders import OrdersState
    from .dashboard import DashboardState
    from .inbox import InboxState
    from .inventory import InventoryState
    from .purchasing import PurchasingState

    pushed = (DashboardState, InventoryState, OrdersState, PurchasingState, InboxState)
    app = get_app().app
    for token in await asyncio.to_thread(services.live.active_tokens):
        try:
            async with app.modify_state(
                rx.BaseStateToken(ident=token, cls=AdminSync)
            ) as state:
                (await state.get_state(AdminSync)).ping += 1
                for cls in pushed:
                    page = await state.get_state(cls)
                    if page.loaded:
                        page._refresh()
        except Exception:
            services.live.forget(token)


def _remember_loop() -> None:
    global _loop, _listener
    _loop = asyncio.get_running_loop()
    if REDIS_URL and (_listener is None or _listener.done()):
        _listener = _loop.create_task(_listen())


def _broadcast() -> None:
    """Tells the other server copies something changed, so each pushes to the admins it holds."""
    global _publisher
    if not REDIS_URL:
        return
    try:
        if _publisher is None:
            import redis

            _publisher = redis.Redis.from_url(
                REDIS_URL, socket_timeout=1, socket_connect_timeout=1
            )
        _publisher.publish(CHANNEL, INSTANCE)
    except Exception:
        _publisher = None


async def _listen() -> None:
    import redis.asyncio as aioredis

    while True:
        try:
            client = aioredis.Redis.from_url(REDIS_URL)
            pubsub = client.pubsub()
            await pubsub.subscribe(CHANNEL)
            async for message in pubsub.listen():
                if message["type"] != "message" or message["data"].decode() == INSTANCE:
                    continue
                services.cache.clear()
                await _push()
        except asyncio.CancelledError:
            raise
        except Exception:
            await asyncio.sleep(2)


def push_to_admins() -> None:
    """Call after any change an admin should see. Returns at once; the push runs in the background.

    Works from async handlers and from sync ones (which run in a worker thread)."""
    _broadcast_later()
    try:
        task = asyncio.get_running_loop().create_task(_push())
    except RuntimeError:
        if _loop is not None and _loop.is_running():
            asyncio.run_coroutine_threadsafe(_push(), _loop)
        return
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


def _broadcast_later() -> None:
    if not REDIS_URL:
        return
    try:
        asyncio.get_running_loop().run_in_executor(None, _broadcast)
    except RuntimeError:
        _broadcast()
