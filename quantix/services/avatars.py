import io
import secrets
from pathlib import Path

import reflex as rx
from PIL import Image, ImageSequence, UnidentifiedImageError

from . import storage

MAX_BYTES = 4 * 1024 * 1024
SIZE = 320


def save_avatar(user_id: int, raw: bytes) -> str:
    """Validates and re-encodes an uploaded picture; returns the stored relative path."""
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Pick an image smaller than 4 MB.")
    try:
        image = Image.open(io.BytesIO(raw))
        image.verify()
        image = Image.open(io.BytesIO(raw))
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("That file is not a valid image.") from error
    if image.format not in ("JPEG", "PNG", "WEBP", "GIF"):
        raise ValueError("Use a JPG, PNG, GIF or WEBP image.")
    folder = Path(rx.get_upload_dir()) / "avatars"
    folder.mkdir(parents=True, exist_ok=True)
    if image.format == "GIF":
        return _keep(_save_gif(image, folder, user_id), folder)
    image = image.convert("RGB")
    side = min(image.size)
    left, top = (image.width - side) // 2, (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side)).resize((SIZE, SIZE))
    name = f"{user_id}-{secrets.token_hex(8)}.jpg"
    image.save(folder / name, "JPEG", quality=88)
    return _keep(f"avatars/{name}", folder)


def _keep(stored: str, folder: Path) -> str:
    """Sends the saved picture to durable storage when it is set up and returns what to store."""
    if not storage.enabled():
        return stored
    return storage.keep(folder / Path(stored).name, "avatars")


MAX_FRAMES = 120


def _save_gif(image: Image.Image, folder: Path, user_id: int) -> str:
    """Square-crops every frame and keeps the animation."""
    frames, durations = [], []
    for index, frame in enumerate(ImageSequence.Iterator(image)):
        if index >= MAX_FRAMES:
            break
        rgba = frame.convert("RGBA")
        side = min(rgba.size)
        left, top = (rgba.width - side) // 2, (rgba.height - side) // 2
        frames.append(
            rgba.crop((left, top, left + side, top + side)).resize((SIZE, SIZE))
        )
        durations.append(frame.info.get("duration", 80))
    name = f"{user_id}-{secrets.token_hex(8)}.gif"
    frames[0].save(
        folder / name,
        "GIF",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        disposal=2,
    )
    return f"avatars/{name}"
