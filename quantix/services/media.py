"""Makes uploaded videos play everywhere: H.264 video with plain AAC-LC stereo audio in an MP4."""

import re
import subprocess
from pathlib import Path

CONVERT = {".mp4", ".mov", ".m4v"}
TIMEOUT_SECONDS = 180


def _ffmpeg() -> str | None:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        import shutil

        return shutil.which("ffmpeg")


def _is_h264(exe: str, source: Path) -> bool:
    info = subprocess.run(
        [exe, "-hide_banner", "-i", str(source)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return re.search(r"Video:\s*h264", info.stderr) is not None


def normalize_video(source: Path) -> Path:
    """Returns the playable file. Falls back to the original when ffmpeg is missing or fails."""
    if source.suffix.lower() not in CONVERT:
        return source
    exe = _ffmpeg()
    if exe is None:
        return source
    target = source.with_name(source.stem + "-web.mp4")
    try:
        video = (
            ["-c:v", "copy"]
            if _is_h264(exe, source)
            else [
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "26",
                "-pix_fmt",
                "yuv420p",
            ]
        )
        command = [
            exe,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            *video,
            "-c:a",
            "aac",
            "-profile:a",
            "aac_low",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(target),
        ]
        done = subprocess.run(command, capture_output=True, timeout=TIMEOUT_SECONDS)
        if done.returncode != 0 or not target.exists() or target.stat().st_size == 0:
            target.unlink(missing_ok=True)
            return source
    except (subprocess.SubprocessError, OSError):
        target.unlink(missing_ok=True)
        return source
    source.unlink(missing_ok=True)
    return target
