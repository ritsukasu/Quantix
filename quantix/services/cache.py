"""Short-lived shared cache, cleared on every commit."""

import time
from collections.abc import Callable
from threading import Lock
from typing import Any

from sqlalchemy import event
from sqlmodel import Session

TTL_SECONDS = 1.5
_store: dict[Any, tuple[float, Any]] = {}
_lock = Lock()


def cached(key: Any, build: Callable[[], Any]) -> Any:
    with _lock:
        hit = _store.get(key)
        if hit and time.monotonic() - hit[0] < TTL_SECONDS:
            return hit[1]
    value = build()
    with _lock:
        _store[key] = (time.monotonic(), value)
    return value


_slow: dict[Any, tuple[float, Any]] = {}


def cached_for(key: Any, ttl: float, build: Callable[[], Any]) -> Any:
    """For rarely-changing data (vouchers): survives unrelated commits, dropped by invalidate()."""
    with _lock:
        hit = _slow.get(key)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
    value = build()
    with _lock:
        _slow[key] = (time.monotonic(), value)
    return value


def invalidate(key: Any) -> None:
    with _lock:
        _slow.pop(key, None)


_version = 0


def version() -> int:
    """Bumps on every commit made by this process. Pollers skip the database while it is unchanged."""
    return _version


def clear(*_args) -> None:
    global _version
    with _lock:
        _store.clear()
        _version += 1


event.listen(Session, "after_commit", clear)
