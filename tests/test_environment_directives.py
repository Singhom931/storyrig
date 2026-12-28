from types import SimpleNamespace

import pytest

from storyrig.core.environment_directives import (
    SceneEnvironmentDirective,
    infer_scene_environment,
)


@pytest.mark.parametrize(
    ("scene", "expected"),
    [
        (
            SimpleNamespace(
                title="A storm at the desert citadel",
                summary="Lightning tears across the dunes.",
                location_id="desert_citadel",
            ),
            {"biome": "desert", "weather": "storm", "lighting": "dramatic"},
        ),
        (
            SimpleNamespace(
                title="Moonlit forest path",
                summary="Mist curls between the trees.",
                location_id="old_woods",
            ),
            {"biome": "forest", "time_of_day": "night", "weather": "fog"},
        ),
        (
            SimpleNamespace(
                title="Sunset by the sea",
                summary="A calm evening on the shore.",
                location_id="coastal_cliffs",
            ),
            {"biome": "coastal", "time_of_day": "dusk", "lighting": "warm"},
        ),
        (
            SimpleNamespace(
                title="Castle arrival",
                summary="The kingdom gates open.",
                location_id="royal_castle",
            ),
            {"biome": "urban"},
        ),
        (
            SimpleNamespace(
                title="A storm at the coast",
                summary="Heavy rain and thunder roll over the sea.",
            ),
            {"biome": "coastal", "weather": "storm", "lighting": "dramatic"},
        ),
    ],
)
def test_scene_environment_inference_is_story_aware(scene, expected):
    directive = infer_scene_environment(scene)
    for field, value in expected.items():
        assert getattr(directive, field) == value


def test_unknown_scene_uses_safe_generic_defaults():
    directive = infer_scene_environment(
        SimpleNamespace(title="A conversation", summary="Two friends talk.")
    )
    assert directive == SceneEnvironmentDirective(
        biome="generic",
        time_of_day="day",
        weather="clear",
        lighting="bright",
        visual_tags=["generic", "day", "clear", "bright"],
    )


def test_environment_directive_rejects_unregistered_values():
    with pytest.raises(ValueError):
        SceneEnvironmentDirective(biome="underwater")


def test_scene_composer_renders_weather_and_night_direction():
    from storyrig.core.director import StoryDraft
    from storyrig.core.scene_composer import compose_story_scenes

    draft = StoryDraft(
        story_id="storm-scene",
        title="A stormy night",
        scenes=[
            {
                "scene_id": "stormy",
                "title": "A storm over the forest",
                "summary": "Rain and lightning flash through the trees at night.",
                "dramatic_purpose": "Create danger.",
                "duration_seconds": 8,
                "character_ids": ["hero"],
            }
        ],
    )
    scene = compose_story_scenes(draft)["stormy"]
    shapes = [shape for layer in scene.environment_layers for shape in layer.shapes]

    assert scene.background_color == "#202B49"
    # Eight foreground details are now part of the composed forest environment.
    assert sum(shape.kind == "line" for shape in shapes) == 22
    assert sum(shape.kind == "circle" and shape.fill == "#F7F1D5" for shape in shapes) == 5


@pytest.mark.parametrize(
    ("title", "expected_kind"),
    [
        ("The forest trail", "circle"),
        ("Across the desert", "polygon"),
        ("Along the coast", "line"),
        ("A busy city street", "rect"),
        ("The snowy mountain", "polygon"),
        ("Inside the cavern", "polygon"),
        ("The open meadow", "line"),
    ],
)
def test_scene_composer_adds_deterministic_biome_specific_scenery(title, expected_kind):
    from storyrig.core.director import StoryDraft
    from storyrig.core.scene_composer import compose_story_scenes

    draft = StoryDraft(
        story_id="biome-details",
        title="A journey through many places",
        scenes=[
            {
                "scene_id": "location",
                "title": title,
                "summary": "A quiet establishing view.",
                "dramatic_purpose": "Establish the setting.",
                "duration_seconds": 5,
                "character_ids": ["hero"],
            }
        ],
    )

    first = compose_story_scenes(draft)["location"]
    second = compose_story_scenes(draft)["location"]
    shapes = [shape for layer in first.environment_layers for shape in layer.shapes]

    assert any(shape.kind == expected_kind for shape in shapes)
    assert first.model_dump(mode="json") == second.model_dump(mode="json")
    assert len(shapes) >= 6
