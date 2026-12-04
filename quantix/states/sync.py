"""Live updates for the admin: customer actions push fresh data straight to every open admin tab."""

import asyncio
import time

import reflex as rx
from reflex.utils.prerequisites import get_app

from .. import services
from .auth import AuthState

_tasks: set = set()
_loop: asyncio.AbstractEventLoop | None = None


class AdminSync(AuthState):
    last_order_id: int = -1
    ping: int = 0
    _checked: tuple = ()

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
        """Registers this admin tab for pushes and announces new orders."""
        if not self.is_admin:
            return
        services.live.register(self.router.session.client_token)
        stamp = (services.data_version(), int(time.time() // 20))
        if stamp == self._checked and self.last_order_id >= 0:
            return
        self._checked = stamp
        newest = services.latest_order_id()
        if self.last_order_id < 0:
            self.last_order_id = newest
        elif newest > self.last_order_id:
            self.last_order_id = newest
            latest = services.latest_order()
            if latest is None:
                return
            return rx.toast.info(
                f"New order {latest.code} from {latest.customer} · {latest.total_label}",
                duration=6000,
            )


async def _push() -> None:
    from .admin_orders import OrdersState
    from .dashboard import DashboardState
    from .inventory import InventoryState
    from .purchasing import PurchasingState
    from .support import SupportState

    pushed = (DashboardState, InventoryState, OrdersState, PurchasingState, SupportState)
    app = get_app().app
    for token in await asyncio.to_thread(services.live.active_tokens):
        try:
            async with app.modify_state(rx.BaseStateToken(ident=token, cls=AdminSync)) as state:
                (await state.get_state(AdminSync)).ping += 1
                for cls in pushed:
                    page = await state.get_state(cls)
                    if page.loaded:
                        page._refresh()
        except Exception:
            services.live.forget(token)


def _remember_loop() -> None:
    global _loop
    _loop = asyncio.get_running_loop()


def push_to_admins() -> None:
    """Call after any change an admin should see. Returns at once; the push runs in the background.

    Works from async handlers and from sync ones (which run in a worker thread)."""
    try:
        task = asyncio.get_running_loop().create_task(_push())
    except RuntimeError:
        if _loop is not None and _loop.is_running():
            asyncio.run_coroutine_threadsafe(_push(), _loop)
        return
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
