from __future__ import annotations

import hashlib
import math
import random
import re
import wave
from collections.abc import Mapping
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


def _scene_audio_context(scene: object) -> tuple[str, str, str]:
    """Return visual, spoken, and action text as separate ambience evidence."""
    visual_text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose")
    )
    dialogue_text = " ".join(
        str(getattr(line, "text", "") or "")
        for line in (getattr(scene, "dialogue", []) or [])
    )
    action_text = " ".join(
        " ".join(
            str(getattr(action, field, "") or "")
            for field in ("motion", "description", "prop_action")
        )
        for action in (getattr(scene, "actions", []) or [])
    )
    return visual_text, dialogue_text, action_text


def _surface_for_action(action: object, scene: object, scene_text: str) -> str:
    description = str(getattr(action, "description", "") or "")
    action_surface = _matching_keyword(description, _SURFACE_KEYWORDS)
    if action_surface:
        return action_surface
    location_text = str(getattr(scene, "location_id", "") or "").replace("_", " ")
    location_surface = _matching_keyword(location_text, _SURFACE_KEYWORDS)
    return location_surface or _matching_keyword(scene_text, _SURFACE_KEYWORDS) or "ground"


def _material_for_action(
    action: object, prop_definitions: Mapping[str, object] | None = None
) -> str:
    text = " ".join(
        str(getattr(action, field, "") or "")
        for field in ("prop_id", "description")
    )
    prop_id = str(getattr(action, "prop_id", "") or "")
    definition = (prop_definitions or {}).get(prop_id)
    registered_material = str(getattr(definition, "material", "") or "")
    if registered_material in _MATERIAL_PROFILES:
        return registered_material
    return _matching_keyword(text.replace("_", " "), _MATERIAL_KEYWORDS) or "generic"


def _pan_for_position(
    position: tuple[float, float], listener: tuple[float, float], scene_width: float
) -> float:
    x_position = position[0]
    if not math.isfinite(x_position):
        return 0.0
    return max(-1.0, min(1.0, 2.0 * (x_position - listener[0]) / scene_width))


def _distance_gain(
    position: tuple[float, float],
    listener: tuple[float, float],
    scene_width: float,
    scene_height: float,
) -> float:
    distance = math.hypot(position[0] - listener[0], position[1] - listener[1])
    radius = max(1.0, math.hypot(scene_width, scene_height) * 0.5)
    normalized = min(1.0, distance / radius)
    return max(0.25, 1.0 - 0.72 * normalized)


def _position_for_action_target(
    action: object, fallback: tuple[float, float]
) -> tuple[float, float]:
    target = getattr(action, "target", None)
    if target is None:
        return fallback
    try:
        x_position = float(target.x)
        y_position = float(target.y)
    except (TypeError, ValueError, AttributeError):
        return fallback
    if not math.isfinite(x_position) or not math.isfinite(y_position):
        return fallback
    return (x_position, y_position)


