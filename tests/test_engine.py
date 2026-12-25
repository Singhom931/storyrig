from fastapi.testclient import TestClient

from storyrig.animation.motions import jump_arc, walk_cycle
from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition, CharacterState, ScenePlan
from storyrig.core.validation import validate_scene
from storyrig.render.svg import render_character_svg

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_motion_catalog_endpoint():
    response = client.get("/api/v1/catalog/motions")
    assert response.status_code == 200
    assert "walk" in {item["id"] for item in response.json()}


def test_walk_cycle_is_deterministic_and_opposed():
    values = walk_cycle(0.2)
    assert values == walk_cycle(0.2)
    assert values["left_leg"] == -values["right_leg"]


def test_jump_arc_endpoints_and_peak():
    assert jump_arc(0) == 0
    assert jump_arc(1) == 0
    assert jump_arc(0.5) == 1


def test_scene_validation_accepts_known_actor():
    plan = ScenePlan(id="intro", title="Introduction",
                     characters=[CharacterState(character_id="hero")])
    assert validate_scene(plan) == []


def test_svg_renderer_returns_vector_document():
    svg = render_character_svg(CharacterDefinition(id="hero", name="Hero"),
                               CharacterState(character_id="hero"))
    assert "<svg" in svg and "Hero" in svg
