from __future__ import annotations

import json
import shutil
import subprocess
import time
from math import isfinite
from pathlib import Path
from typing import Any


def validate_mp4_output(
    path: str | Path,
    *,
    width: int,
    height: int,
    fps: int,
    frame_count: int,
    duration_seconds: float,
    expect_audio: bool,
    ffprobe_path: str | None = None,
    timeout_seconds: float = 120,
) -> dict[str, Any]:
    """Probe an encoded MP4 and reject incomplete or mismatched render output."""
    if width < 1 or height < 1:
        raise ValueError("width and height must be positive")
    if fps < 1:
        raise ValueError("fps must be positive")
    if frame_count < 1:
        raise ValueError("frame_count must be positive")
    if not isfinite(duration_seconds) or duration_seconds <= 0:
        raise ValueError("duration_seconds must be finite and positive")
    executable = ffprobe_path or shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("FFprobe is required to validate rendered MP4 output.")
    if not isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be finite and positive")

    source = str(Path(path))
    started = time.monotonic()
    command = [
        str(executable),
        "-v", "error",
        "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,nb_frames",
        "-of", "json",
        source,
    ]
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"FFprobe could not validate the rendered MP4: {exc}") from exc
    if completed.returncode != 0:
        detail = (completed.stderr or "").strip()[-2000:]
        raise RuntimeError(detail or "FFprobe could not read the rendered MP4.")
    try:
        metadata = json.loads(completed.stdout)
        streams = metadata["streams"]
        duration = float(metadata["format"]["duration"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError("FFprobe returned incomplete MP4 metadata.") from exc
    if not isfinite(duration) or duration <= 0:
        raise RuntimeError("FFprobe returned a non-finite or non-positive MP4 duration.")

    video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    if len(video_streams) != 1:
        raise RuntimeError(
            f"Rendered MP4 must contain exactly one video stream; found {len(video_streams)}."
        )
    video = video_streams[0]
    expected_width = width + width % 2
    expected_height = height + height % 2
    if video.get("codec_name") != "h264":
        raise RuntimeError("Rendered MP4 video codec is not H.264.")
    if (video.get("width"), video.get("height")) != (expected_width, expected_height):
        raise RuntimeError(
            "Rendered MP4 dimensions do not match the requested output: "
            f"expected {expected_width}x{expected_height}, "
            f"got {video.get('width')}x{video.get('height')}."
        )
    frame_value = video.get("nb_frames")
    try:
        actual_frames = int(frame_value) if frame_value is not None else None
    except (TypeError, ValueError):
        actual_frames = None
    if actual_frames is None:
        # MP4 normally carries nb_frames in its sample table. Only decode/count
        # packets when the container does not expose that cheap metadata field.
        remaining_timeout = timeout_seconds - (time.monotonic() - started)
        if remaining_timeout <= 0:
            raise RuntimeError("FFprobe frame-count fallback exceeded its timeout.")
        count_command = [
            str(executable),
            "-v", "error",
            "-count_frames",
            "-show_entries",
            "stream=codec_type,nb_read_frames",
            "-of", "json",
            source,
        ]
        try:
            counted = subprocess.run(
                count_command,
                check=False,
                capture_output=True,
                text=True,
                timeout=remaining_timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(
                f"FFprobe could not count rendered video frames: {exc}"
            ) from exc
        if counted.returncode != 0:
            detail = (counted.stderr or "").strip()[-2000:]
            raise RuntimeError(detail or "FFprobe could not count rendered video frames.")
        try:
            counted_streams = json.loads(counted.stdout)["streams"]
            counted_video = next(
                item for item in counted_streams if item.get("codec_type") == "video"
            )
            frame_value = counted_video["nb_read_frames"]
        except (KeyError, TypeError, ValueError, StopIteration, json.JSONDecodeError) as exc:
            raise RuntimeError("FFprobe could not count the rendered video frames.") from exc
        try:
            actual_frames = int(frame_value)
        except (TypeError, ValueError) as exc:
            raise RuntimeError("FFprobe returned an invalid rendered frame count.") from exc
    if actual_frames != frame_count:
        raise RuntimeError(
            f"Rendered MP4 frame count mismatch: expected {frame_count}, got {actual_frames}."
        )
    tolerance = max(0.15, 1.0 / fps)
    if abs(duration - duration_seconds) > tolerance:
        raise RuntimeError(
            f"Rendered MP4 duration mismatch: expected {duration_seconds:.3f}s, "
            f"got {duration:.3f}s."
        )
    if expect_audio and not audio_streams:
        raise RuntimeError("Rendered MP4 is missing its expected audio stream.")
    if not expect_audio and audio_streams:
        raise RuntimeError("Rendered MP4 unexpectedly contains an audio stream.")
    return {
        "duration_seconds": duration,
        "frame_count": actual_frames,
        "width": int(video["width"]),
        "height": int(video["height"]),
        "audio_stream_count": len(audio_streams),
    }
