"""Registry of open admin tabs. It lives in memory: it is temporary by nature and a database
round trip for it would only slow the app down."""

import time

STALE_SECONDS = 600
_seen: dict[str, float] = {}


def register(token: str) -> None:
    if token:
        _seen[token] = time.monotonic()


def active_tokens() -> list[str]:
    cutoff = time.monotonic() - STALE_SECONDS
    for token in [t for t, at in _seen.items() if at < cutoff]:
        _seen.pop(token, None)
    return list(_seen)


def forget(token: str) -> None:
    _seen.pop(token, None)
