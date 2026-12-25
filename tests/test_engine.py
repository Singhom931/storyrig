import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.clips import (
    AnimationLayer,
    AnimationTrack,
    BlendMode,
    MotionClip,
    MotionKeyframe,
    blend_samples,
    evaluate_layers,
    rig_pose_from_channels,
    sample_clip,
)
from storyrig.animation.motions import jump_arc, walk_cycle
from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition, CharacterState, ScenePlan, Vec2
from storyrig.core.props import (
    GripPose,
    PropAttachment,
    PropDefinition,
    evaluate_prop_attachment,
)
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



def _make_clip(
    clip_id: str,
    channel: str,
    start: float,
    end: float,
    *,
    duration: float = 1,
    loop: bool = False,
) -> MotionClip:
    return MotionClip(
        id=clip_id,
        duration_seconds=duration,
        loop=loop,
        tracks=[
            AnimationTrack(
                channel=channel,
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=start),
                    MotionKeyframe(time_seconds=duration, value=end),
                ],
            )
        ],
    )


def test_motion_clip_samples_linear_interpolation_and_clamps_time():
    clip = _make_clip("arm_raise", "joint.upper_arm_l", 0, 90)
    assert sample_clip(clip, 0.5) == {"joint.upper_arm_l": 45}
    assert sample_clip(clip, -2) == {"joint.upper_arm_l": 0}
    assert sample_clip(clip, 4) == {"joint.upper_arm_l": 90}


def test_looping_motion_clip_wraps_at_duration():
    clip = _make_clip("walk_loop", "joint.thigh_l", -30, 30, loop=True)
    assert sample_clip(clip, 1.25) == pytest.approx({"joint.thigh_l": -15})


def test_motion_clip_requires_unique_ordered_tracks_and_zero_start():
    with pytest.raises(ValidationError, match="strictly increasing"):
        AnimationTrack(
            channel="root.x",
            keyframes=[
                MotionKeyframe(time_seconds=0.5, value=0),
                MotionKeyframe(time_seconds=0.25, value=1),
            ],
        )
    with pytest.raises(ValidationError, match="start at time zero"):
        MotionClip(
            id="bad",
            duration_seconds=1,
            tracks=[
                AnimationTrack(
                    channel="root.x",
                    keyframes=[MotionKeyframe(time_seconds=0.1, value=1)],
                )
            ],
        )


def test_blend_samples_normalizes_weights_per_channel():
    blended = blend_samples([
        ({"joint.arm": 20, "root.x": 4}, 0.25),
        ({"joint.arm": 60}, 0.75),
    ])
    assert blended == {"joint.arm": 50, "root.x": 4}


def test_animation_layers_support_override_and_additive_modes():
    override = AnimationLayer(
        clip=_make_clip("raise", "joint.arm", 0, 80),
        time_seconds=1,
        weight=0.5,
    )
    additive = AnimationLayer(
        clip=_make_clip("recoil", "joint.arm", 0, 20),
        time_seconds=1,
        weight=0.5,
        mode=BlendMode.ADDITIVE,
    )
    result = evaluate_layers([override, additive], {"joint.arm": 10})
    assert result == {"joint.arm": 55}


def test_animation_channels_convert_to_rig_pose():
    pose = rig_pose_from_channels({
        "root.x": 12,
        "root.y": -4,
        "joint.upper_arm_l": 35,
        "face.smile": 0.8,
    })
    assert pose.root_position == Vec2(x=12, y=-4)
    assert pose.angle_overrides == {"upper_arm_l": 35}


def test_animation_sample_api_returns_interpolated_channels():
    response = client.post(
        "/api/v1/animation/sample",
        json={
            "clip": {
                "id": "arm_raise",
                "duration_seconds": 1,
                "tracks": [{
                    "channel": "joint.upper_arm_l",
                    "keyframes": [
                        {"time_seconds": 0, "value": 0},
                        {"time_seconds": 1, "value": 90},
                    ],
                }],
            },
            "time_seconds": 0.5,
        },
    )
    assert response.status_code == 200
    assert response.json()["channels"] == {"joint.upper_arm_l": 45}



def test_prop_definition_and_grip_pose_validate_metadata():
    prop = PropDefinition(id="sword", name="Training Sword", color="#aa8844")
    grip = GripPose(id="right_hand_grip", wrist_angle_degrees=-20, finger_curl=0.9)
    assert prop.color == "#AA8844"
    assert grip.finger_curl == 0.9
    with pytest.raises(ValidationError, match="six-digit hex"):
        PropDefinition(id="bad", name="Bad Color", color="blue")


def test_prop_attachment_follows_hand_socket_and_applies_grip():
    rig = build_default_rig("hero")
    attachment = PropAttachment(
        prop_id="sword",
        socket_id="right_hand",
        offset=Vec2(x=4, y=2),
        angle_degrees=15,
    )
    grip = GripPose(id="sword_grip", wrist_angle_degrees=-30)
    transform = evaluate_prop_attachment(rig, attachment, grip=grip)
    hand = next(socket for socket in evaluate_sockets(rig) if socket.id == "right_hand")
    assert transform.prop_id == "sword"
    assert transform.grip_pose_id == "sword_grip"
    assert transform.position != hand.position
    assert transform.angle_degrees == hand.angle_degrees - 15


def test_prop_attachment_moves_with_rig_pose():
    rig = build_default_rig("hero")
    attachment = PropAttachment(prop_id="shield", socket_id="back")
    baseline = evaluate_prop_attachment(rig, attachment)
    moved = evaluate_prop_attachment(
        rig,
        attachment,
        RigPose(root_position=Vec2(x=20, y=12)),
    )
    assert moved.position.x == pytest.approx(baseline.position.x + 20)
    assert moved.position.y == pytest.approx(baseline.position.y + 12)


def test_prop_attachment_rejects_unknown_socket():
    with pytest.raises(ValueError, match="no attachment socket"):
        evaluate_prop_attachment(
            build_default_rig("hero"),
            PropAttachment(prop_id="orb", socket_id="unknown"),
        )
