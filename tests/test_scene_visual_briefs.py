from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from storyrig.core.scene_visual_briefs import (
    SceneVisualBrief,
    build_scene_visual_brief,
)


def _scene(**overrides):
    values = {
        "scene_id": "forest_arrival",
        "title": "A stormy discovery in the forest",
        "summary": "Mira and Sol find a hidden ancient gate beneath the trees.",
        "dramatic_purpose": "Reveal a mystery and create danger.",
        "character_ids": ["mira", "sol"],
        "location_id": "old_forest",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_visual_brief_is_structured_prompt_ready_and_side_view():
    brief = build_scene_visual_brief(_scene())

    assert isinstance(brief, SceneVisualBrief)
    assert brief.visual_style == "2d_geometric_side_view"
    assert brief.aspect_ratio == "16:9"
    assert brief.environment.biome == "forest"
    assert brief.environment.weather == "storm"
    assert brief.mood == "mysterious"
    assert brief.subjects == ["mira", "sol"]
    assert set(brief.character_anchors) == {"mira", "sol"}
    assert brief.location_anchor is not None
    assert "character:mira" in brief.continuity_anchors
    assert "location:old_forest" in brief.continuity_anchors
    assert "no captions" in brief.exclusions[0]
    assert "side-view" in brief.prompt


def test_visual_brief_is_deterministic_and_does_not_mutate_scene():
    scene = _scene()
    first = build_scene_visual_brief(scene)
    second = build_scene_visual_brief(scene)

    assert first.model_dump(mode="json") == second.model_dump(mode="json")
    assert scene.title == "A stormy discovery in the forest"


def test_visual_brief_rejects_invalid_scene_identity():
    with pytest.raises(ValueError, match="valid scene ID"):
        build_scene_visual_brief(_scene(scene_id="../unsafe"))


def test_visual_brief_schema_rejects_unregistered_style():
    with pytest.raises(ValidationError):
        SceneVisualBrief.model_validate({
            "scene_id": "scene",
            "visual_style": "photorealistic",
            "environment": {},
            "composition": "wide",
            "palette": ["#000000"] * 4,
            "prompt": "make a scene",
        })
