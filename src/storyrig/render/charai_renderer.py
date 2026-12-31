from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CharAIRenderError(RuntimeError):
    """Raised when the vendored CharAI engine cannot produce an SVG frame."""


_CHARAI_ACTION_MODULES = frozenset({
    "armscrossed", "backaway", "beckon", "bless", "bow", "carry", "checkwatch",
    "clap", "count", "cower", "cry", "dance", "dismiss", "dribble", "examine",
    "explain", "facepalm", "fistpump", "gasp", "getup", "give", "handshake",
    "handsonhips", "hi", "highfive", "hug", "jumpjoy", "knock", "lean",
    "liedown", "lookaround", "meditate", "namaste", "offerhand", "pat", "pickup",
    "playflute", "playtrumpet", "pluck", "pointbeckon", "pull", "punchblock",
    "punchfall", "push", "putdown", "ready", "salute", "scratchhead", "shakehead",
    "shiver", "shove", "shrug", "sigh", "skip", "slump", "standup", "stepback",
    "stepup", "stomp", "stumble", "sweep", "swing", "tantrum", "think", "throw",
    "throwball", "throwto", "thumbsup", "tripfall", "yawn",
})
_CHARAI_BUILTIN_ACTIONS = frozenset({
    "hi", "stand", "idle", "walk", "run", "sneak", "enter", "jump", "trot",
    "slither", "fly", "dance", "clap", "bow", "hug", "handshake", "turn",
    "look", "nod", "skid", "bounce", "kneel", "crouch", "recoil", "sit",
    "peer", "breathe", "wobble", "fallsit", "backstep", "face", "mood",
    "wave", "point", "reach", "cheer", "hold", "drop", "clench", "pet",
    "hesitate", "tug", "shield", "laugh",
})
_CHARAI_ARM_ONLY_ACTIONS = frozenset({
    "armscrossed", "beckon", "bless", "checkwatch", "clap", "count",
    "dismiss", "dribble", "examine", "explain", "facepalm", "handsonhips",
    "hi", "namaste", "offerhand", "playflute", "playtrumpet", "pointbeckon",
    "ready", "salute", "scratchhead", "shakehead", "shrug", "sweep", "swing",
    "thumbsup", "wave", "point", "reach", "cheer", "hold", "drop",
})
_CHARAI_FACE_LOOK_ACTIONS = frozenset({"face", "look", "nod"})
_CHARAI_HUMAN_ACTIONS = _CHARAI_ACTION_MODULES | _CHARAI_BUILTIN_ACTIONS
_CHARAI_PUPPET_ACTIONS = frozenset({
    "hi", "stand", "idle", "walk", "run", "jump", "trot", "slither", "fly",
    "dance", "clap", "bow", "hug", "handshake", "turn", "look", "nod",
})


def _number(minimum: float, maximum: float, *, integer: bool = False):
    return ("integer" if integer else "number", minimum, maximum, None)


def _enum(*values: str):
    return ("enum", None, None, frozenset(values))


def _identifier():
    return ("identifier", None, None, None)


def _place():
    return ("place", 0, 7680, None)


# Named argument schemas mirror the pinned CharAI authoring catalogue. Values
# are deliberately scalar and bounded; arbitrary script fragments are rejected.
_ACTION_ARGUMENTS = {
    "beckon": {"times": _number(1, 10, integer=True), "for": _number(0, 30)},
    "bless": {"for": _number(0, 30)},
    "bow": {"deep": _number(0.5, 2)},
    "clap": {"times": _number(1, 20, integer=True), "for": _number(0, 30), "beat": _number(0.1, 2)},
    "count": {"n": _number(1, 5, integer=True)},
    "dance": {"times": _number(1, 32, integer=True), "for": _number(0, 120)},
    "dribble": {"for": _number(0, 30)},
    "examine": {"times": _number(1, 20, integer=True), "for": _number(0, 30)},
    "explain": {"times": _number(1, 20, integer=True), "for": _number(0, 30)},
    "give": {"prop": _identifier()},
    "namaste": {"deep": _number(0.5, 2)},
    "playflute": {"for": _number(0, 30)},
    "playtrumpet": {"for": _number(0, 30)},
    "pluck": {"ahead": _number(-5, 5), "up": _number(-5, 5), "lean": _number(-5, 5)},
    "pointbeckon": {"times": _number(1, 10, integer=True), "for": _number(0, 30)},
    "ready": {"for": _number(0, 30), "hands": _enum("1", "2")},
    "shakehead": {"times": _number(1, 10, integer=True), "for": _number(0, 30)},
    "shiver": {"times": _number(1, 20, integer=True), "for": _number(0, 30)},
    "stepback": {"dist": _number(-5, 5), "v2": _number(0, 1)},
    "stepup": {"height": _number(0.05, 3)},
    "sweep": {"for": _number(0, 30)},
    "swing": {"times": _number(1, 10, integer=True), "hands": _enum("1", "2")},
    "tantrum": {"times": _number(1, 10, integer=True), "for": _number(0, 30)},
    "throwto": {"prop": _identifier()},
    "trot": {"to": _place()},
    "walk": {
        "to": _place(),
        "speed": _number(0.5, 2),
        "gait": _enum("stroll", "hurry", "trudge", "carry"),
        "stride": _number(0.2, 3),
        "cadence": _number(0.2, 3),
        "swing": _number(0, 3),
        "bounce": _number(0, 3),
        "lean": _number(-45, 45),
    },
    "run": {
        "to": _place(), "speed": _number(0.5, 2.5), "end": _enum("stop", "skid"),
    },
    "sneak": {"to": _place(), "speed": _number(0.5, 2)},
    "enter": {"from": _enum("left", "right"), "speed": _number(0.5, 2)},
    "jump": {"to": _place(), "height": _number(0.2, 3)},
    "bounce": {"times": _number(1, 20, integer=True)},
    "turn": {"to": _enum("front", "threequarter", "side")},
    "face": {
        "mood": _enum(
            "neutral", "happy", "scared", "determined", "surprised",
            "sad", "excited", "angry", "tired", "proud", "shy",
        ),
    },
    "look": {"at": _enum("front", "back", "up", "down", *(f"Actor{i}" for i in range(20)))},
    "mood": {
        "name": _enum(
            "neutral", "happy", "sad", "angry", "scared", "tired", "proud", "shy",
        ),
        "strength": _number(0, 2),
    },
    "wave": {"hand": _enum("near", "far", "both")},
    "point": {"at": _identifier(), "for": _number(0.1, 30)},
    "reach": {"at": _identifier(), "for": _number(0.1, 30)},
    "hold": {
        "prop": _identifier(),
        "how": _enum("up", "front", "side"),
        "weight": _number(0, 10),
        "quick": _number(0, 1),
    },
    "drop": {"quiet": _number(0, 1, integer=True)},
    "pickup": {"prop": _identifier()},
    "knock": {"on": _identifier()},
    "sit": {"on": _place()},
}


