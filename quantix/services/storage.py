"""Durable file storage in Supabase Storage.

Active when SUPABASE_URL and SUPABASE_SERVICE_KEY are set; files are then stored in a public bucket and
referenced by full URL. Otherwise files stay on the app's local disk (fine for development).
"""

import mimetypes
import os
import threading
from pathlib import Path

import httpx

BUCKET = os.getenv("SUPABASE_BUCKET", "quantix-uploads")
TIMEOUT = 120.0
_ready = threading.Event()


class StorageError(ValueError):
    pass


def enabled() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_SERVICE_KEY"))


def _base() -> str:
    return os.environ["SUPABASE_URL"].rstrip("/")


def _headers() -> dict[str, str]:
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return {"Authorization": f"Bearer {key}", "apikey": key}


def public_url(path: str) -> str:
    return f"{_base()}/storage/v1/object/public/{BUCKET}/{path}"


def _ensure_bucket() -> None:
    if _ready.is_set():
        return
    reply = httpx.post(
        f"{_base()}/storage/v1/bucket",
        headers=_headers(),
        json={"id": BUCKET, "name": BUCKET, "public": True},
        timeout=TIMEOUT,
    )
    if (
        reply.status_code >= 400
        and "already exists" not in reply.text
        and reply.status_code != 409
    ):
        raise StorageError("The file storage is not reachable. Try again in a moment.")
    _ready.set()


def put_bytes(path: str, data: bytes, content_type: str | None = None) -> str:
    """Uploads bytes and returns their public URL."""
    try:
        _ensure_bucket()
        reply = httpx.post(
            f"{_base()}/storage/v1/object/{BUCKET}/{path}",
            headers={
                **_headers(),
                "Content-Type": content_type
                or mimetypes.guess_type(path)[0]
                or "application/octet-stream",
                "x-upsert": "true",
                "cache-control": "max-age=31536000",
            },
            content=data,
            timeout=TIMEOUT,
        )
    except httpx.HTTPError as error:
        raise StorageError(
            "The file storage is not reachable. Try again in a moment."
        ) from error
    if reply.status_code >= 400:
        raise StorageError("The file could not be saved. Try again in a moment.")
    return public_url(path)


def keep(local: Path, folder: str) -> str:
    """Moves a saved file to durable storage when enabled. Returns a URL, or the file name if kept locally."""
    if not enabled():
        return local.name
    url = put_bytes(f"{folder}/{local.name}", local.read_bytes())
    local.unlink(missing_ok=True)
    return url
