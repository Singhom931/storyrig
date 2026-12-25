from __future__ import annotations

import shutil
import struct
import subprocess
from pathlib import Path
from typing import Any


def generate_audio_waveform(
    audio_path: Path,
    *,
    ffmpeg_path: str | None = None,
    sample_count: int = 160,
    max_duration_seconds: int = 120,
    timeout_seconds: float = 15,
) -> dict[str, Any]:
    """Decode a bounded mono preview and return normalized peak buckets."""
    if not 16 <= sample_count <= 512:
        raise ValueError("sample_count must be between 16 and 512")
    if not 1 <= max_duration_seconds <= 120:
        raise ValueError("max_duration_seconds must be between 1 and 120")
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if executable is None:
        raise RuntimeError("FFmpeg is not installed; audio waveform preview is unavailable.")
    try:
        result = subprocess.run(
            [
                executable, "-nostdin", "-v", "error", "-i", str(audio_path),
                "-t", str(max_duration_seconds), "-vn", "-ac", "1", "-ar", "4000",
                "-f", "s16le", "pipe:1",
            ],
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError("Audio waveform decoding exceeded its time limit.") from exc
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace")[:300]
        raise ValueError(f"FFmpeg could not decode this audio file: {detail}")
    pcm = result.stdout
    sample_total = len(pcm) // 2
    if sample_total == 0:
        raise ValueError("The audio file contains no decodable samples.")
    peaks: list[float] = []
    for bucket in range(sample_count):
        start = bucket * sample_total // sample_count
        end = (bucket + 1) * sample_total // sample_count
        if start == end:
            peaks.append(0.0)
            continue
        peak = max(
            abs(value[0]) for value in struct.iter_unpack("<h", pcm[start * 2:end * 2])
        )
        peaks.append(round(peak / 32768, 4))
    return {
        "sample_rate": 4000,
        "duration_seconds": round(sample_total / 4000, 3),
        "peaks": peaks,
        "truncated": sample_total >= max_duration_seconds * 4000,
    }
