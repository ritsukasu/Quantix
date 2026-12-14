"""Saving photos and videos that customers attach to reviews."""

import asyncio
from pathlib import Path
from uuid import uuid4

import reflex as rx

from .. import services
from ..schemas import MediaView
from ..services.media import CONVERT, normalize_video

MEDIA_TYPES = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
    ".gif": "image",
    ".mp4": "video",
    ".webm": "video",
    ".mov": "video",
}
MAX_IMAGE_BYTES, MAX_VIDEO_BYTES = 5 * 2**20, 25 * 2**20


async def store_uploads(
    files: list[rx.UploadFile], room: int
) -> tuple[list[MediaView], list[str]]:
    """Saves accepted photos and videos to the upload folder. Returns the saved files and any problems."""
    saved: list[MediaView] = []
    problems: list[str] = []
    folder = rx.get_upload_dir()
    for file in files:
        if len(saved) >= room:
            problems.append(f"You can attach up to {services.reviews.MAX_MEDIA} files.")
            break
        suffix = Path(file.filename or "").suffix.lower()
        kind = MEDIA_TYPES.get(suffix)
        if kind is None:
            problems.append(f"{file.filename}: only photos and videos are allowed.")
            continue
        data = await file.read()
        limit = MAX_IMAGE_BYTES if kind == "image" else MAX_VIDEO_BYTES
        if len(data) > limit:
            problems.append(f"{file.filename} is too large ({limit // 2**20} MB max).")
            continue
        name = f"{uuid4().hex}{suffix}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
        if kind == "video":
            ready = await asyncio.to_thread(normalize_video, folder / name)
            if ready.suffix.lower() in CONVERT and not ready.stem.endswith("-web"):
                problems.append(
                    "Video saved, but its sound could not be prepared. Install ffmpeg (pip install -r requirements.txt) and upload again."
                )
            name = ready.name
        try:
            name = await asyncio.to_thread(
                services.storage.keep, folder / name, "reviews"
            )
        except services.storage.StorageError as error:
            problems.append(str(error))
            continue
        saved.append(MediaView(services.reviews.media_url(name), kind, name))
    return saved, problems
