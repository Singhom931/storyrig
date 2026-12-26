from __future__ import annotations

import hashlib
import math
import re
import tempfile
import wave
from pathlib import Path

_SAMPLE_RATE = 22_050
_MAX_DURATION_SECONDS = 900
_NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_MINOR_WORDS = {
    "dark", "mystery", "danger", "fear", "sad", "grief", "haunted",
    "lonely", "tragic", "battle", "loss", "storm", "threat", "afraid", "scared", "terrified",
}
_MAJOR_WORDS = {"hope", "hopeful", "joy", "triumph", "wonder", "bright", "celebration"}
_HIGH_ENERGY_WORDS = {
    "action", "attack", "battle", "chase", "danger", "fight", "panic",
    "pursuit", "race", "run", "storm", "urgent", "war", "chasing", "screaming",
}
_LOW_ENERGY_WORDS = {
    "calm", "dawn", "dream", "gentle", "peace", "quiet", "reflect",
    "rest", "soft", "still", "whisper",
}


def _midi_frequency(note: int) -> float:
    return 440.0 * (2.0 ** ((note - 69) / 12.0))



def _scene_sample(
    plan: dict[str, object],
    *,
    time_seconds: float,
    beat_seconds: float,
    bar_seconds: float,
    seed: int,
    scene_index: int,
) -> float:
    """Render one arrangement layer stack at a point in the score."""
    local_time = time_seconds - float(plan["start"])
    intensity = float(plan["intensity"])
    chord_notes = plan["chords"]
    bass_notes = plan["bass"]
    melody_notes = plan["melody"]
    beat_index = int(time_seconds / beat_seconds)
    beat_phase = (time_seconds / beat_seconds) - beat_index
    local_bar_index = int(local_time / bar_seconds)
    chord_index = (local_bar_index + scene_index) % 4
    frequencies = chord_notes[chord_index]

    pad = sum(
        math.sin(2 * math.pi * frequency * time_seconds + phase)
        for frequency, phase in zip(
            frequencies, (0.0, 0.018, -0.014), strict=True
        )
    ) * 0.045 * intensity
    pad += math.sin(
        2 * math.pi * (frequencies[0] * 0.5) * time_seconds
    ) * 0.028 * intensity

    bass = 0.0
    arp = 0.0
    pulse = 0.0
    if intensity >= 0.75:
        bass_envelope = math.exp(-beat_phase * 5.5)
        bass = math.sin(
            2 * math.pi * bass_notes[chord_index] * time_seconds
        ) * 0.10 * intensity * bass_envelope

        subdivision_length = beat_seconds / (
            2 if intensity >= 1.0 else 1
        )
        subdivision = int(
            (time_seconds % beat_seconds) / subdivision_length
        )
        arp_index = (
            beat_index * (2 if intensity >= 1.0 else 1) + subdivision
        ) % 3
        arp_phase = (time_seconds % subdivision_length) / subdivision_length
        arp_envelope = math.exp(-arp_phase * 4.2)
        arp = math.sin(
            2 * math.pi * frequencies[arp_index] * 2 * time_seconds
        ) * 0.045 * intensity * arp_envelope

    if intensity >= 1.0:
        pulse = math.sin(2 * math.pi * 48 * time_seconds) * (
            0.055 * math.exp(-beat_phase * 18)
        )

    melody_step = (
        beat_index // 2 + chord_index + (seed >> 8) % 7
    ) % len(melody_notes)
    melody_active = beat_index % (1 if intensity >= 1.0 else 2) == 0
    melody = 0.0
    if melody_active:
        melody_frequency = melody_notes[melody_step]
        melody_envelope = math.exp(-beat_phase * 3.2)
        melody_level = 0.022 if intensity < 0.75 else 0.032
        melody = math.sin(
            2 * math.pi * melody_frequency * time_seconds
        ) * melody_level * intensity * melody_envelope

    character_motifs = plan["character_motifs"]
    motif_sample = 0.0
    local_half_beats = local_time / (beat_seconds * 0.5)
    motif_step = int(local_half_beats) % 4
    motif_phase = local_half_beats - int(local_half_beats)
    motif_envelope = math.exp(-motif_phase * 4.5)
    for motif in character_motifs.values():
        motif_frequency = _midi_frequency(motif[motif_step])
        motif_sample += (
            math.sin(2 * math.pi * motif_frequency * time_seconds)
            * 0.014
            * intensity
            * motif_envelope
        )

    return pad + bass + arp + pulse + melody + motif_sample

