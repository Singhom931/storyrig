from __future__ import annotations

import hashlib
import math
import random
import re
import wave
from pathlib import Path

_SAMPLE_RATE = 22_050
_MAX_DURATION_SECONDS = 900
_DEFAULT_SCENE_WIDTH = 1920.0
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
_SURFACE_KEYWORDS = {
    "gravel": "gravel",
    "pebbles": "gravel",
    "rocky": "gravel",
    "stone": "stone",
    "concrete": "stone",
    "marble": "stone",
    "cobblestone": "stone",
    "wooden": "wood",
    "wood": "wood",
    "timber": "wood",
    "floorboards": "wood",
    "metal": "metal",
    "steel": "metal",
    "iron": "metal",
    "grate": "metal",
    "tile": "tile",
    "tiled": "tile",
    "ceramic": "tile",
    "grass": "grass",
    "meadow": "grass",
    "lawn": "grass",
    "dirt": "dirt",
    "mud": "dirt",
    "earth": "dirt",
    "sand": "sand",
    "beach": "sand",
    "snow": "snow",
    "ice": "snow",
    "water": "water",
    "shallow": "water",
}
_MATERIAL_KEYWORDS = {
    "metal": "metal",
    "steel": "metal",
    "iron": "metal",
    "sword": "metal",
    "blade": "metal",
    "chain": "metal",
    "wood": "wood",
    "wooden": "wood",
    "staff": "wood",
    "club": "wood",
    "branch": "wood",
    "glass": "glass",
    "crystal": "glass",
    "bottle": "glass",
    "stone": "stone",
    "rock": "stone",
    "brick": "stone",
    "cloth": "cloth",
    "fabric": "cloth",
    "cape": "cloth",
    "rope": "cloth",
}
_MOTION_EFFECTS = {
    "walk": "footsteps",
    "run": "footsteps",
    "jump": "whoosh",
    "punch": "impact",
    "kick": "impact",
    "fall": "fall",
}
_SURFACE_PROFILES = {
    "ground": (92.0, 0.10, 0.20),
    "stone": (118.0, 0.18, 0.26),
    "wood": (148.0, 0.24, 0.22),
    "metal": (224.0, 0.34, 0.14),
    "gravel": (78.0, 0.30, 0.28),
    "tile": (176.0, 0.16, 0.20),
    "grass": (64.0, 0.08, 0.12),
    "dirt": (84.0, 0.12, 0.18),
    "sand": (52.0, 0.06, 0.10),
    "snow": (104.0, 0.08, 0.16),
    "water": (132.0, 0.14, 0.12),
}
_MATERIAL_PROFILES = {
    "generic": (430.0, 0.10, 0.16),
    "metal": (920.0, 0.32, 0.22),
    "wood": (260.0, 0.18, 0.18),
    "glass": (1480.0, 0.28, 0.13),
    "stone": (180.0, 0.12, 0.24),
    "cloth": (680.0, 0.04, 0.08),
}


def _matching_keyword(text: str, keywords: dict[str, str]) -> str | None:
    words = set(re.findall(r"[a-z]+", text.casefold()))
    return next((value for key, value in keywords.items() if key in words), None)


def _surface_for_action(action: object, scene: object, scene_text: str) -> str:
    description = str(getattr(action, "description", "") or "")
    action_surface = _matching_keyword(description, _SURFACE_KEYWORDS)
    if action_surface:
        return action_surface
    location_text = str(getattr(scene, "location_id", "") or "").replace("_", " ")
    location_surface = _matching_keyword(location_text, _SURFACE_KEYWORDS)
    return location_surface or _matching_keyword(scene_text, _SURFACE_KEYWORDS) or "ground"


def _material_for_action(action: object) -> str:
    text = " ".join(
        str(getattr(action, field, "") or "")
        for field in ("prop_id", "description")
    )
    return _matching_keyword(text.replace("_", " "), _MATERIAL_KEYWORDS) or "generic"


def _pan_for_action(action: object, scene_width: float) -> float:
    target = getattr(action, "target", None) or getattr(action, "reach_target", None)
    if target is None:
        return 0.0
    try:
        x_position = float(getattr(target, "x"))
    except (TypeError, ValueError, AttributeError):
        return 0.0
    if not math.isfinite(x_position):
        return 0.0
    return max(-1.0, min(1.0, (2.0 * x_position / scene_width) - 1.0))


