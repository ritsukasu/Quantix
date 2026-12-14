"""Production entry point: serves the pre-built frontend and the backend from one port with little memory."""

import os
from pathlib import Path
from urllib.parse import urlparse

from reflex.utils import exec as reflex_exec
from reflex_base import constants

PLACEHOLDER_HOST = "quantixapihost.invalid"
TEXT_SUFFIXES = {".html", ".js", ".json", ".css", ".txt", ".map"}


def public_host() -> str | None:
    url = os.getenv("REFLEX_API_URL") or os.getenv("RENDER_EXTERNAL_URL") or ""
    host = urlparse(url).netloc or os.getenv("RENDER_EXTERNAL_HOSTNAME", "")
    return host if host and host != PLACEHOLDER_HOST else None


def point_frontend_at(host: str) -> None:
    root = Path(".web/build/client")
    for path in root.rglob("*"):
        if path.suffix in {".gz", ".br"}:
            path.unlink()
        elif path.suffix in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
            if PLACEHOLDER_HOST in text:
                path.write_text(text.replace(PLACEHOLDER_HOST, host), encoding="utf-8")


host = public_host()
if host:
    point_frontend_at(host)
    os.environ["REFLEX_API_URL"] = f"https://{host}"

os.environ.setdefault("REFLEX_ENV_MODE", "prod")
reflex_exec.run_backend_prod(
    "0.0.0.0",
    int(os.getenv("PORT", "10000")),
    constants.LogLevel.INFO,
    mount_frontend_compiled_app=True,
)