def _character_motif(character_id: str, *, root: int, scale: tuple[int, ...]) -> tuple[int, ...]:
    """Create a stable four-note identity motif for one story character."""
    digest = hashlib.sha256(character_id.encode("utf-8")).digest()
    return tuple(
        76 + root + scale[digest[index] % len(scale)]
        for index in range(4)
    )


def _note_label(note: int) -> str:
    return f"{_NOTE_NAMES[note % 12]}{note // 12 - 1}"


def _scene_audio_text(scene: object) -> str:
    """Collect authored scene material that can meaningfully direct the score."""
    parts = [
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose")
    ]
    parts.extend(
        str(getattr(line, "text", "") or "")
        for line in (getattr(scene, "dialogue", []) or [])
    )
    for action in getattr(scene, "actions", []) or []:
        parts.extend(
            str(getattr(action, field, "") or "")
            for field in ("motion", "description", "prop_action")
        )
    return " ".join(parts)


def _story_text(title: str, tone: str, scenes: list[object]) -> str:
    return " ".join([title, tone, *(_scene_audio_text(scene) for scene in scenes)])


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
        overall_mood = "minor"
    elif tone_words.intersection(_MAJOR_WORDS):
        overall_mood = "major"
    elif story_words.intersection(_MINOR_WORDS):
        overall_mood = "minor"
    else:
        overall_mood = "major"

    root = seed % 12
    bpm = 82 + seed % 23
    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    progressions = {
        "minor": ((0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)),
        "major": ((0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)),
    }
    scales = {
        "minor": (0, 2, 3, 5, 7, 8, 10),
        "major": (0, 2, 4, 5, 7, 9, 11),
    }

    raw_durations = [
        getattr(scene, "duration_seconds", None) for scene in scenes
    ]
    if all(
        isinstance(value, (int, float))
        and math.isfinite(value)
        and value > 0
        for value in raw_durations
    ):
        duration_total = sum(raw_durations)
        scene_durations = [
            duration_seconds * float(value) / duration_total
            for value in raw_durations
        ]
    else:
        scene_durations = [duration_seconds / len(scenes)] * len(scenes)

    scene_plans: list[dict[str, object]] = []
    section_metadata: list[dict[str, object]] = []
    scene_start = 0.0
    for scene_index, (scene, scene_duration) in enumerate(
        zip(scenes, scene_durations, strict=True)
    ):
        scene_text = _scene_audio_text(scene)
        scene_words = set(re.findall(r"[a-z]+", scene_text.casefold()))
        if scene_words.intersection(_MINOR_WORDS):
            scene_mood = "minor"
        elif scene_words.intersection(_MAJOR_WORDS):
            scene_mood = "major"
        else:
            scene_mood = overall_mood

        if scene_words.intersection(_HIGH_ENERGY_WORDS):
            intensity = 1.25
        elif scene_words.intersection(_LOW_ENERGY_WORDS):
            intensity = 0.58
        else:
            intensity = 0.86

        progression = progressions[scene_mood]
        scale = scales[scene_mood]
        chord_notes = [
            tuple(
                _midi_frequency(60 + root + interval)
                for interval in chord
            )
            for chord in progression
        ]
        bass_notes = [
            _midi_frequency(36 + root + chord[0])
            for chord in progression
        ]
        melody_notes = [
            _midi_frequency(72 + root + degree) for degree in scale
        ]
        character_ids = sorted(
            {
                str(character_id)
                for character_id in (getattr(scene, "character_ids", []) or [])
                if str(character_id).strip()
            }
        )[:3]
        character_motifs = {
            character_id: _character_motif(
                character_id, root=root, scale=scale
            )
            for character_id in character_ids
        }
        motif_metadata = [
            {
                "character_id": character_id,
                "notes": [
                    _note_label(note) for note in character_motifs[character_id]
                ],
            }
            for character_id in character_ids
        ]
        instruments = (
            ["warm_pad", "soft_melody"]
            if intensity < 0.75
            else ["warm_pad", "bass", "plucked_arp", "melody"]
        )
        if character_ids:
            instruments.append("character_leitmotif")
        if intensity >= 1.0:
            instruments.extend(["rhythmic_arp", "low_pulse"])
        transition_seconds = (
            0.0 if scene_index == 0 else min(1.25, scene_duration * 0.5)
        )
        scene_plans.append(
            {
                "start": scene_start,
                "end": scene_start + scene_duration,
                "mood": scene_mood,
                "intensity": intensity,
                "instruments": instruments,
                "character_motifs": character_motifs,
                "transition_seconds": transition_seconds,
                "chords": chord_notes,
                "bass": bass_notes,
                "melody": melody_notes,
            }
        )
        section_metadata.append(
            {
                "scene_id": str(getattr(scene, "scene_id", scene_index)),
                "title": str(getattr(scene, "title", f"Scene {scene_index + 1}")),
                "start_seconds": round(scene_start, 3),
                "end_seconds": round(scene_start + scene_duration, 3),
                "mood": scene_mood,
                "intensity": intensity,
                "instruments": instruments,
                "character_motifs": motif_metadata,
                "transition_seconds": round(transition_seconds, 3),
            }
        )
        scene_start += scene_duration

    frame_count = int(round(duration_seconds * _SAMPLE_RATE))
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # A fixed ".tmp" name lets concurrent workflow workers overwrite or
    # replace one another's in-progress soundtrack. Give every render its own
    # temporary file, then atomically publish the completed WAV.
    with tempfile.NamedTemporaryFile(
        dir=destination.parent,
        prefix=f".{destination.name}.",
        suffix=".tmp",
        delete=False,
    ) as temporary_file:
        temporary = Path(temporary_file.name)

    try:
        with wave.open(str(temporary), "wb") as audio:
            audio.setnchannels(2)
            audio.setsampwidth(2)
            audio.setframerate(_SAMPLE_RATE)
            chunk_frames = 4096
            scene_index = 0
            for chunk_start in range(0, frame_count, chunk_frames):
                block = bytearray()
                chunk_end = min(frame_count, chunk_start + chunk_frames)
                for frame_index in range(chunk_start, chunk_end):
                    time_seconds = frame_index / _SAMPLE_RATE
                    while (
                        scene_index < len(scene_plans) - 1
                        and time_seconds >= scene_plans[scene_index]["end"]
                    ):
                        scene_index += 1
                    plan = scene_plans[scene_index]
                    sample = _scene_sample(
                        plan,
                        time_seconds=time_seconds,
                        beat_seconds=beat_seconds,
                        bar_seconds=bar_seconds,
                        seed=seed,
                        scene_index=scene_index,
                    )
                    transition_seconds = float(plan["transition_seconds"])
                    if scene_index > 0 and transition_seconds > 0:
                        local_time = time_seconds - float(plan["start"])
                        if local_time < transition_seconds:
                            previous_sample = _scene_sample(
                                scene_plans[scene_index - 1],
                                time_seconds=time_seconds,
                                beat_seconds=beat_seconds,
                                bar_seconds=bar_seconds,
                                seed=seed,
                                scene_index=scene_index - 1,
                            )
                            blend = max(0.0, min(1.0, local_time / transition_seconds))
                            sample = previous_sample * (1.0 - blend) + sample * blend

                    fade_in = min(1.0, time_seconds / 2.5)
                    remaining = duration_seconds - time_seconds
                    fade_out = min(1.0, remaining / 3.5)
                    envelope = min(fade_in, fade_out)
                    left = max(-1.0, min(1.0, sample * envelope * 0.96))
                    right = max(-1.0, min(1.0, sample * envelope * 1.04))
                    block.extend(int(left * 32767).to_bytes(2, "little", signed=True))
                    block.extend(int(right * 32767).to_bytes(2, "little", signed=True))
                audio.writeframesraw(block)

        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return {
        "file": str(destination),
        "duration_seconds": duration_seconds,
        "sample_rate": _SAMPLE_RATE,
        "channels": 2,
        "mood": overall_mood,
        "key": f"{_NOTE_NAMES[root]} {'minor' if overall_mood == 'minor' else 'major'}",
        "tempo_bpm": bpm,
        "sections": section_metadata,
        "transition": "linear-crossfade",
        "generator": "storyrig-procedural-v4",
    }
