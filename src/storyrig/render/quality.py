from __future__ import annotations

import re
import shutil
import subprocess
from math import isfinite
from pathlib import Path
from typing import Any

_BLACK_RE = re.compile(
    r"black_start:(?P<start>-?\d+(?:\.\d+)?)\s+"
    r"black_end:(?P<end>-?\d+(?:\.\d+)?)\s+"
    r"black_duration:(?P<duration>-?\d+(?:\.\d+)?)"
)
_BLACK_EVENT_RE = re.compile(
    r"black_(?P<kind>start|end):(?P<time>-?\d+(?:\.\d+)?)"
)
_SILENCE_RE = re.compile(
    r"(?s)silence_start:\s*(?P<start>-?\d+(?:\.\d+)?).*?"
    r"silence_end:\s*(?P<end>-?\d+(?:\.\d+)?)"
    r"\s*\|\s*silence_duration:\s*(?P<duration>-?\d+(?:\.\d+)?)"
)
_DURATION_RE = re.compile(
    r"Duration:\s*(?P<hours>\d+):(?P<minutes>\d+):(?P<seconds>\d+(?:\.\d+)?)"
)
_START_RE = re.compile(r"Duration:[^\n]*?\bstart:\s*(?P<start>-?\d+(?:\.\d+)?)")
_SILENCE_EVENT_RE = re.compile(
    r"silence_(?P<kind>start|end):\s*(?P<time>-?\d+(?:\.\d+)?)"
)
_PEAK_RE = re.compile(r"Peak level dB:\s*(?P<peak>-?\d+(?:\.\d+)?|-inf)", re.I)


def analyze_mp4_quality(
    path: str | Path,
    *,
    expect_audio: bool,
    ffmpeg_path: str | None = None,
    timeout_seconds: float = 300,
    black_min_duration: float = 0.5,
    silence_min_duration: float = 0.75,
    clipping_threshold_db: float = -0.1,
) -> dict[str, Any]:
    """Decode an MP4 and report sustained black, silence, and clipped audio.

    Findings are warnings, not automatic failures: black and silence can be
    intentional creative choices. Decode errors still fail validation.
    """
    if not isfinite(black_min_duration) or black_min_duration < 0:
        raise ValueError("black_min_duration must be finite and non-negative")
    if not isfinite(silence_min_duration) or silence_min_duration < 0:
        raise ValueError("silence_min_duration must be finite and non-negative")
    if not isfinite(clipping_threshold_db):
        raise ValueError("clipping_threshold_db must be finite")
    if not isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be finite and positive")

    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is required for production media-quality analysis.")

    command = [
        str(executable), "-hide_banner", "-nostats", "-i", str(Path(path)),
        "-vf", "blackdetect=d=0.05:pix_th=0.02",
    ]
    if expect_audio:
        command.extend([
            "-af",
            "silencedetect=noise=-50dB:d=0.05,astats=metadata=1:reset=0",
        ])
    command.extend(["-f", "null", "-"])
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"FFmpeg could not analyze production media quality: {exc}") from exc

    output = (completed.stderr or "") + "\n" + (completed.stdout or "")
    if completed.returncode != 0:
        detail = output.strip()[-2000:]
        raise RuntimeError(detail or "FFmpeg media-quality analysis failed.")

    black_segments = [
        {
            "start_seconds": float(match["start"]),
            "end_seconds": float(match["end"]),
            "duration_seconds": float(match["duration"]),
        }
        for match in _BLACK_RE.finditer(output)
        if float(match["duration"]) >= black_min_duration
    ]
    silence_segments = [
        {
            "start_seconds": float(match["start"]),
            "end_seconds": float(match["end"]),
            "duration_seconds": float(match["duration"]),
        }
        for match in _SILENCE_RE.finditer(output)
        if float(match["duration"]) >= silence_min_duration
    ]
    duration_match = _DURATION_RE.search(output)
    media_end: float | None = None
    if duration_match:
        media_duration = (
            int(duration_match["hours"]) * 3600
            + int(duration_match["minutes"]) * 60
            + float(duration_match["seconds"])
        )
        start_match = _START_RE.search(output)
        media_end = media_duration + (float(start_match["start"]) if start_match else 0.0)
        open_black_start: float | None = None
        for match in _BLACK_EVENT_RE.finditer(output):
            if match["kind"] == "start":
                open_black_start = float(match["time"])
            else:
                open_black_start = None
        if open_black_start is not None:
            trailing_duration = max(0.0, media_end - open_black_start)
            if trailing_duration >= black_min_duration:
                black_segments.append(
                    {
                        "start_seconds": open_black_start,
                        "end_seconds": media_end,
                        "duration_seconds": trailing_duration,
                    }
                )

    if expect_audio and media_end is not None:
        open_silence_start: float | None = None
        for match in _SILENCE_EVENT_RE.finditer(output):
            if match["kind"] == "start":
                open_silence_start = float(match["time"])
            else:
                open_silence_start = None
        if open_silence_start is not None:
            trailing_duration = max(0.0, media_end - open_silence_start)
            if trailing_duration >= silence_min_duration:
                silence_segments.append(
                    {
                        "start_seconds": open_silence_start,
                        "end_seconds": media_end,
                        "duration_seconds": trailing_duration,
                    }
                )
    peak_matches = list(_PEAK_RE.finditer(output)) if expect_audio else []
    peak_values = [
        float(match["peak"])
        for match in peak_matches
        if match["peak"].lower() != "-inf"
    ]
    peak_level_db = max(peak_values) if peak_values else None
    clipping_detected = (
        peak_level_db is not None and peak_level_db >= clipping_threshold_db
    )

    warnings: list[str] = []
    if expect_audio and not peak_matches:
        warnings.append("Audio peak level could not be measured.")
    if black_segments:
        warnings.append(
            f"Detected {len(black_segments)} sustained black video segment(s)."
        )
    if silence_segments:
        warnings.append(
            f"Detected {len(silence_segments)} sustained silent audio segment(s)."
        )
    if clipping_detected:
        warnings.append(
            f"Audio peak reached {peak_level_db:.2f} dBFS; clipping is likely."
        )
    return {
        "black_segments": black_segments,
        "silence_segments": silence_segments,
        "peak_level_dbfs": peak_level_db,
        "clipping_detected": clipping_detected,
        "warnings": warnings,
    }
