from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from storyrig.core.environment_directives import (
    SceneEnvironmentDirective,
    infer_scene_environment,
)

VisualMood = Literal["calm", "wonder", "tense", "joyful", "somber", "urgent", "mysterious"]


class SceneVisualBrief(BaseModel):
    """Validated, provider-neutral visual direction for one editable 2D scene."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal[1] = 1
    scene_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    visual_style: Literal["2d_geometric_side_view"] = "2d_geometric_side_view"
    aspect_ratio: Literal["16:9"] = "16:9"
    environment: SceneEnvironmentDirective
    mood: VisualMood = "calm"
    composition: str = Field(min_length=1, max_length=240)
    palette: list[str] = Field(min_length=4, max_length=4)
    subjects: list[str] = Field(default_factory=list, max_length=20)
    character_anchors: dict[str, str] = Field(default_factory=dict, max_length=20)
    location_anchor: str | None = Field(default=None, max_length=80)
    continuity_anchors: list[str] = Field(default_factory=list, max_length=24)
    exclusions: list[str] = Field(default_factory=list, max_length=12)
    prompt: str = Field(min_length=1, max_length=3000)


_PALETTES = {
    "forest": ["#DCE9D2", "#526F45", "#8DAA70", "#F3D58B"],
    "desert": ["#F5E3BF", "#B98A4A", "#D9AD65", "#F8CA65"],
    "coastal": ["#C9E8F2", "#D5BD87", "#75AEB6", "#FFE5A1"],
    "snow": ["#EAF2F7", "#8CA8BC", "#C7DCE8", "#F8E8B0"],
    "urban": ["#D8E2EC", "#65717D", "#A9B8C5", "#F3D58B"],
    "cavern": ["#202B49", "#343C4C", "#465B78", "#E9E0B3"],
    "grassland": ["#E6EBCB", "#71834D", "#A7B875", "#F4D78B"],
    "generic": ["#DCE8F2", "#53616D", "#A4BDCE", "#F3D58B"],
}
_MOOD_RULES: tuple[tuple[VisualMood, tuple[str, ...]], ...] = (
    ("urgent", ("urgent", "race", "escape", "deadline", "hurry")),
    ("tense", ("danger", "threat", "fight", "storm", "fear", "chase")),
    ("mysterious", ("secret", "mystery", "unknown", "shadow", "hidden")),
    ("somber", ("grief", "loss", "sad", "mourning", "farewell")),
    ("joyful", ("celebrate", "joy", "laugh", "triumph", "reunion")),
    ("wonder", ("discover", "wonder", "magic", "marvel", "beautiful")),
)
_EXCLUSIONS = [
    "no captions, lettering, logos, or watermarks",
    "no unlisted characters or invented story-critical props",
    "no photorealism, 3D perspective, or front-facing staging",
    "no character redesign or costume changes between scenes",
]


def _words(scene: object) -> set[str]:
    text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose")
    ).casefold()
    return set(re.findall(r"[a-z0-9]+", text))


def _mood(scene: object) -> VisualMood:
    words = _words(scene)
    for mood, keywords in _MOOD_RULES:
        if words.intersection(keywords):
            return mood
    return "calm"


def build_scene_visual_brief(scene: object) -> SceneVisualBrief:
    """Build deterministic prompt-ready direction without generating or fetching images."""
    scene_id = str(getattr(scene, "scene_id", "") or "")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", scene_id):
        raise ValueError("Scene visual briefs require a valid scene ID.")

    title = str(getattr(scene, "title", "") or "").strip()
    summary = str(getattr(scene, "summary", "") or "").strip()
    dramatic_purpose = str(getattr(scene, "dramatic_purpose", "") or "").strip()
    character_ids = list(dict.fromkeys(getattr(scene, "character_ids", []) or []))
    location_id = getattr(scene, "location_id", None)
    directive = infer_scene_environment(scene)
    mood = _mood(scene)
    palette = _PALETTES.get(directive.biome, _PALETTES["generic"])
    composition = (
        "Wide 16:9 establishing composition, readable left-to-right side view; "
        "keep characters grounded on one shared baseline and leave clear silhouettes."
    )
    character_anchors = {
        character_id: (
            f"Stable character identity '{character_id}': preserve the same geometric "
            "silhouette, proportions, face, and established costume across every scene."
        )
        for character_id in character_ids
    }
    location_anchor = (
        f"Stable location identity '{location_id}': preserve recognizable layout, "
        "landmarks, and material language whenever this location returns."
        if location_id
        else None
    )
    anchors = [
        "global-style: simple geometric 2D side-view animation",
        "global-format: 16:9 landscape framing",
        *(f"character:{character_id}" for character_id in character_ids),
    ]
    if location_id:
        anchors.append(f"location:{location_id}")

    environment_text = (
        f"biome={directive.biome}, time={directive.time_of_day}, "
        f"weather={directive.weather}, lighting={directive.lighting}"
    )
    prompt = " ".join(
        part for part in (
            "Create one editable 2D geometric side-view animation background and scene layout.",
            f"Scene: {title}.",
            f"Story beat: {summary}.",
            f"Dramatic purpose: {dramatic_purpose}.",
            f"Environment: {environment_text}.",
            f"Mood: {mood}.",
            composition,
            "Use a restrained four-color palette: " + ", ".join(palette) + ".",
            "Include only these story characters: " + ", ".join(character_ids) + ".",
            f"Location identity: {location_id}." if location_id else "",
            "Maintain every listed continuity anchor; do not redesign recurring subjects.",
            "Keep the scene suitable for layered 2D parallax and clean SVG/vector reconstruction.",
        )
        if part
    )
    return SceneVisualBrief(
        scene_id=scene_id,
        environment=directive,
        mood=mood,
        composition=composition,
        palette=palette,
        subjects=character_ids,
        character_anchors=character_anchors,
        location_anchor=location_anchor,
        continuity_anchors=anchors,
        exclusions=_EXCLUSIONS,
        prompt=prompt[:3000],
    )