def _interpolate_position(
    start: tuple[float, float], end: tuple[float, float], progress: float
) -> tuple[float, float]:
    progress = max(0.0, min(1.0, progress))
    return (
        start[0] + (end[0] - start[0]) * progress,
        start[1] + (end[1] - start[1]) * progress,
    )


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
    prop_definitions: Mapping[str, object] | None = None,
    scene_width: float | None = None,
    scene_height: float | None = None,
) -> dict[str, object]:
    """Render deterministic ambience and action cues that follow authored movement paths."""
    if not math.isfinite(duration_seconds) or not 1 <= duration_seconds <= _MAX_DURATION_SECONDS:
        raise ValueError(
            f"Sound-effects duration must be between 1 and {_MAX_DURATION_SECONDS} seconds."
        )

    visual_text, dialogue_text, action_text = _scene_audio_context(scene)
    scene_text = " ".join(
        (visual_text, dialogue_text, action_text)
    ).casefold()
    ambience_evidence = (
        ("location", str(getattr(scene, "location_id", "") or "").replace("_", " ")),
        ("scene", visual_text),
        ("dialogue", dialogue_text),
        ("action", action_text),
    )
    ambience_layers: list[dict[str, str]] = []
    for source, evidence in ambience_evidence:
        words = set(re.findall(r"[a-z]+", evidence.casefold()))
        for keyword, effect in _AMBIENCE_KEYWORDS.items():
            if keyword not in words or any(
                layer["ambience"] == effect for layer in ambience_layers
            ):
                continue
            ambience_layers.append({"ambience": effect, "source": source})
            if len(ambience_layers) == 3:
                break
        if len(ambience_layers) == 3:
            break
    if not ambience_layers:
        ambience_layers = [{"ambience": "interior", "source": "fallback"}]
    ambience = ambience_layers[0]["ambience"]
    ambience_source = ambience_layers[0]["source"]
    scene_width = float(
        scene_width
        if scene_width is not None
        else (getattr(scene, "width", _DEFAULT_SCENE_WIDTH) or _DEFAULT_SCENE_WIDTH)
    )
    scene_height = float(
        scene_height
        if scene_height is not None
        else (getattr(scene, "height", 1080) or 1080)
    )
    if not math.isfinite(scene_width) or scene_width <= 0:
        scene_width = _DEFAULT_SCENE_WIDTH
    if not math.isfinite(scene_height) or scene_height <= 0:
        scene_height = 1080.0
    listener_value = getattr(scene, "listener_position", None)
    try:
        listener = (
            float(listener_value.x), float(listener_value.y)
        ) if listener_value is not None else (scene_width * 0.5, scene_height * 0.5)
    except (TypeError, ValueError, AttributeError):
        listener = (scene_width * 0.5, scene_height * 0.5)
    if not all(math.isfinite(value) for value in listener):
        listener = (scene_width * 0.5, scene_height * 0.5)

    digest = hashlib.sha256(
        (str(getattr(scene, "scene_id", "")) + scene_text).encode("utf-8")
    ).digest()
    seed = int.from_bytes(digest[:8], "big")
    noise = random.Random(seed)

    cues: list[dict[str, object]] = []
    actor_offsets: dict[str, float] = {}
    actor_positions: dict[str, tuple[float, float]] = {}
    for action_index, action in enumerate(getattr(scene, "actions", []) or []):
        actor_id = str(getattr(action, "actor_id", "default"))
        action_start = actor_offsets.get(actor_id, 0.0)
        action_duration = float(getattr(action, "duration_seconds", 1))
        motion = str(getattr(action, "motion", "") or "")
        prop_action = str(getattr(action, "prop_action", "") or "")
        start_position = actor_positions.get(actor_id, (0.0, 0.0))
        end_position = _position_for_action_target(action, start_position)
        surface = _surface_for_action(action, scene, visual_text.casefold())
        material = _material_for_action(action, prop_definitions)
        effect = _MOTION_EFFECTS.get(motion)

        if effect == "footsteps" and getattr(action, "target", None) is not None:
            # Emit individual footfalls along the authored movement path so their
            # stereo position follows the character instead of remaining at the
            # action's final destination.
            step_interval = 0.32 if motion == "run" else 0.48
            step_duration = 0.11
            step_time = 0.0
            step_index = 0
            while step_time < action_duration:
                progress = min(
                    1.0, (step_time + step_duration * 0.5) / action_duration
                )
                step_position = _interpolate_position(
                    start_position, end_position, progress
                )
                cues.append({
                    "kind": "footsteps",
                    "start_seconds": round(action_start + step_time, 3),
                    "duration_seconds": step_duration,
                    "motion": motion,
                    "actor_id": actor_id,
                    "surface": surface,
                    "material": "generic",
                    "pan": _pan_for_position(step_position, listener, scene_width),
                    "distance_gain": _distance_gain(
                        step_position, listener, scene_width, scene_height
                    ),
                    "position_x": round(step_position[0], 3),
                    "position_y": round(step_position[1], 3),
                    "_seed": seed + action_index * 97 + step_index * 13,
                })
                step_index += 1
                step_time += step_interval
        elif effect:
            # Impacts and falls occur at the authored target; transitional
            # whooshes are distributed through the movement path.
            effect_position = (
                end_position
                if effect in {"impact", "fall"}
                else _interpolate_position(start_position, end_position, 0.5)
            )
            cues.append({
                "kind": effect,
                "start_seconds": round(action_start, 3),
                "duration_seconds": min(0.9, max(0.22, action_duration * 0.45)),
                "motion": motion,
                "actor_id": actor_id,
                "surface": surface if effect == "footsteps" else "ground",
                "material": "generic",
                "pan": _pan_for_position(effect_position, listener, scene_width),
                "distance_gain": _distance_gain(
                    effect_position, listener, scene_width, scene_height
                ),
                "position_x": round(effect_position[0], 3),
                "position_y": round(effect_position[1], 3),
                "_seed": seed + action_index * 97,
            })

        if prop_action in {"pickup", "release", "throw"}:
            if getattr(action, "reach_target", None) is not None:
                prop_position = (
                    float(action.reach_target.x),
                    float(action.reach_target.y),
                )
            else:
                prop_position = _interpolate_position(
                    start_position, end_position, 0.7
                )
            prop_time = action_start + action_duration * 0.7
            cues.append({
                "kind": prop_action,
                "start_seconds": round(prop_time, 3),
                "duration_seconds": 0.32,
                "motion": motion,
                "actor_id": actor_id,
                "prop_id": str(getattr(action, "prop_id", "") or ""),
                "surface": "ground",
                "material": material,
                "pan": _pan_for_position(prop_position, listener, scene_width),
                "distance_gain": _distance_gain(
                    prop_position, listener, scene_width, scene_height
                ),
                "position_x": round(prop_position[0], 3),
                "position_y": round(prop_position[1], 3),
                "_seed": seed + action_index * 97 + 41,
            })

        actor_positions[actor_id] = end_position
        actor_offsets[actor_id] = action_start + action_duration
    cues.sort(key=lambda cue: float(cue["start_seconds"]))

    frame_count = int(round(duration_seconds * _SAMPLE_RATE))
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")

    reverb_settings = {
        "cave": (0.22, 0.42),
        "interior": (0.13, 0.28),
        "city": (0.07, 0.16),
        "village": (0.05, 0.12),
        "forest": (0.04, 0.10),
        "water": (0.06, 0.12),
        "fire": (0.04, 0.08),
        "wind": (0.03, 0.06),
        "rain": (0.04, 0.08),
    }
    reverb_wet, reverb_feedback = reverb_settings.get(ambience, (0.13, 0.28))
    delay_frames = max(1, int(_SAMPLE_RATE * (0.105 if ambience == "cave" else 0.075)))
    delay_left = [0.0] * delay_frames
    delay_right = [0.0] * delay_frames
    delay_index = 0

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
                for layer_index, layer in enumerate(ambience_layers):
                    layer_name = layer["ambience"]
                    random_value = noise.random() * 2.0 - 1.0
                    layer_gain = (
                        1.0
                        if len(ambience_layers) == 1
                        else (0.68 if layer_index == 0 else 0.42 / layer_index)
                    )
                    if layer_name == "rain":
                        sample += random_value * 0.035 * layer_gain
                    elif layer_name == "wind":
                        sample += (
                            random_value * 0.018
                            + math.sin(2 * math.pi * 0.22 * time_seconds) * 0.018
                        ) * layer_gain
                    elif layer_name == "forest":
                        sample += (
                            random_value * 0.012
                            + math.sin(2 * math.pi * 880 * time_seconds) * 0.004
                        ) * layer_gain
                    elif layer_name == "water":
                        sample += (
                            random_value * 0.025
                            + math.sin(2 * math.pi * 95 * time_seconds) * 0.012
                        ) * layer_gain
                    elif layer_name == "fire":
                        sample += random_value * 0.022 * layer_gain
                    elif layer_name == "village":
                        sample += (
                            random_value * 0.009
                            + math.sin(2 * math.pi * 170 * time_seconds) * 0.004
                        ) * layer_gain
                    elif layer_name == "cave":
                        sample += (
                            math.sin(2 * math.pi * 62 * time_seconds) * 0.009
                            + random_value * 0.004
                        ) * layer_gain
                    elif layer_name == "city":
                        sample += (
                            random_value * 0.012
                            + math.sin(2 * math.pi * 72 * time_seconds) * 0.006
                        ) * layer_gain
                    else:
                        sample += random_value * 0.003 * layer_gain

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
                    attenuation = float(cue.get("distance_gain", 1.0))
                    left_sample += event * left_gain * attenuation
                    right_sample += event * right_gain * attenuation

                delayed_left = delay_left[delay_index]
                delayed_right = delay_right[delay_index]
                wet_left = left_sample + delayed_left * reverb_wet
                wet_right = right_sample + delayed_right * reverb_wet
                delay_left[delay_index] = left_sample + delayed_left * reverb_feedback
                delay_right[delay_index] = right_sample + delayed_right * reverb_feedback
                delay_index = (delay_index + 1) % delay_frames
                left_sample = max(-0.95, min(0.95, wet_left * 0.72))
                right_sample = max(-0.95, min(0.95, wet_right * 0.72))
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
        "ambience_source": ambience_source,
        "ambience_layers": [dict(layer) for layer in ambience_layers],
        "cues": public_cues,
        "generator": "storyrig-procedural-sfx-v3",
        "listener_position": {"x": listener[0], "y": listener[1]},
        "reverb": {
            "wet": reverb_wet,
            "feedback": reverb_feedback,
            "delay_ms": round(delay_frames * 1000 / _SAMPLE_RATE, 2),
        },
    }
