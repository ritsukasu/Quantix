"""Database failsafe: times queries, serves saved reads when slow, stops writes fast when down."""

import copy
import functools
import os
import threading
import time
from collections import OrderedDict, deque
from collections.abc import Callable
from typing import Any

from sqlalchemy import event, text

from .db import IS_SQLITE, engine

SLOW_MS = float(os.getenv("QUANTIX_SLOW_MS", "2000"))
WINDOW = 30.0
TRIP_SLOW = 3
TRIP_DOWN = 2
PROBE_EVERY = 4.0
STALE_MAX_AGE = 15 * 60
QUERY_TIMEOUT_MS = int(os.getenv("QUANTIX_QUERY_TIMEOUT_MS", "8000"))


class DatabaseBusy(Exception):
    """The database is too slow or unreachable right now. Safe to show to a customer."""

    def __init__(
        self,
        message: str = "Quantix can't reach its database right now. Please try again in a moment.",
    ):
        super().__init__(message)


_lock = threading.Lock()
_slow: deque[float] = deque()
_fail: deque[float] = deque()
_forced: str | None = None
_good_streak = 0
_probing = False
_since = 0.0


def _trim(now: float) -> None:
    for q in (_slow, _fail):
        while q and now - q[0] > WINDOW:
            q.popleft()


def status() -> str:
    """'ok', 'slow' or 'down'. In memory only, so it is free to call as often as you like."""
    if _forced:
        return _forced
    with _lock:
        _trim(time.monotonic())
        if len(_fail) >= TRIP_DOWN:
            return "down"
        if len(_slow) >= TRIP_SLOW:
            return "slow"
    return "ok"


def force(state: str | None) -> None:
    """Pins the status (None releases it). Used by tests and for rehearsing the demo."""
    global _forced
    _forced = state


def _note(kind: str) -> None:
    global _good_streak, _since
    now = time.monotonic()
    with _lock:
        before = len(_fail) >= TRIP_DOWN or len(_slow) >= TRIP_SLOW
        if kind == "fail":
            _fail.append(now)
            _good_streak = 0
        elif kind == "slow":
            _slow.append(now)
            _good_streak = 0
        else:
            _good_streak += 1
        _trim(now)
        after = len(_fail) >= TRIP_DOWN or len(_slow) >= TRIP_SLOW
        if after and not before:
            _since = now
    if after:
        _start_probe()


def _recover() -> None:
    """Called by the probe once the database answers quickly twice in a row."""
    with _lock:
        _slow.clear()
        _fail.clear()


def _start_probe() -> None:
    global _probing
    with _lock:
        if _probing or _forced:
            return
        _probing = True
    threading.Thread(target=_probe_loop, name="qx-health", daemon=True).start()


def _probe_loop() -> None:
    global _probing, _good_streak
    good = 0
    try:
        while status() != "ok":
            time.sleep(PROBE_EVERY)
            started = time.perf_counter()
            try:
                with engine.connect().execution_options(qx_probe=True) as conn:
                    conn.execute(text("select 1"))
                took = (time.perf_counter() - started) * 1000
                good = good + 1 if took < SLOW_MS else 0
            except Exception:  # noqa: BLE001 - any failure means "still down"
                good = 0
            if good >= 2:
                _recover()
                break
    finally:
        with _lock:
            _probing = False
            _good_streak = 0


_started = threading.local()


@event.listens_for(engine, "before_cursor_execute")
def _before(conn, cursor, statement, params, context, executemany):  # noqa: ANN001
    if conn.get_execution_options().get("qx_probe"):
        return
    if status() == "down":
        raise DatabaseBusy()
    _started.t = time.perf_counter()


@event.listens_for(engine, "after_cursor_execute")
def _after(conn, cursor, statement, params, context, executemany):  # noqa: ANN001
    if conn.get_execution_options().get("qx_probe"):
        return
    began = getattr(_started, "t", None)
    if began is None:
        return
    took = (time.perf_counter() - began) * 1000
    _note("slow" if took > SLOW_MS else "ok")


