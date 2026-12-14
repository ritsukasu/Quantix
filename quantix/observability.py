"""Logging, health probes and metrics. Probes answer before the app does any work, so an orchestrator can trust them."""

import asyncio
import hmac
import json
import logging
import os
import resource
import sys
import time
import uuid

from . import health

STARTED = time.time()
SLOW_REQUEST_MS = float(os.getenv("QUANTIX_SLOW_REQUEST_MS", "1500"))
QUIET = (
    "/ping",
    "/healthz",
    "/readyz",
    "/metrics",
    "/assets/",
    "/_next/",
    "/favicon",
    "/_upload",
    "/_event",
)
_BASE = set(vars(logging.LogRecord("", 0, "", 0, "", (), None))) | {
    "message",
    "asctime",
    "taskName",
}
counters = {"requests": 0, "errors": 0, "slow": 0}
log = logging.getLogger("quantix.http")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created))
            + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            **{k: v for k, v in vars(record).items() if k not in _BASE},
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str, ensure_ascii=False)


def configure_logging() -> None:
    """QUANTIX_LOG_FORMAT=json for log collectors, QUANTIX_LOG_LEVEL=DEBUG|INFO|WARNING."""
    root = logging.getLogger("quantix")
    if root.handlers:
        return
    handler = logging.StreamHandler(sys.stdout)
    if os.getenv("QUANTIX_LOG_FORMAT", "text").lower() == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s")
        )
    root.addHandler(handler)
    root.setLevel(os.getenv("QUANTIX_LOG_LEVEL", "INFO").upper())
    root.propagate = False


def _database_ok() -> bool:
    from sqlalchemy import text

    from .db import engine

    try:
        with engine.connect().execution_options(qx_probe=True) as conn:
            conn.execute(text("select 1"))
        return True
    except Exception:  # noqa: BLE001 - any failure means not ready
        return False


async def _redis_ok() -> bool | None:
    import reflex as rx

    url = rx.config.get_config().redis_url
    if not url:
        return None
    try:
        from redis.asyncio import Redis

        client = Redis.from_url(url, socket_connect_timeout=2, socket_timeout=2)
        try:
            return bool(await client.ping())
        finally:
            await client.aclose()
    except Exception:  # noqa: BLE001
        return False


async def readiness() -> tuple[int, dict]:
    state = health.status()
    database = (
        "down"
        if state == "down"
        else ("ok" if await asyncio.to_thread(_database_ok) else "down")
    )
    redis = await _redis_ok()
    ready = database == "ok" and redis is not False
    body = {
        "status": "ready" if ready else "unavailable",
        "database": database,
        "failsafe": state,
    }
    if redis is not None:
        body["redis"] = "ok" if redis else "down"
    return (200 if ready else 503), body


def metrics_text() -> str:
    from . import services

    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    lines = {
        "quantix_uptime_seconds": round(time.time() - STARTED),
        "quantix_http_requests_total": counters["requests"],
        "quantix_http_errors_total": counters["errors"],
        "quantix_http_slow_requests_total": counters["slow"],
        "quantix_admin_tabs_open": len(services.live.active_tokens()),
        "quantix_database_failsafe": {"ok": 0, "slow": 1, "down": 2}[health.status()],
        "quantix_process_peak_memory_kb": rss_kb,
    }
    return "".join(f"{name} {value}\n" for name, value in lines.items())


class Observability:
    """Outermost ASGI layer: health probes, optional metrics, a request id and one log line per page or API call."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        if path == "/healthz":
            return await self._json(
                send,
                200,
                {"status": "alive", "uptime_seconds": round(time.time() - STARTED)},
            )
        if path == "/readyz":
            code, body = await readiness()
            return await self._json(send, code, body)
        if path == "/metrics":
            return await self._metrics(scope, send)

        request_id = (
            dict(scope.get("headers") or []).get(b"x-request-id", b"").decode()[:64]
            or uuid.uuid4().hex[:12]
        )
        began = time.perf_counter()
        status = 500

        async def tracked(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message["headers"] = [
                    *message.get("headers", []),
                    (b"x-request-id", request_id.encode()),
                ]
            await send(message)

        try:
            await self.app(scope, receive, tracked)
        finally:
            took = (time.perf_counter() - began) * 1000
            counters["requests"] += 1
            counters["errors"] += status >= 500
            counters["slow"] += took > SLOW_REQUEST_MS
            if status >= 500 or took > SLOW_REQUEST_MS or not path.startswith(QUIET):
                level = (
                    logging.ERROR
                    if status >= 500
                    else logging.WARNING
                    if took > SLOW_REQUEST_MS
                    else logging.INFO
                )
                log.log(
                    level,
                    "%s %s %s %.0fms",
                    scope.get("method", ""),
                    path,
                    status,
                    took,
                    extra={
                        "request_id": request_id,
                        "status": status,
                        "duration_ms": round(took),
                    },
                )

    @staticmethod
    async def _json(send, code: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        await send(
            {
                "type": "http.response.start",
                "status": code,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"cache-control", b"no-store"),
                    (b"content-length", str(len(payload)).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": payload})

    async def _metrics(self, scope, send) -> None:
        token = os.getenv("QUANTIX_METRICS_TOKEN", "")
        sent = (
            dict(scope.get("headers") or [])
            .get(b"authorization", b"")
            .decode()
            .removeprefix("Bearer ")
        )
        if not token or not hmac.compare_digest(sent, token):
            return await self._json(send, 404, {"detail": "Not Found"})
        payload = metrics_text().encode()
        await send(
            {
                "type": "http.response.start",
                "status": 200,
                "headers": [
                    (b"content-type", b"text/plain; version=0.0.4"),
                    (b"cache-control", b"no-store"),
                ],
            }
        )
        await send({"type": "http.response.body", "body": payload})
