from __future__ import annotations

import hashlib
import math
import re
import wave
from pathlib import Path

_SAMPLE_RATE = 22_050
_MAX_DURATION_SECONDS = 900
_NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_MINOR_WORDS = {
    "dark", "mystery", "danger", "fear", "sad", "grief", "haunted",
    "lonely", "tragic", "battle", "loss", "storm", "threat",
}
_MAJOR_WORDS = {"hope", "hopeful", "joy", "triumph", "wonder", "bright", "celebration"}


def _midi_frequency(note: int) -> float:
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


def _story_text(title: str, tone: str, scenes: list[object]) -> str:
    parts = [title, tone]
    for scene in scenes:
        parts.extend(
            str(getattr(scene, field, "") or "")
            for field in ("title", "summary", "dramatic_purpose")
        )
    return " ".join(parts)


def generate_story_soundtrack(
    *,
    title: str,
    tone: str,
    scenes: list[object],
    duration_seconds: float,
    output_path: str | Path,
) -> dict[str, object]:
    """Render a deterministic, original cinematic underscore as a stereo WAV.

    The score is synthesized from oscillators and a story-derived harmonic plan.
    It uses no samples, external services, or copyrighted melodies.
    """
    if not math.isfinite(duration_seconds) or not 1 <= duration_seconds <= _MAX_DURATION_SECONDS:
        raise ValueError(
            f"Procedural soundtrack duration must be between 1 and {_MAX_DURATION_SECONDS} seconds."
        )
    if not scenes:
        raise ValueError("At least one scene is required to compose a soundtrack.")

    story_text = _story_text(title, tone, scenes)
    story_words = set(re.findall(r"[a-z]+", story_text.casefold()))
    tone_words = set(re.findall(r"[a-z]+", tone.casefold()))
    digest = hashlib.sha256(story_text.encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "big")
    if tone_words.intersection(_MINOR_WORDS):
        mood = "minor"
    elif tone_words.intersection(_MAJOR_WORDS):
        mood = "major"
    elif story_words.intersection(_MINOR_WORDS):
        mood = "minor"
    else:
        mood = "major"
    root = seed % 12
    bpm = 82 + seed % 23
    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    if mood == "minor":
        progression = ((0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17))
        scale = (0, 2, 3, 5, 7, 8, 10)
    else:
        progression = ((0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12))
        scale = (0, 2, 4, 5, 7, 9, 11)

    chord_notes = [
        tuple(_midi_frequency(60 + root + interval) for interval in chord)
        for chord in progression
    ]
    bass_notes = [
        _midi_frequency(36 + root + chord[0]) for chord in progression
    ]
    melody_notes = [
        _midi_frequency(72 + root + degree) for degree in scale
    ]
    frame_count = int(round(duration_seconds * _SAMPLE_RATE))
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")

    with wave.open(str(temporary), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(_SAMPLE_RATE)
        chunk_frames = 4096
        for chunk_start in range(0, frame_count, chunk_frames):
            block = bytearray()
            chunk_end = min(frame_count, chunk_start + chunk_frames)
            for frame_index in range(chunk_start, chunk_end):
                time_seconds = frame_index / _SAMPLE_RATE
                beat_index = int(time_seconds / beat_seconds)
                beat_phase = (time_seconds / beat_seconds) - beat_index
                bar_index = int(time_seconds / bar_seconds)
                chord_index = bar_index % len(progression)
                frequencies = chord_notes[chord_index]

                pad = sum(
                    math.sin(2 * math.pi * frequency * time_seconds + phase)
                    for frequency, phase in zip(frequencies, (0.0, 0.018, -0.014), strict=True)
                ) * 0.045
                pad += math.sin(
                    2 * math.pi * (frequencies[0] * 0.5) * time_seconds
                ) * 0.028

                bass_envelope = math.exp(-beat_phase * 5.5)
                bass = math.sin(
                    2 * math.pi * bass_notes[chord_index] * time_seconds
                ) * 0.10 * bass_envelope

                subdivision = int((time_seconds % beat_seconds) / (beat_seconds / 2))
                arp_index = (beat_index * 2 + subdivision) % 3
                arp_phase = (time_seconds % (beat_seconds / 2)) / (beat_seconds / 2)
                arp_envelope = math.exp(-arp_phase * 4.2)
                arp = math.sin(
                    2 * math.pi * frequencies[arp_index] * 2 * time_seconds
                ) * 0.045 * arp_envelope

                melody_step = (beat_index // 2 + chord_index + (seed >> 8) % 7) % len(scale)
                melody_active = beat_index % 2 == 0
                melody = 0.0
                if melody_active:
                    melody_frequency = melody_notes[melody_step]
                    melody_envelope = math.exp(-beat_phase * 3.2)
                    melody = math.sin(
                        2 * math.pi * melody_frequency * time_seconds
                    ) * 0.032 * melody_envelope

                fade_in = min(1.0, time_seconds / 2.5)
                remaining = duration_seconds - time_seconds
                fade_out = min(1.0, remaining / 3.5)
                envelope = min(fade_in, fade_out)
                sample = (pad + bass + arp + melody) * envelope
                left = max(-1.0, min(1.0, sample * 0.96))
                right = max(-1.0, min(1.0, (pad + bass + arp * 0.92 + melody * 1.04) * envelope))
                block.extend(int(left * 32767).to_bytes(2, "little", signed=True))
                block.extend(int(right * 32767).to_bytes(2, "little", signed=True))
            audio.writeframesraw(block)

    temporary.replace(destination)
    return {
        "file": str(destination),
        "duration_seconds": duration_seconds,
        "sample_rate": _SAMPLE_RATE,
        "channels": 2,
        "mood": mood,
        "key": f"{_NOTE_NAMES[root]} {'minor' if mood == 'minor' else 'major'}",
        "tempo_bpm": bpm,
        "generator": "storyrig-procedural-v1",
    }