def charai_action_catalog() -> tuple[str, ...]:
    """Return the stable, sorted set of safe human CharAI action names."""
    return tuple(sorted(_CHARAI_HUMAN_ACTIONS))



_CHARAI_ACTION_CATEGORIES = {
    "movement": frozenset({
        "backaway", "jump", "run", "sneak", "skip", "stepback", "stepup",
        "stumble", "trot", "walk", "enter", "backstep", "skid", "wobble",
        "slither", "fly",
    }),
    "combat": frozenset({
        "punchblock", "punchfall", "push", "shove", "swing", "throw",
        "throwball", "throwto", "ready", "recoil", "shield",
    }),
    "emotion": frozenset({
        "cower", "cry", "gasp", "face", "mood", "shiver", "sigh",
        "slump", "tantrum", "yawn", "laugh", "cheer",
    }),
    "social": frozenset({
        "beckon", "bless", "bow", "give", "handshake", "highfive", "hug",
        "hi", "namaste", "offerhand", "pat", "salute", "thumbsup", "wave",
    }),
    "props": frozenset({
        "carry", "dribble", "give", "hold", "pickup", "pluck", "putdown",
        "throwball", "throwto", "drop", "knock", "pet",
    }),
    "pose": frozenset({
        "armscrossed", "checkwatch", "count", "examine", "explain", "facepalm",
        "fistpump", "handsonhips", "lean", "liedown", "lookaround", "meditate",
        "scratchhead", "shakehead", "shrug", "sit", "stand", "kneel", "crouch",
        "getup", "standup", "fallsit",
    }),
}
_CHARAI_ACTION_CHANNELS = {
    "armscrossed": "arms", "beckon": "arms", "bless": "arms", "checkwatch": "arms",
    "clap": "arms", "count": "arms", "dismiss": "arms", "dribble": "arms",
    "examine": "arms", "explain": "arms", "facepalm": "arms", "fistpump": "arms",
    "handsonhips": "arms", "hi": "arms", "namaste": "arms", "offerhand": "arms",
    "playflute": "arms", "playtrumpet": "arms", "pointbeckon": "arms", "ready": "arms",
    "salute": "arms", "scratchhead": "arms", "shakehead": "head", "shrug": "arms",
    "sweep": "arms", "swing": "arms", "thumbsup": "arms", "wave": "arms",
    "face": "face", "mood": "face", "look": "gaze", "lookaround": "gaze", "nod": "head",
}
_CHARAI_ACTION_EXAMPLES = {
    "bow": "bow(deep=1.4)", "clap": "clap(times=3, beat=0.25)",
    "dance": "dance(times=2)", "walk": "walk(to=900, speed=1.2, gait=stroll)",
    "run": "run(to=1050, speed=1.5, end=skid)", "jump": "jump(height=1.2)",
    "face": "face(mood=happy)", "mood": "mood(name=angry, strength=1.2)",
    "wave": "wave(hand=both)", "swing": "swing(times=2, hands=1)",
    "sit": "sit(on=chair)", "pickup": "pickup(prop=box)",
}



