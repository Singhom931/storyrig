from __future__ import annotations

import math
import shutil
import struct
import subprocess
import wave

import pytest

from storyrig.render.audio_mix import build_audio_filter_graph
from storyrig.render.scene_svg import AudioTrack


def _write_tone(path, *, amplitude: float = 0.25) -> None:
    sample_rate = 48_000
    samples = [
        round(32767 * amplitude * math.sin(2 * math.pi * 440 * index / sample_rate))
        for index in range(sample_rate // 2)
    ]
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def _rms(path, *, start_seconds: float, duration_seconds: float) -> float:
    with wave.open(str(path), "rb") as audio:
        sample_rate = audio.getframerate()
        audio.setpos(round(start_seconds * sample_rate))
        sample_count = round(duration_seconds * sample_rate)
        samples = struct.unpack(
            f"<{sample_count}h", audio.readframes(sample_count)
        )
    return math.sqrt(sum(sample * sample for sample in samples) / len(samples))


def test_delayed_dialogue_tracks_keep_the_same_level_over_time(tmp_path):
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("FFmpeg is required for the audio mix integration check.")

    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    output = tmp_path / "mixed.wav"
    _write_tone(first)
    _write_tone(second)
    graph = build_audio_filter_graph(
        [
            AudioTrack(file=first.name, role="dialogue"),
            AudioTrack(file=second.name, role="dialogue", start_seconds=0.5),
        ],
        first_input_index=0,
    )

    subprocess.run(
        [
            ffmpeg,
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(first),
            "-i",
            str(second),
            "-filter_complex",
            graph,
            "-map",
            "[aout]",
            "-c:a",
            "pcm_s16le",
            str(output),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )

    early_rms = _rms(output, start_seconds=0.05, duration_seconds=0.4)
    late_rms = _rms(output, start_seconds=0.55, duration_seconds=0.4)
    assert late_rms == pytest.approx(early_rms, rel=0.03)
