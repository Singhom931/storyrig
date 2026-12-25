import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.motions import jump_arc, walk_cycle
from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition, CharacterState, ScenePlan, Vec2
from storyrig.core.rig import (
    AttachmentSocket,
    CharacterRig,
    RigPose,
    RigSegment,
    build_default_rig,
    evaluate_rig,
    evaluate_sockets,
)
from storyrig.core.validation import validate_scene
from storyrig.render.rig_svg import render_rig_svg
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
    plan = ScenePlan(
        id="intro",
        title="Introduction",
        characters=[CharacterState(character_id="hero")],
    )
    assert validate_scene(plan) == []


def test_svg_renderer_returns_valid_vector_document():
    svg = render_character_svg(
        CharacterDefinition(id="hero", name="Hero"),
        CharacterState(character_id="hero"),
    )
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.find("{http://www.w3.org/2000/svg}title").text == "Hero"


def test_svg_renderer_escapes_character_name():
    svg = render_character_svg(
        CharacterDefinition(id="hero", name="Hero <&>"),
        CharacterState(character_id="hero"),
    )
    root = ET.fromstring(svg)
    assert root.find("{http://www.w3.org/2000/svg}title").text == "Hero <&>"


@pytest.mark.parametrize("width,height", [(0, 360), (320, 0), (-1, 360)])
def test_svg_renderer_rejects_non_positive_canvas_dimensions(width, height):
    with pytest.raises(ValueError, match="Canvas dimensions must be positive"):
        render_character_svg(
            CharacterDefinition(id="hero", name="Hero"),
            CharacterState(character_id="hero"),
            canvas_width=width,
            canvas_height=height,
        )



def test_default_rig_has_hierarchical_humanoid_segments():
    rig = build_default_rig("hero")
    evaluated = evaluate_rig(rig)
    assert len(rig.segments) == 13
    assert {segment.id for segment in evaluated} >= {
        "torso", "upper_arm_l", "forearm_l", "hand_l",
        "thigh_r", "shin_r", "foot_r",
    }


def test_rig_evaluation_is_deterministic_and_pose_overrides_work():
    rig = build_default_rig("hero")
    baseline = evaluate_rig(rig)
    assert baseline == evaluate_rig(rig)
    posed = evaluate_rig(rig, RigPose(angle_overrides={"upper_arm_l": 25}))
    base_arm = next(item for item in baseline if item.id == "upper_arm_l")
    posed_arm = next(item for item in posed if item.id == "upper_arm_l")
    assert posed_arm.angle_degrees == base_arm.angle_degrees + 25
    assert posed_arm.end != base_arm.end


def test_rig_rejects_unknown_pose_overrides():
    with pytest.raises(ValueError, match="unknown rig segments"):
        evaluate_rig(build_default_rig("hero"), RigPose(angle_overrides={"tail": 10}))


def test_rig_attachment_sockets_follow_their_segments():
    sockets = evaluate_sockets(build_default_rig("hero"))
    assert {socket.id for socket in sockets} == {
        "head", "left_hand", "right_hand", "back",
    }
    assert all(socket.position != Vec2() for socket in sockets)


def test_rig_rejects_duplicate_segments_and_invalid_parents():
    root = RigSegment(id="root", length=10)
    with pytest.raises(ValidationError, match="unique"):
        CharacterRig(
            id="bad", character_id="hero",
            segments=[root, root.model_copy()],
        )
    with pytest.raises(ValidationError, match="missing parent"):
        CharacterRig(
            id="bad", character_id="hero",
            segments=[root, RigSegment(id="child", parent_id="missing", length=5)],
        )


def test_rig_rejects_cycles():
    with pytest.raises(ValidationError, match="cycles"):
        CharacterRig(
            id="bad", character_id="hero",
            segments=[
                RigSegment(id="root", parent_id="child", length=10),
                RigSegment(id="child", parent_id="root", length=5),
            ],
        )


def test_rig_rejects_sockets_for_unknown_segments():
    with pytest.raises(ValidationError, match="missing segment"):
        CharacterRig(
            id="bad", character_id="hero",
            segments=[RigSegment(id="root", length=10)],
            sockets=[AttachmentSocket(id="hand", segment_id="missing")],
        )


def test_rig_svg_renderer_produces_valid_document():
    definition = CharacterDefinition(id="hero", name="Hero")
    rig = build_default_rig("hero")
    svg = render_rig_svg(definition, rig, RigPose(root_position=Vec2(x=12, y=8)))
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.find("{http://www.w3.org/2000/svg}title").text == "Hero"
    assert len(root.findall("{http://www.w3.org/2000/svg}line")) == 12


def test_rig_svg_renderer_rejects_wrong_character_identity():
    with pytest.raises(ValueError, match="must match"):
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("villain"),
        )
