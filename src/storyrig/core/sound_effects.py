from __future__ import annotations

import hashlib
import math
import random
import re
import wave
from pathlib import Path

_SAMPLE_RATE = 22_050
_MAX_DURATION_SECONDS = 900
_AMBIENCE_KEYWORDS = {
    "rain": "rain",
    "rainy": "rain",
    "storm": "rain",
    "wind": "wind",
    "windy": "wind",
    "breeze": "wind",
    "forest": "forest",
    "woods": "forest",
    "jungle": "forest",
    "river": "water",
    "waterfall": "water",
    "ocean": "water",
    "sea": "water",
    "shore": "water",
    "fire": "fire",
    "flame": "fire",
    "campfire": "fire",
    "city": "city",
    "street": "city",
    "traffic": "city",
    "road": "city",
    "town": "city",
    "village": "village",
    "market": "village",
    "crowd": "village",
    "indoors": "interior",
    "room": "interior",
    "hall": "interior",
    "castle": "interior",
    "cave": "cave",
    "cavern": "cave",
    "desert": "wind",
    "mountain": "wind",
    "snow": "wind",
}
_MOTION_EFFECTS = {
    "walk": "footsteps",
    "run": "footsteps",
    "jump": "whoosh",
    "punch": "impact",
    "kick": "impact",
    "fall": "fall",
}


def _event_sample(kind: str, elapsed: float, duration: float, seed: int) -> float:
    if elapsed < 0 or elapsed > duration:
        return 0.0
    progress = elapsed / duration
    envelope = math.exp(-progress * (8.0 if kind in {"impact", "fall"} else 5.0))
    if kind == "impact":
        frequency = 78 + seed % 45
        return math.sin(2 * math.pi * frequency * elapsed) * envelope * 0.62
    if kind == "fall":
        frequency = 54 + seed % 28
        return math.sin(2 * math.pi * frequency * elapsed) * envelope * 0.72
    if kind == "whoosh":
        noise = math.sin(2 * math.pi * (180 + 520 * progress) * elapsed)
        return noise * math.sin(math.pi * progress) * 0.18
    if kind == "pickup":
        return math.sin(2 * math.pi * 720 * elapsed) * envelope * 0.12
    if kind == "release":
        return math.sin(2 * math.pi * 430 * elapsed) * envelope * 0.16
    if kind == "throw":
        return math.sin(2 * math.pi * (260 - 120 * progress) * elapsed) * envelope * 0.2
    if kind == "footsteps":
        phase = elapsed % 0.48
        if phase > 0.11:
            return 0.0
        return math.sin(2 * math.pi * 92 * elapsed) * math.exp(-phase * 24) * 0.2
    return 0.0


