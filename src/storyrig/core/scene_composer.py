from __future__ import annotations

# isort: skip_file

from storyrig.core.director import StoryDraft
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


def _scene_palette(scene) -> tuple[str, str, str, str]:
    text = " ".join(
        part or ""
        for part in (scene.title, scene.summary, scene.location_id)
    ).casefold()
    if any(word in text for word in ("desert", "dune", "sand", "oasis")):
        return _PALETTES["desert"]
    if any(word in text for word in ("beach", "ocean", "sea", "island", "river", "lake")):
        return _PALETTES["water"]
    if any(word in text for word in ("night", "moon", "cave", "dark", "underground")):
        return _PALETTES["night"]
    if any(word in text for word in ("forest", "wood", "jungle", "grove")):
        return _PALETTES["forest"]
    if any(word in text for word in ("castle", "city", "village", "kingdom", "town")):
        return _PALETTES["stone"]
    return _PALETTES["default"]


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
            x = 640.0 if count == 1 else 80.0 + index * (1120.0 / (count - 1))
            name = character_id.replace("_", " ").replace("-", " ").title()
            definition = CharacterDefinition(
                id=character_id,
                name=name,
                skin_color=_SKIN_COLORS[index % len(_SKIN_COLORS)],
            )
            characters.append(
                ScenePreviewCharacter(
                    definition=definition,
                    rig=build_default_rig(character_id),
                    position=Vec2(x=x, y=560),
                    facing="right" if x <= 640 else "left",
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
                    fill=sun,
                ),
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