def _event_sample(
    kind: str,
    elapsed: float,
    duration: float,
    seed: int,
    *,
    surface: str = "ground",
    material: str = "generic",
) -> float:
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
    if kind in {"pickup", "release", "throw"}:
        frequency, texture, gain = _MATERIAL_PROFILES.get(
            material, _MATERIAL_PROFILES["generic"]
        )
        direction = -1.0 if kind == "throw" else 1.0
        frequency *= 1.0 - (0.24 * progress if kind == "throw" else 0.0)
        tone = math.sin(2 * math.pi * frequency * elapsed)
        overtone = math.sin(2 * math.pi * frequency * 1.51 * elapsed + seed % 7)
        transient = math.sin(2 * math.pi * (frequency * 2.3) * elapsed)
        return (
            (tone * (1.0 - texture) + overtone * texture + transient * 0.12)
            * envelope
            * gain
            * direction
        )
    if kind == "footsteps":
        phase = elapsed % 0.48
        if phase > 0.11:
            return 0.0
        frequency, texture, gain = _SURFACE_PROFILES.get(
            surface, _SURFACE_PROFILES["ground"]
        )
        attack = math.exp(-phase * 24)
        low = math.sin(2 * math.pi * frequency * elapsed)
        body = math.sin(2 * math.pi * frequency * 2.35 * elapsed + seed % 5)
        grit = math.sin(2 * math.pi * (frequency * 5.1 + seed % 31) * elapsed)
        return (low * (1.0 - texture) + body * texture + grit * texture * 0.2) * attack * gain
    return 0.0


def generate_scene_sound_effects(
    *,
    scene: object,
    duration_seconds: float,
    output_path: str | Path,
) -> dict[str, object]:
    """Render deterministic ambience and surface/material-aware spatial action cues."""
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
    scene_width = float(getattr(scene, "width", _DEFAULT_SCENE_WIDTH) or _DEFAULT_SCENE_WIDTH)
    if not math.isfinite(scene_width) or scene_width <= 0:
        scene_width = _DEFAULT_SCENE_WIDTH

    digest = hashlib.sha256(
        (str(getattr(scene, "scene_id", "")) + scene_text).encode("utf-8")
    ).digest()
    seed = int.from_bytes(digest[:8], "big")
    noise = random.Random(seed)

    cues: list[dict[str, object]] = []
    actor_offsets: dict[str, float] = {}
    for action_index, action in enumerate(getattr(scene, "actions", []) or []):
        actor_id = str(getattr(action, "actor_id", "default"))
        action_start = actor_offsets.get(actor_id, 0.0)
        action_duration = float(getattr(action, "duration_seconds", 1))
        motion = str(getattr(action, "motion", "") or "")
        prop_action = str(getattr(action, "prop_action", "") or "")
        pan = _pan_for_action(action, scene_width)
        surface = _surface_for_action(action, scene, scene_text)
        material = _material_for_action(action)
        effect = _MOTION_EFFECTS.get(motion)
        if effect:
            cues.append({
                "kind": effect,
                "start_seconds": round(action_start, 3),
                "duration_seconds": min(0.9, max(0.22, action_duration * 0.45)),
                "motion": motion,
                "actor_id": actor_id,
                "surface": surface if effect == "footsteps" else "ground",
                "material": "generic",
                "pan": pan,
                "_seed": seed + action_index * 97,
            })
        if prop_action in {"pickup", "release", "throw"}:
            cues.append({
                "kind": prop_action,
                "start_seconds": round(action_start + action_duration * 0.7, 3),
                "duration_seconds": 0.32,
                "motion": motion,
                "actor_id": actor_id,
                "prop_id": str(getattr(action, "prop_id", "") or ""),
                "surface": "ground",
                "material": material,
                "pan": pan,
                "_seed": seed + action_index * 97 + 41,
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
                random_value = noise.random() * 2.0 - 1.0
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

                left_sample = sample
                right_sample = sample
                for cue in active_cues:
                    local = time_seconds - float(cue["start_seconds"])
                    kind = str(cue["kind"])
                    cue_duration = (
                        max(0.48, float(cue["duration_seconds"]))
                        if kind == "footsteps"
                        else float(cue["duration_seconds"])
                    )
                    event = _event_sample(
                        kind,
                        local,
                        cue_duration,
                        int(cue["_seed"]),
                        surface=str(cue["surface"]),
                        material=str(cue["material"]),
                    )
                    pan = float(cue["pan"])
                    left_gain = math.cos((pan + 1.0) * math.pi / 4.0)
                    right_gain = math.sin((pan + 1.0) * math.pi / 4.0)
                    left_sample += event * left_gain
                    right_sample += event * right_gain

                left_sample = max(-0.95, min(0.95, left_sample * 0.72))
                right_sample = max(-0.95, min(0.95, right_sample * 0.72))
                block.extend(int(left_sample * 32767).to_bytes(2, "little", signed=True))
                block.extend(int(right_sample * 32767).to_bytes(2, "little", signed=True))
            audio.writeframesraw(block)

    temporary.replace(destination)
    public_cues = [
        {key: value for key, value in cue.items() if not key.startswith("_")}
        for cue in cues
    ]
    return {
        "file": str(destination),
        "duration_seconds": duration_seconds,
        "sample_rate": _SAMPLE_RATE,
        "channels": 2,
        "ambience": ambience,
        "cues": public_cues,
        "generator": "storyrig-procedural-sfx-v2",
    }