_CHARAI_CHOREOGRAPHY_TEMPLATES: tuple[dict[str, object], ...] = (
    {
        "id": "greeting",
        "name": "Greeting",
        "category": "social",
        "description": "A friendly wave, deliberate bow, and handshake.",
        "forms": ("skin",),
        "duration_seconds": 4.0,
        "actions": (
            {"time_seconds": 0.0, "action": "hi()"},
            {"time_seconds": 1.1, "action": "bow(deep=1.2)"},
            {"time_seconds": 2.3, "action": "handshake()"},
        ),
    },
    {
        "id": "combat_exchange",
        "name": "Combat exchange",
        "category": "combat",
        "description": "Prepare, block, evade backward, then counter-swing.",
        "forms": ("skin",),
        "duration_seconds": 4.0,
        "actions": (
            {"time_seconds": 0.0, "action": "ready()"},
            {"time_seconds": 0.7, "action": "punchblock()"},
            {"time_seconds": 1.4, "action": "stepback(dist=1)"},
            {"time_seconds": 2.1, "action": "swing(times=2, hands=1)"},
        ),
    },
    {
        "id": "fall_and_recover",
        "name": "Fall and recover",
        "category": "recovery",
        "description": "Stumble, fall, lie down, and stand back up.",
        "forms": ("skin",),
        "duration_seconds": 5.0,
        "actions": (
            {"time_seconds": 0.0, "action": "stumble()"},
            {"time_seconds": 0.7, "action": "tripfall()"},
            {"time_seconds": 1.5, "action": "liedown()"},
            {"time_seconds": 3.0, "action": "standup()"},
        ),
    },
    {
        "id": "fearful_retreat",
        "name": "Fearful retreat",
        "category": "emotion",
        "description": "Show fear, cower, then back away.",
        "forms": ("skin",),
        "duration_seconds": 4.0,
        "actions": (
            {"time_seconds": 0.0, "action": "face(mood=scared)"},
            {"time_seconds": 0.5, "action": "cower()"},
            {"time_seconds": 1.7, "action": "backaway()"},
        ),
    },
    {
        "id": "dizzy_recovery",
        "name": "Dizzy recovery",
        "category": "recovery",
        "description": "Wobble with a surprised expression, lie down, then recover.",
        "forms": ("skin",),
        "duration_seconds": 5.0,
        "actions": (
            {"time_seconds": 0.0, "action": "wobble()"},
            {"time_seconds": 0.0, "action": "face(mood=surprised)"},
            {"time_seconds": 1.5, "action": "liedown()"},
            {"time_seconds": 3.0, "action": "standup()"},
        ),
    },
    {
        "id": "celebration",
        "name": "Celebration",
        "category": "celebration",
        "description": "Dance, clap, and finish with a friendly wave.",
        "forms": ("skin", "puppet"),
        "duration_seconds": 5.0,
        "actions": (
            {"time_seconds": 0.0, "action": "dance(times=2)"},
            {"time_seconds": 2.0, "action": "clap(times=3)"},
            {"time_seconds": 3.2, "action": "hi()"},
        ),
    },
    {
        "id": "playful_puppet",
        "name": "Playful creature",
        "category": "movement",
        "description": "A small jump, playful dance, and greeting.",
        "forms": ("puppet",),
        "duration_seconds": 4.0,
        "actions": (
            {"time_seconds": 0.0, "action": "jump()"},
            {"time_seconds": 1.0, "action": "dance()"},
            {"time_seconds": 2.3, "action": "hi()"},
        ),
    },
    {
        "id": "creature_travel",
        "name": "Creature travel",
        "category": "movement",
        "description": "Move across the stage, jump, then celebrate.",
        "forms": ("puppet",),
        "duration_seconds": 4.0,
        "actions": (
            {"time_seconds": 0.0, "action": "trot(to=900)"},
            {"time_seconds": 1.5, "action": "jump()"},
            {"time_seconds": 2.6, "action": "dance()"},
        ),
    },
)


def charai_choreography_templates(
    form: str | None = None,
) -> tuple[dict[str, object], ...]:
    """Return curated, rig-compatible multi-action performance templates."""
    templates: list[dict[str, object]] = []
    for template in _CHARAI_CHOREOGRAPHY_TEMPLATES:
        forms = template["forms"]
        if form is not None and form not in forms:
            continue
        templates.append({
            **template,
            "forms": list(forms),
            "actions": [dict(item) for item in template["actions"]],
        })
    return tuple(templates)


def charai_action_catalog_details() -> tuple[dict[str, object], ...]:
    """Return UI-safe action metadata derived from the same schemas as validation."""
    records: list[dict[str, object]] = []
    for name in charai_action_catalog():
        category = next(
            (label for label, names in _CHARAI_ACTION_CATEGORIES.items() if name in names),
            "performance",
        )
        parameters: list[dict[str, object]] = []
        for argument, schema in sorted(_ACTION_ARGUMENTS.get(name, {}).items()):
            kind, minimum, maximum, choices = schema
            parameter: dict[str, object] = {"name": argument, "type": kind}
            if minimum is not None:
                parameter["min"] = minimum
            if maximum is not None:
                parameter["max"] = maximum
            if choices is not None:
                parameter["choices"] = sorted(choices)
            parameters.append(parameter)
        records.append({
            "name": name,
            "category": category,
            "channel": _CHARAI_ACTION_CHANNELS.get(name, "body"),
            "kind": "module" if name in _CHARAI_ACTION_MODULES else "builtin",
            "forms": (
                ["skin", "puppet"]
                if name in _CHARAI_PUPPET_ACTIONS
                else ["skin"]
            ),
            "parameters": parameters,
            "example": _CHARAI_ACTION_EXAMPLES.get(name, f"{name}()"),
        })
    return tuple(records)


