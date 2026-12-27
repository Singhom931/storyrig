import pytest

from storyrig.animation.ik import solve_two_bone_ik
from storyrig.core.models import Vec2
from storyrig.core.rig import RigPose, build_default_rig, evaluate_rig


def _segments(rig, pose):
    return {segment.id: segment for segment in evaluate_rig(rig, pose)}


def test_two_bone_ik_reaches_a_reachable_target():
    rig = build_default_rig("actor")
    initial = RigPose(root_position=Vec2(x=12, y=8))
    initial_segments = _segments(rig, initial)
    shoulder = initial_segments["upper_arm_r"].start
    target = Vec2(x=shoulder.x + 32, y=shoulder.y - 18)

    result = solve_two_bone_ik(
        rig, initial, "upper_arm_r", "forearm_r", target
    )

    assert result.reachable
    assert not result.clamped
    assert result.distance_error < 1e-5
    assert result.reached_position.x == pytest.approx(target.x, abs=1e-5)
    assert result.reached_position.y == pytest.approx(target.y, abs=1e-5)


def test_two_bone_ik_supports_both_bend_directions():
    rig = build_default_rig("actor")
    initial = RigPose()
    shoulder = _segments(rig, initial)["upper_arm_r"].start
    target = Vec2(x=shoulder.x + 28, y=shoulder.y + 22)

    positive = solve_two_bone_ik(
        rig, initial, "upper_arm_r", "forearm_r", target, bend_direction=1
    )
    negative = solve_two_bone_ik(
        rig, initial, "upper_arm_r", "forearm_r", target, bend_direction=-1
    )

    assert positive.distance_error < 1e-5
    assert negative.distance_error < 1e-5
    assert positive.pose.angle_overrides["forearm_r"] != pytest.approx(
        negative.pose.angle_overrides["forearm_r"]
    )


def test_unreachable_target_is_clamped_and_reported():
    rig = build_default_rig("actor")
    initial = RigPose()
    shoulder = _segments(rig, initial)["upper_arm_r"].start
    target = Vec2(x=shoulder.x + 500, y=shoulder.y)

    result = solve_two_bone_ik(
        rig, initial, "upper_arm_r", "forearm_r", target
    )

    assert not result.reachable
    assert result.clamped
    assert result.distance_error > 400
    assert result.reached_position.x != pytest.approx(target.x)


def test_ik_preserves_unrelated_pose_overrides_and_does_not_mutate_input():
    rig = build_default_rig("actor")
    initial = RigPose(angle_overrides={"torso": 12, "thigh_l": -8})
    original = dict(initial.angle_overrides)
    shoulder = _segments(rig, initial)["upper_arm_l"].start
    target = Vec2(x=shoulder.x + 20, y=shoulder.y + 15)

    result = solve_two_bone_ik(
        rig, initial, "upper_arm_l", "forearm_l", target
    )

    assert initial.angle_overrides == original
    assert result.pose.angle_overrides["torso"] == 12
    assert result.pose.angle_overrides["thigh_l"] == -8


def test_ik_rejects_non_adjacent_or_malformed_chains():
    rig = build_default_rig("actor")
    with pytest.raises(ValueError, match="direct parent-child"):
        solve_two_bone_ik(rig, RigPose(), "upper_arm_r", "hand_r", Vec2(x=0, y=0))

    with pytest.raises(ValueError, match="unknown rig segment"):
        solve_two_bone_ik(rig, RigPose(), "missing", "forearm_r", Vec2(x=0, y=0))