def generate_scene_sound_effects(
    *,
    scene: object,
    duration_seconds: float,
    output_path: str | Path,
) -> dict[str, object]:
    """Render original deterministic ambience and action cues for one scene."""
    if not math.isfinite(duration_seconds) or not 1 <= duration_seconds <= _MAX_DURATION_SECONDS:
        raise ValueError(
            f"Sound-effects duration must be between 1 and {_MAX_DURATION_SECONDS} seconds."
        )

    scene_text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose")
    ).casefold()
    words = set(re.findall(r"[a-z]+", scene_text))
    location_words = set(
        re.findall(r"[a-z]+", str(getattr(scene, "location_id", "") or "").casefold())
    )
    ambience = next(
        (
            effect
            for keyword, effect in _AMBIENCE_KEYWORDS.items()
            if keyword in location_words
        ),
        next(
            (effect for keyword, effect in _AMBIENCE_KEYWORDS.items() if keyword in words),
            "interior",
        ),
    )
    digest = hashlib.sha256(
        (str(getattr(scene, "scene_id", "")) + scene_text).encode("utf-8")
    ).digest()
    seed = int.from_bytes(digest[:8], "big")
    noise = random.Random(seed)

    cues: list[dict[str, object]] = []
    actor_offsets: dict[str, float] = {}
    for action in getattr(scene, "actions", []) or []:
        actor_id = str(getattr(action, "actor_id", "default"))
        action_start = actor_offsets.get(actor_id, 0.0)
        action_duration = float(getattr(action, "duration_seconds", 1))
        motion = str(getattr(action, "motion", "") or "")
        prop_action = str(getattr(action, "prop_action", "") or "")
        effect = _MOTION_EFFECTS.get(motion)
        if effect:
            cues.append({
                "kind": effect,
                "start_seconds": round(action_start, 3),
                "duration_seconds": min(
                    0.9, max(0.22, action_duration * 0.45)
                ),
                "motion": motion,
            })
        if prop_action in {"pickup", "release", "throw"}:
            cues.append({
                "kind": prop_action,
                "start_seconds": round(action_start + action_duration * 0.7, 3),
                "duration_seconds": 0.32,
                "motion": motion,
            })
        actor_offsets[actor_id] = action_start + action_duration
    cues.sort(key=lambda cue: float(cue["start_seconds"]))

    frame_count = int(round(duration_seconds * _SAMPLE_RATE))
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")

    with wave.open(str(temporary), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(_SAMPLE_RATE)
        chunk_frames = 4096
        cue_index = 0
        active_cues: list[dict[str, object]] = []
        for chunk_start in range(0, frame_count, chunk_frames):
            block = bytearray()
            chunk_end = min(frame_count, chunk_start + chunk_frames)
            for frame_index in range(chunk_start, chunk_end):
                time_seconds = frame_index / _SAMPLE_RATE
                sample = 0.0
                # A restrained, deterministic noise bed gives each location a
                # distinct texture without importing copyrighted recordings.
                random_value = noise.random() * 2.0 - 1.0
                while (
                    cue_index < len(cues)
                    and float(cues[cue_index]["start_seconds"]) <= time_seconds
                ):
                    active_cues.append(cues[cue_index])
                    cue_index += 1
                if active_cues:
                    active_cues = [
                        cue for cue in active_cues
                        if time_seconds <= (
                            float(cue["start_seconds"])
                            + max(0.48, float(cue["duration_seconds"]))
                        )
                    ]
                if ambience == "rain":
                    sample += random_value * 0.035
                elif ambience == "wind":
                    sample += random_value * 0.018
                    sample += math.sin(2 * math.pi * 0.22 * time_seconds) * 0.018
                elif ambience == "forest":
                    sample += random_value * 0.012
                    sample += math.sin(2 * math.pi * 880 * time_seconds) * 0.004
                elif ambience == "water":
                    sample += random_value * 0.025
                    sample += math.sin(2 * math.pi * 95 * time_seconds) * 0.012
                elif ambience == "fire":
                    sample += random_value * 0.022
                elif ambience == "village":
                    sample += random_value * 0.009
                    sample += math.sin(2 * math.pi * 170 * time_seconds) * 0.004
                elif ambience == "cave":
                    sample += math.sin(2 * math.pi * 62 * time_seconds) * 0.009
                    sample += random_value * 0.004
                elif ambience == "city":
                    sample += random_value * 0.012
                    sample += math.sin(2 * math.pi * 72 * time_seconds) * 0.006
                else:
                    sample += random_value * 0.003

                for active_index, cue in enumerate(active_cues):
                    local = time_seconds - float(cue["start_seconds"])
                    if cue["kind"] == "footsteps":
                        cue_duration = max(0.48, float(cue["duration_seconds"]))
                        if 0 <= local <= cue_duration:
                            sample += _event_sample(
                                "footsteps", local, cue_duration,
                                seed + active_index,
                            )
                    else:
                        sample += _event_sample(
                            str(cue["kind"]), local,
                            float(cue["duration_seconds"]), seed + cue_index,
                        )

                sample = max(-0.95, min(0.95, sample * 0.72))
                left = int(sample * 32767)
                right = int(sample * 32767)
                block.extend(left.to_bytes(2, "little", signed=True))
                block.extend(right.to_bytes(2, "little", signed=True))
            audio.writeframesraw(block)

    temporary.replace(destination)
    return {
        "file": str(destination),
        "duration_seconds": duration_seconds,
        "sample_rate": _SAMPLE_RATE,
        "channels": 2,
        "ambience": ambience,
        "cues": cues,
        "generator": "storyrig-procedural-sfx-v1",
    }