def is_supported_charai_skin_action(name: str) -> bool:
    """Return whether an authored CharAI action module is available for human skins."""
    return name in _CHARAI_ACTION_MODULES


def _charai_action_name(action_call: str) -> str | None:
    match = re.match(r"([a-z][a-z0-9_]*)\(", action_call)
    return match.group(1) if match else None


def _validate_action_call(value: str) -> str:
    match = re.fullmatch(r"([a-z][a-z0-9_]*)\((.*)\)", value.strip())
    if not match or match.group(1) not in _CHARAI_HUMAN_ACTIONS:
        raise ValueError("CharAI action is not in the supported safe action library")
    name, raw_arguments = match.groups()
    if any(token in raw_arguments for token in ("(", ")", ";", "{", "}", "`")):
        raise ValueError("CharAI action is not in the supported safe action library")
    if not raw_arguments.strip():
        return value.strip()

    schema = _ACTION_ARGUMENTS.get(name)
    if schema is None:
        raise ValueError(f"CharAI action '{name}' does not accept arguments")
    seen: set[str] = set()
    for item in raw_arguments.split(","):
        if "=" not in item:
            raise ValueError("CharAI action arguments must use named key=value pairs")
        key, raw = (part.strip() for part in item.split("=", 1))
        if key not in schema or key in seen:
            raise ValueError(
                f"Unsupported or duplicate argument '{key}' for CharAI action '{name}'"
            )
        seen.add(key)
        quoted = re.fullmatch(r"['\"]([A-Za-z][A-Za-z0-9_-]{0,63})['\"]", raw)
        scalar = quoted.group(1) if quoted else raw
        kind, minimum, maximum, choices = schema[key]
        if kind in {"number", "integer"}:
            if not re.fullmatch(r"-?\d+(?:\.\d+)?", scalar):
                raise ValueError(f"Argument '{key}' must be numeric")
            number = float(scalar)
            if not minimum <= number <= maximum or (kind == "integer" and not number.is_integer()):
                raise ValueError(f"Argument '{key}' is outside its supported range")
        elif kind == "enum":
            if scalar not in choices:
                raise ValueError(f"Argument '{key}' must be one of the supported values")
        elif kind == "identifier":
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", scalar):
                raise ValueError(f"Argument '{key}' must be a safe identifier")
        elif kind == "place":
            is_number = re.fullmatch(r"-?\d+(?:\.\d+)?", scalar)
            if is_number:
                if not minimum <= float(scalar) <= maximum:
                    raise ValueError(f"Argument '{key}' is outside its supported range")
            elif not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", scalar):
                raise ValueError(f"Argument '{key}' must be a safe place name")
    return value.strip()

class CharAIActionKeyframe(BaseModel):
    """One timestamped, validated action in a CharAI character performance."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    time_seconds: float = Field(ge=0, le=900)
    action: str = Field(min_length=1, max_length=256)

    @field_validator("action")
    @classmethod
    def validate_action(cls, value: str) -> str:
        return _validate_action_call(value)


class CharAISpeechInterval(BaseModel):
    """One dialogue interval during which a CharAI actor should visibly speak."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    start_seconds: float = Field(ge=0, le=900)
    end_seconds: float = Field(gt=0, le=900)

    @model_validator(mode="after")
    def validate_interval(self) -> CharAISpeechInterval:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Speech interval end must be after its start.")
        return self