@event.listens_for(engine, "handle_error")
def _failed(context) -> None:  # noqa: ANN001
    if isinstance(context.original_exception, DatabaseBusy):
        return
    if (
        context.connection is not None
        and context.connection.get_execution_options().get("qx_probe")
    ):
        return
    name = type(context.original_exception).__name__
    if name in (
        "OperationalError",
        "InterfaceError",
        "QueryCanceled",
        "AdminShutdown",
        "ConnectionTimeout",
    ) or (context.is_disconnect):
        _note("fail")


@event.listens_for(engine, "connect")
def _on_connect(dbapi_connection, _record) -> None:  # noqa: ANN001
    """A query that runs longer than the limit is cancelled, so no click waits forever."""
    if IS_SQLITE:
        return
    try:
        cur = dbapi_connection.cursor()
        cur.execute(f"set statement_timeout = {QUERY_TIMEOUT_MS}")
        cur.close()
        dbapi_connection.commit()
    except Exception:  # noqa: BLE001 - e.g. a pooler that forbids it; the connect timeout still applies
        pass


_saved: OrderedDict[Any, tuple[float, Any]] = OrderedDict()
_saved_lock = threading.Lock()
_refreshing: set[Any] = set()
SAVED_MAX = 400


def _remember(key: Any, value: Any) -> None:
    with _saved_lock:
        _saved[key] = (time.monotonic(), copy.deepcopy(value))
        _saved.move_to_end(key)
        while len(_saved) > SAVED_MAX:
            _saved.popitem(last=False)


def _recall(key: Any) -> tuple[bool, Any]:
    with _saved_lock:
        hit = _saved.get(key)
    if not hit or time.monotonic() - hit[0] > STALE_MAX_AGE:
        return False, None
    return True, copy.deepcopy(hit[1])


def _refresh_quietly(key: Any, fn: Callable, args: tuple, kwargs: dict) -> None:
    with _saved_lock:
        if key in _refreshing:
            return
        _refreshing.add(key)

    def run() -> None:
        try:
            _remember(key, fn(*args, **kwargs))
        except Exception:  # noqa: BLE001 - the saved copy simply stays
            pass
        finally:
            with _saved_lock:
                _refreshing.discard(key)

    threading.Thread(target=run, name="qx-refresh", daemon=True).start()


def stale_ok(fn: Callable) -> Callable:
    """For read functions. Remembers each good answer and uses it when the database cannot keep up."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            key = (fn.__module__, fn.__qualname__, args, tuple(sorted(kwargs.items())))
            hash(key)
        except TypeError:
            return fn(*args, **kwargs)
        state = status()
        if state != "ok":
            have, value = _recall(key)
            if have:
                if state == "slow":
                    _refresh_quietly(key, fn, args, kwargs)
                return value
            if state == "down":
                raise DatabaseBusy()
        try:
            result = fn(*args, **kwargs)
        except DatabaseBusy:
            have, value = _recall(key)
            if have:
                return value
            raise
        except Exception as error:  # noqa: BLE001
            if type(error).__name__ in (
                "OperationalError",
                "InterfaceError",
                "TimeoutError",
                "DBAPIError",
            ):
                have, value = _recall(key)
                if have:
                    return value
                raise DatabaseBusy() from error
            raise
        _remember(key, result)
        return result

    return wrapper


def require_database() -> None:
    """Call at the top of anything that writes. Stops fast with a clear message."""
    if status() == "down":
        raise DatabaseBusy(
            "Quantix can't save right now because its database isn't answering. Your cart is kept. Try again in a moment."
        )


def arm_drill() -> None:
    """QUANTIX_FORCE_DB_STATE=slow|down rehearses an outage (called after start-up so the app can boot)."""
    if os.getenv("QUANTIX_FORCE_DB_STATE") in ("slow", "down"):
        force(os.environ["QUANTIX_FORCE_DB_STATE"])
        print(f"[quantix] DRILL: pretending the database is {_forced}")


def start_safely(init: Callable[[], None]) -> None:
    """Runs start-up database work. If the database is unreachable the app still opens, in failsafe mode."""
    try:
        init()
    except Exception as error:  # noqa: BLE001
        print(
            f"[quantix] Database not reachable at start-up ({type(error).__name__}). Opening in failsafe mode; it will reconnect by itself."
        )
        for _ in range(TRIP_DOWN):
            _note("fail")
