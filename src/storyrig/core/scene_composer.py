from __future__ import annotations

import hashlib

# isort: skip_file

from storyrig.core.director import StoryDraft
from storyrig.core.environment_directives import infer_scene_environment
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import build_default_rig
from storyrig.render.scene_svg import (
    EnvironmentLayer,
    EnvironmentShape,
    ScenePreviewCharacter,
    ScenePreviewRequest,
)


_PALETTES = {
    "forest": ("#DCE9D2", "#526F45", "#8DAA70", "#F3D58B"),
    "desert": ("#F5E3BF", "#B98A4A", "#D9AD65", "#F8CA65"),
    "water": ("#C9E8F2", "#D5BD87", "#75AEB6", "#FFE5A1"),
    "night": ("#202B49", "#343C4C", "#465B78", "#E9E0B3"),
    "stone": ("#D8E2EC", "#65717D", "#A9B8C5", "#F3D58B"),
    "default": ("#DCE8F2", "#53616D", "#A4BDCE", "#F3D58B"),
}
_SKIN_COLORS = (
    "#E8B98A",
    "#C98F6B",
    "#F0C7A2",
    "#A86F52",
    "#D9A06F",
    "#B77B5D",
    "#E4B58A",
    "#8F604A",
)


def _character_skin_color(character_id: str) -> str:
    """Choose a stable palette entry so a character keeps its look across scenes."""
    digest = hashlib.sha256(character_id.encode("utf-8")).digest()
    palette_index = int.from_bytes(digest[:4], "big") % len(_SKIN_COLORS)
    return _SKIN_COLORS[palette_index]


def _scene_palette(scene) -> tuple[str, str, str, str]:
    directive = infer_scene_environment(scene)
    if directive.time_of_day == "night" or directive.biome == "cavern":
        return _PALETTES["night"]
    palette_by_biome = {
        "forest": "forest",
        "grassland": "forest",
        "desert": "desert",
        "coastal": "water",
        "snow": "water",
        "urban": "stone",
    }
    return _PALETTES[palette_by_biome.get(directive.biome, "default")]


def _weather_shapes(scene) -> list[EnvironmentShape]:
    directive = infer_scene_environment(scene)
    if directive.weather in {"rain", "storm"}:
        color = "#A9C7D8" if directive.weather == "rain" else "#D7DCE8"
        return [
            EnvironmentShape(
                kind="line",
                x=45 + index * 91,
                y=90 + (index * 47) % 310,
                width=57 + index * 91,
                height=114 + (index * 47) % 310,
                stroke=color,
                stroke_width=3 if directive.weather == "storm" else 2,
            )
            for index in range(14)
        ]
    if directive.weather == "snow":
        return [
            EnvironmentShape(
                kind="circle",
                x=35 + (index * 137) % 1210,
                y=70 + (index * 83) % 440,
                radius=3 + index % 3,
                fill="#F7FBFF",
            )
            for index in range(18)
        ]
    if directive.weather == "fog":
        return [
            EnvironmentShape(
                kind="ellipse",
                x=120 + index * 340,
                y=430 + (index % 2) * 38,
                radius_x=210,
                radius_y=34,
                fill="#E8EEF0",
            )
            for index in range(3)
        ]
    return []


def compose_story_scenes(draft: StoryDraft) -> dict[str, ScenePreviewRequest]:
    """Build deterministic, editable starter compositions for every drafted scene.

    This is the first autonomous visual pass: it creates a complete renderable
    composition without inventing external image assets. Human editors can replace
    any generated layout before approving the story.
    """
    compositions: dict[str, ScenePreviewRequest] = {}
    for scene in draft.scenes:
        background, ground, hills, sun = _scene_palette(scene)
        count = len(scene.character_ids)
        characters: list[ScenePreviewCharacter] = []
        for index, character_id in enumerate(scene.character_ids):
            default_x = (
                640.0 if count == 1 else 80.0 + index * (1120.0 / (count - 1))
            )
            position = scene.starting_positions.get(
                character_id, Vec2(x=default_x, y=560)
            )
            default_facing = (
                "right"
                if character_id in scene.starting_positions or default_x <= 640
                else "left"
            )
            facing = scene.starting_facings.get(character_id, default_facing)
            name = character_id.replace("_", " ").replace("-", " ").title()
            definition = CharacterDefinition(
                id=character_id,
                name=name,
                skin_color=_character_skin_color(character_id),
            )
            characters.append(
                ScenePreviewCharacter(
                    definition=definition,
                    rig=build_default_rig(character_id),
                    position=position,
                    facing=facing,
                    z_index=10 + index,
                )
            )

        scenery = EnvironmentLayer(
            id="auto-scenery",
            z_index=-100,
            parallax_factor=0.5,
            shapes=[
                EnvironmentShape(
                    kind="polygon",
                    points=[
                        Vec2(x=0, y=500),
                        Vec2(x=230, y=350),
                        Vec2(x=480, y=505),
                        Vec2(x=760, y=325),
                        Vec2(x=1030, y=500),
                        Vec2(x=1180, y=380),
                        Vec2(x=1280, y=470),
                        Vec2(x=1280, y=620),
                        Vec2(x=0, y=620),
                    ],
                    fill=hills,
                ),
                EnvironmentShape(
                    kind="circle",
                    x=1050,
                    y=150,
                    radius=44,
                    fill=(
                        "#E9E0B3"
                        if infer_scene_environment(scene).time_of_day == "night"
                        else sun
                    ),
                ),
                *(
                    [
                        EnvironmentShape(kind="circle", x=x, y=y, radius=2, fill="#F7F1D5")
                        for x, y in ((180, 105), (350, 185), (780, 95), (920, 245), (1120, 310))
                    ]
                    if infer_scene_environment(scene).time_of_day == "night"
                    else []
                ),
                *_weather_shapes(scene),
            ],
        )
        compositions[scene.scene_id] = ScenePreviewRequest(
            id=scene.scene_id,
            title=scene.title,
            width=1280,
            height=720,
            background_color=background,
            ground_y=620,
            ground_color=ground,
            environment_layers=[scenery],
            characters=characters,
        )
    return compositions