class CharAISpeechCue(BaseModel):
    """A timed text cue compiled into CharAI's native speech/viseme channel."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    start_seconds: float = Field(ge=0, le=900)
    end_seconds: float = Field(gt=0, le=900)
    text: str = Field(min_length=1, max_length=5000)
    style: Literal["plain", "calm", "excited", "whisper", "firm"] = "calm"

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Speech cue text must not be blank.")
        return value

    @model_validator(mode="after")
    def validate_interval(self) -> CharAISpeechCue:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Speech cue end must be after its start.")
        return self


class CharAIRenderCharacter(BaseModel):
    """A saved CharAI character placed on a transparent render layer."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    form: Literal["skin", "puppet"]
    name: str | None = Field(default=None, max_length=100)
    base_character: str | None = Field(default=None, max_length=80)
    definition: dict[str, Any] = Field(default_factory=dict)
    x: float = Field(default=640, ge=0, le=7680)
    facing: Literal["left", "right"] = "right"
    action: str | None = Field(default=None, max_length=256)
    actions: list[CharAIActionKeyframe] = Field(default_factory=list, max_length=40)
    speech_intervals: list[CharAISpeechInterval] = Field(default_factory=list, max_length=40)
    speech_cues: list[CharAISpeechCue] = Field(default_factory=list, max_length=40)

    @field_validator("base_character")
    @classmethod
    def validate_base_character(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", value):
            raise ValueError("base_character must be a safe CharAI library identifier")
        return value

    @field_validator("action")
    @classmethod
    def validate_action(cls, value: str | None) -> str | None:
        return _validate_action_call(value) if value is not None else None

    @model_validator(mode="after")
    def validate_definition_source(self) -> CharAIRenderCharacter:
        if not self.definition and not self.base_character:
            raise ValueError(
                "A CharAI character needs a saved definition or a base library character."
            )
        if self.form == "puppet":
            action_calls = ([self.action] if self.action else []) + [
                item.action for item in self.actions
            ]
            for action in action_calls:
                name = action.split("(", 1)[0]
                if name not in _CHARAI_PUPPET_ACTIONS:
                    raise ValueError(
                        "Animal and creature puppets must use species-compatible actions."
                    )
        return self


def _with_default_action_destination(action_call: str, initial_x: float) -> str:
    """Fill missing movement destinations with the actor's position at action start."""
    match = re.fullmatch(r"([a-z][a-z0-9_]*)\\((.*)\\)", action_call.strip())
    if match is None:
        return action_call
    name, arguments = match.groups()
    if name not in {"jump", "walk", "run", "sneak", "trot"}:
        return action_call
    if re.search(r"(?:^|,)\\s*to\\s*=", arguments):
        return action_call
    destination = f"{initial_x:g}"
    if arguments.strip():
        return f"{name}({arguments}, to={destination})"
    return f"{name}(to={destination})"


def _build_film_script(
    characters: Sequence[CharAIRenderCharacter],
    *,
    duration_seconds: float,
    width: int,
    ground_y: float,
) -> str:
    # CharAI's frame() is fixed at 1280x720. Actor positions are converted
    # into that logical coordinate system, but actor size stays in logical
    # stage units: the parent SVG scales the complete CharAI layer.
    coordinate_scale = 1280 / width
    lines = [
        f'film "StoryRig CharAI render" {duration_seconds:.3f}s',
        f"stage width=1280 ground={ground_y:.3f} scale=68",
    ]
    for index, character in enumerate(characters):
        actor = f"Actor{index}"
        x = round(character.x * coordinate_scale, 3)
        if character.form == "skin":
            lines.append(f"actor {actor} = skin {character.id} at {x}")
            default_action = character.action or "stand()"
        else:
            lines.append(f"puppet {actor} = {character.id} at {x}")
            default_action = character.action or "stand()"

        events: list[tuple[float, int, str]] = []
        initial_delay = 0.2 if character.facing == "left" else 0.0
        if character.facing == "left":
            events.append((0.0, 0, "turn()"))

        if character.actions:
            scheduled = character.actions
        elif character.action is not None or character.form == "puppet":
            scheduled = [
                CharAIActionKeyframe(time_seconds=0, action=default_action)
            ]
        else:
            scheduled = [CharAIActionKeyframe(time_seconds=0, action="idle()")]
        events.extend(
            (max(item.time_seconds, initial_delay), 1, item.action)
            for item in scheduled
        )
        if (
            character.form == "skin"
            and all(
                _charai_action_name(item.action)
                in _CHARAI_ARM_ONLY_ACTIONS | _CHARAI_FACE_LOOK_ACTIONS
                for item in scheduled
            )
            and not any(item.action == "idle()" for item in scheduled)
        ):
            # Arms/face/gaze performances can layer over the body's natural idle.
            events.append((initial_delay, 1, "idle()"))

        if character.form == "skin":
            own_intervals = sorted(
                (item.start_seconds, item.end_seconds)
                for item in character.speech_intervals
            )
            merged_intervals: list[tuple[float, float]] = []
            for interval_start, interval_end in own_intervals:
                if merged_intervals and interval_start <= merged_intervals[-1][1] + 0.3:
                    old_start, old_end = merged_intervals[-1]
                    merged_intervals[-1] = (old_start, max(old_end, interval_end))
                else:
                    merged_intervals.append((interval_start, interval_end))

            other_indices = [
                other_index
                for other_index, other in enumerate(characters)
                if other_index != index
            ]
            nearest_index = (
                min(
                    other_indices,
                    key=lambda other_index: abs(characters[other_index].x - character.x),
                )
                if other_indices
                else None
            )
            for cue in character.speech_cues:
                speech_duration = cue.end_seconds - cue.start_seconds
                # JSON string encoding keeps quotes, punctuation, Unicode and line breaks
                # safe inside CharAI's native say("text", for=..., style=...) DSL.
                speech_text = json.dumps(cue.text, ensure_ascii=False)
                events.append(
                    (
                        cue.start_seconds,
                        2,
                        f"say({speech_text}, for={speech_duration:.3f}, style={cue.style})",
                    )
                )

            # Speakers address the nearest scene partner, but should not nod
            # automatically while delivering every line. Listener attention is
            # resolved per time segment so a group looks toward the active
            # speaker nearest to each listener instead of cycling through every
            # speaker in the scene.
            for interval_start, _interval_end in merged_intervals:
                if nearest_index is not None:
                    target = f"Actor{nearest_index}"
                    events.append(
                        (max(interval_start, initial_delay), 3, f"look(at={target})")
                    )

            speaker_intervals = sorted(
                (
                    max(0.0, interval.start_seconds),
                    min(duration_seconds, interval.end_seconds),
                    other_index,
                )
                for other_index, other in enumerate(characters)
                if other_index != index
                for interval in other.speech_intervals
                if interval.end_seconds > interval.start_seconds
            )
            boundaries = sorted(
                {point for start, end, _ in speaker_intervals for point in (start, end)}
            )
            listener_segments: list[tuple[float, float, int]] = []
            for segment_start, segment_end in zip(boundaries, boundaries[1:], strict=False):
                if segment_end <= segment_start:
                    continue
                midpoint = (segment_start + segment_end) / 2
                if any(start <= midpoint < end for start, end in merged_intervals):
                    continue
                active_speakers = [
                    other_index
                    for start, end, other_index in speaker_intervals
                    if start <= midpoint < end
                ]
                if not active_speakers:
                    continue
                target_index = min(
                    active_speakers,
                    key=lambda other_index: abs(
                        characters[other_index].x - character.x
                    ),
                )
                if (
                    listener_segments
                    and listener_segments[-1][2] == target_index
                    and abs(listener_segments[-1][1] - segment_start) < 1e-6
                ):
                    old_start, _, old_target = listener_segments[-1]
                    listener_segments[-1] = (old_start, segment_end, old_target)
                else:
                    listener_segments.append(
                        (segment_start, segment_end, target_index)
                    )

            for interval_start, interval_end, target_index in listener_segments:
                target = f"Actor{target_index}"
                events.append(
                    (max(interval_start, initial_delay), 3, f"look(at={target})")
                )
                nod_time = interval_start + 0.9
                if interval_end - interval_start > 1.2 and nod_time < interval_end:
                    events.append((max(nod_time, initial_delay), 3, "nod()"))
                    events.append(
                        (max(nod_time + 0.35, initial_delay), 3, f"look(at={target})")
                    )

        for time_seconds, _, action_call in sorted(
            events, key=lambda item: (item[0], item[1])
        ):
            if time_seconds <= duration_seconds:
                action_call = _with_default_action_destination(action_call, x)
                lines.append(f"{time_seconds:.3f} {actor}: {action_call}")
    return "\n".join(lines) + "\n"


def render_charai_svg_frames(
    characters: Sequence[CharAIRenderCharacter],
    times: Sequence[float],
    *,
    duration_seconds: float,
    width: int = 1280,
    ground_y: float = 560,
    node_binary: str | None = None,
    timeout_seconds: float = 90,
) -> list[str]:
    """Render deterministic transparent SVG frames using CharAI's compiled Node engine.

    The engine and library definitions are loaded once per request; all requested
    timestamps are sampled from the same compiled film for consistent motion.
    """
    if not characters:
        return []
    if not times:
        return []
    if len(characters) > 20 or len(times) > 36000:
        raise ValueError(
            "CharAI renders are limited to 20 characters and 36,000 frames per request."
        )
    if len({character.id for character in characters}) != len(characters):
        raise ValueError("CharAI render character IDs must be unique.")
    if not 0 < duration_seconds <= 120:
        raise ValueError("CharAI render duration must be between 0 and 120 seconds.")
    if width < 320 or width > 7680:
        raise ValueError("CharAI stage width is outside supported bounds.")
    if any(time < 0 or time > duration_seconds for time in times):
        raise ValueError("CharAI frame times must fall within the film duration.")

    root = Path(__file__).resolve().parents[1]
    asset_root = root / "static"
    renderer_script = asset_root / "charai-node-renderer.cjs"
    if not renderer_script.is_file() or not (asset_root / "charai-engine.js").is_file():
        raise CharAIRenderError("The vendored CharAI engine assets are unavailable.")

    binary = node_binary or os.environ.get("STORYRIG_NODE_BINARY", "node")
    if shutil.which(binary) is None:
        raise CharAIRenderError(
            "Node.js is required for CharAI production rendering. "
            "Install Node 20+ or set STORYRIG_NODE_BINARY."
        )

    film_script = _build_film_script(
        characters,
        duration_seconds=duration_seconds,
        width=width,
        ground_y=ground_y,
    )
    payload = {
        "script": film_script,
        "times": list(times),
        "characters": [
            character.model_dump(mode="json") for character in characters
        ],
    }
    try:
        result = subprocess.run(
            [binary, str(renderer_script), str(asset_root)],
            input=json.dumps(payload, separators=(",", ":"), allow_nan=False),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise CharAIRenderError(
            f"CharAI frame rendering exceeded {timeout_seconds:.0f} seconds."
        ) from exc
    except OSError as exc:
        raise CharAIRenderError(f"Could not start the CharAI Node renderer: {exc}") from exc

    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "Unknown renderer error."
        raise CharAIRenderError(f"CharAI rendering failed: {detail[:4000]}")
    try:
        output = json.loads(result.stdout)
        frames = output["frames"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise CharAIRenderError("CharAI renderer returned an invalid frame response.") from exc
    if not isinstance(frames, list) or len(frames) != len(times):
        raise CharAIRenderError("CharAI renderer returned an unexpected frame count.")
    if not all(isinstance(frame, str) and "<svg" in frame for frame in frames):
        raise CharAIRenderError("CharAI renderer returned a non-SVG frame.")
    return frames


def render_charai_svg_frame(
    character: CharAIRenderCharacter,
    *,
    time_seconds: float = 0,
    duration_seconds: float = 4,
    width: int = 1280,
    ground_y: float = 560,
    node_binary: str | None = None,
) -> str:
    """Render one CharAI character as a transparent SVG frame."""
    return render_charai_svg_frames(
        [character],
        [time_seconds],
        duration_seconds=duration_seconds,
        width=width,
        ground_y=ground_y,
        node_binary=node_binary,
    )[0]
    characters: Sequence[CharAIRenderCharacter],
    *,
    duration_seconds: float,
    width: int,
    ground_y: float,
) -> str:
    # CharAI's frame() is fixed at 1280x720. Actor positions are converted
    # into that logical coordinate system, but actor size stays in logical
    # stage units: the parent SVG scales the complete CharAI layer.
    coordinate_scale = 1280 / width
    lines = [
        f'film "StoryRig CharAI render" {duration_seconds:.3f}s',
        f"stage width=1280 ground={ground_y:.3f} scale=68",
    ]
    for index, character in enumerate(characters):
        actor = f"Actor{index}"
        x = round(character.x * coordinate_scale, 3)
        if character.form == "skin":
            lines.append(f"actor {actor} = skin {character.id} at {x}")
            default_action = character.action or "stand()"
        else:
            lines.append(f"puppet {actor} = {character.id} at {x}")
            default_action = character.action or "stand()"

        events: list[tuple[float, int, str]] = []
        initial_delay = 0.2 if character.facing == "left" else 0.0
        if character.facing == "left":
            events.append((0.0, 0, "turn()"))

        if character.actions:
            scheduled = character.actions
        elif character.action is not None or character.form == "puppet":
            scheduled = [
                CharAIActionKeyframe(time_seconds=0, action=default_action)
            ]
        else:
            scheduled = [CharAIActionKeyframe(time_seconds=0, action="idle()")]
        events.extend(
            (max(item.time_seconds, initial_delay), 1, item.action)
            for item in scheduled
        )
        if (
            character.form == "skin"
            and all(
                _charai_action_name(item.action)
                in _CHARAI_ARM_ONLY_ACTIONS | _CHARAI_FACE_LOOK_ACTIONS
                for item in scheduled
            )
            and not any(item.action == "idle()" for item in scheduled)
        ):
            # Arms/face/gaze performances can layer over the body's natural idle.
            events.append((initial_delay, 1, "idle()"))

        if character.form == "skin":
            own_intervals = sorted(
                (item.start_seconds, item.end_seconds)
                for item in character.speech_intervals
            )
            merged_intervals: list[tuple[float, float]] = []
            for interval_start, interval_end in own_intervals:
                if merged_intervals and interval_start <= merged_intervals[-1][1] + 0.3:
                    old_start, old_end = merged_intervals[-1]
                    merged_intervals[-1] = (old_start, max(old_end, interval_end))
                else:
                    merged_intervals.append((interval_start, interval_end))

            other_indices = [
                other_index
                for other_index, other in enumerate(characters)
                if other_index != index
            ]
            nearest_index = (
                min(
                    other_indices,
                    key=lambda other_index: abs(characters[other_index].x - character.x),
                )
                if other_indices
                else None
            )
            for cue in character.speech_cues:
                speech_duration = cue.end_seconds - cue.start_seconds
                # JSON string encoding keeps quotes, punctuation, Unicode and line breaks
                # safe inside CharAI's native say("text", for=..., style=...) DSL.
                speech_text = json.dumps(cue.text, ensure_ascii=False)
                events.append(
                    (
                        cue.start_seconds,
                        2,
                        f"say({speech_text}, for={speech_duration:.3f}, style={cue.style})",
                    )
                )

            # Speakers address the nearest scene partner, but should not nod
            # automatically while delivering every line. Listener attention is
            # resolved per time segment so a group looks toward the active
            # speaker nearest to each listener instead of cycling through every
            # speaker in the scene.
            for interval_start, _interval_end in merged_intervals:
                if nearest_index is not None:
                    target = f"Actor{nearest_index}"
                    events.append(
                        (max(interval_start, initial_delay), 3, f"look(at={target})")
                    )

            speaker_intervals = sorted(
                (
                    max(0.0, interval.start_seconds),
                    min(duration_seconds, interval.end_seconds),
                    other_index,
                )
                for other_index, other in enumerate(characters)
                if other_index != index
                for interval in other.speech_intervals
                if interval.end_seconds > interval.start_seconds
            )
            boundaries = sorted(
                {point for start, end, _ in speaker_intervals for point in (start, end)}
            )
            listener_segments: list[tuple[float, float, int]] = []
            for segment_start, segment_end in zip(boundaries, boundaries[1:], strict=False):
                if segment_end <= segment_start:
                    continue
                midpoint = (segment_start + segment_end) / 2
                if any(start <= midpoint < end for start, end in merged_intervals):
                    continue
                active_speakers = [
                    other_index
                    for start, end, other_index in speaker_intervals
                    if start <= midpoint < end
                ]
                if not active_speakers:
                    continue
                target_index = min(
                    active_speakers,
                    key=lambda other_index: abs(
                        characters[other_index].x - character.x
                    ),
                )
                if (
                    listener_segments
                    and listener_segments[-1][2] == target_index
                    and abs(listener_segments[-1][1] - segment_start) < 1e-6
                ):
                    old_start, _, old_target = listener_segments[-1]
                    listener_segments[-1] = (old_start, segment_end, old_target)
                else:
                    listener_segments.append(
                        (segment_start, segment_end, target_index)
                    )

            for interval_start, interval_end, target_index in listener_segments:
                target = f"Actor{target_index}"
                events.append(
                    (max(interval_start, initial_delay), 3, f"look(at={target})")
                )
                nod_time = interval_start + 0.9
                if interval_end - interval_start > 1.2 and nod_time < interval_end:
                    events.append((max(nod_time, initial_delay), 3, "nod()"))
                    events.append(
                        (max(nod_time + 0.35, initial_delay), 3, f"look(at={target})")
                    )

        for time_seconds, _, action_call in sorted(
            events, key=lambda item: (item[0], item[1])
        ):
            if time_seconds <= duration_seconds:
                lines.append(f"{time_seconds:.3f} {actor}: {action_call}")
    return "\n".join(lines) + "\n"


def render_charai_svg_frames(
    characters: Sequence[CharAIRenderCharacter],
    times: Sequence[float],
    *,
    duration_seconds: float,
    width: int = 1280,
    ground_y: float = 560,
    node_binary: str | None = None,
    timeout_seconds: float = 90,
) -> list[str]:
    """Render deterministic transparent SVG frames using CharAI's compiled Node engine.

    The engine and library definitions are loaded once per request; all requested
    timestamps are sampled from the same compiled film for consistent motion.
    """
    if not characters:
        return []
    if not times:
        return []
    if len(characters) > 20 or len(times) > 36000:
        raise ValueError(
            "CharAI renders are limited to 20 characters and 36,000 frames per request."
        )
    if len({character.id for character in characters}) != len(characters):
        raise ValueError("CharAI render character IDs must be unique.")
    if not 0 < duration_seconds <= 120:
        raise ValueError("CharAI render duration must be between 0 and 120 seconds.")
    if width < 320 or width > 7680:
        raise ValueError("CharAI stage width is outside supported bounds.")
    if any(time < 0 or time > duration_seconds for time in times):
        raise ValueError("CharAI frame times must fall within the film duration.")

    root = Path(__file__).resolve().parents[1]
    asset_root = root / "static"
    renderer_script = asset_root / "charai-node-renderer.cjs"
    if not renderer_script.is_file() or not (asset_root / "charai-engine.js").is_file():
        raise CharAIRenderError("The vendored CharAI engine assets are unavailable.")

    binary = node_binary or os.environ.get("STORYRIG_NODE_BINARY", "node")
    if shutil.which(binary) is None:
        raise CharAIRenderError(
            "Node.js is required for CharAI production rendering. "
            "Install Node 20+ or set STORYRIG_NODE_BINARY."
        )

    film_script = _build_film_script(
        characters,
        duration_seconds=duration_seconds,
        width=width,
        ground_y=ground_y,
    )
    payload = {
        "script": film_script,
        "times": list(times),
        "characters": [
            character.model_dump(mode="json") for character in characters
        ],
    }
    try:
        result = subprocess.run(
            [binary, str(renderer_script), str(asset_root)],
            input=json.dumps(payload, separators=(",", ":"), allow_nan=False),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise CharAIRenderError(
            f"CharAI frame rendering exceeded {timeout_seconds:.0f} seconds."
        ) from exc
    except OSError as exc:
        raise CharAIRenderError(f"Could not start the CharAI Node renderer: {exc}") from exc

    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "Unknown renderer error."
        raise CharAIRenderError(f"CharAI rendering failed: {detail[:4000]}")
    try:
        output = json.loads(result.stdout)
        frames = output["frames"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise CharAIRenderError("CharAI renderer returned an invalid frame response.") from exc
    if not isinstance(frames, list) or len(frames) != len(times):
        raise CharAIRenderError("CharAI renderer returned an unexpected frame count.")
    if not all(isinstance(frame, str) and "<svg" in frame for frame in frames):
        raise CharAIRenderError("CharAI renderer returned a non-SVG frame.")
    return frames


def render_charai_svg_frame(
    character: CharAIRenderCharacter,
    *,
    time_seconds: float = 0,
    duration_seconds: float = 4,
    width: int = 1280,
    ground_y: float = 560,
    node_binary: str | None = None,
) -> str:
    """Render one CharAI character as a transparent SVG frame."""
    return render_charai_svg_frames(
        [character],
        [time_seconds],
        duration_seconds=duration_seconds,
        width=width,
        ground_y=ground_y,
        node_binary=node_binary,
    )[0]
