from math import hypot

import pytest

from storyrig.core.ik import apply_two_bone_ik, solve_two_bone_ik
from storyrig.core.models import Vec2
from storyrig.core.rig import RigPose, build_default_rig, evaluate_rig


def test_two_bone_ik_reaches_target_and_respects_lengths():
    result = solve_two_bone_ik(Vec2(x=0, y=0), Vec2(x=6, y=8), 7, 7)
    assert result.reached_target is True
    assert hypot(result.joint.x, result.joint.y) == pytest.approx(7)
    assert hypot(
        result.end_effector.x - result.joint.x,
        result.end_effector.y - result.joint.y,
    ) == pytest.approx(7)
    assert result.end_effector.x == pytest.approx(6)
    assert result.end_effector.y == pytest.approx(8)


def test_two_bone_ik_clamps_targets_beyond_maximum_reach():
    result = solve_two_bone_ik(Vec2(), Vec2(x=30), 8, 5)
    assert result.reached_target is False
    assert hypot(result.end_effector.x, result.end_effector.y) == pytest.approx(13)


def test_two_bone_ik_clamps_targets_inside_minimum_reach():
    result = solve_two_bone_ik(Vec2(), Vec2(x=1), 8, 3)
    assert result.reached_target is False
    assert hypot(result.end_effector.x, result.end_effector.y) == pytest.approx(5)


def test_two_bone_ik_supports_mirrored_bend_directions():
    positive = solve_two_bone_ik(Vec2(), Vec2(x=8), 7, 7, bend_direction=1)
    negative = solve_two_bone_ik(Vec2(), Vec2(x=8), 7, 7, bend_direction=-1)
    assert positive.joint.y == pytest.approx(-negative.joint.y)
    assert positive.joint.y != 0


@pytest.mark.parametrize(
    ("upper", "lower"),
    [(0, 2), (-1, 2), (2, 0)],
)
def test_two_bone_ik_rejects_non_positive_lengths(upper, lower):
    with pytest.raises(ValueError, match="greater than zero"):
        solve_two_bone_ik(Vec2(), Vec2(x=1), upper, lower)


def test_two_bone_ik_rejects_non_finite_inputs():
    with pytest.raises(ValueError, match="finite"):
        solve_two_bone_ik(Vec2(x=float("nan")), Vec2(x=1), 2, 2)


def test_apply_two_bone_ik_updates_rig_pose_for_arm_chain():
    rig = build_default_rig("hero")
    root = next(item for item in evaluate_rig(rig) if item.id == "upper_arm_l")
    target = Vec2(x=root.start.x + 30, y=root.start.y + 20)
    pose = apply_two_bone_ik(
        rig, RigPose(), "upper_arm_l", "forearm_l", target, bend_direction=1
    )
    evaluated = {segment.id: segment for segment in evaluate_rig(rig, pose)}
    assert evaluated["forearm_l"].end.x == pytest.approx(target.x, abs=1e-6)
    assert evaluated["forearm_l"].end.y == pytest.approx(target.y, abs=1e-6)


def test_apply_two_bone_ik_rejects_non_adjacent_chain():
    rig = build_default_rig("hero")
    with pytest.raises(ValueError, match="direct child"):
        apply_two_bone_ik(rig, RigPose(), "upper_arm_l", "hand_l", Vec2(x=50, y=20))



def test_pole_vector_selects_the_bend_side():
    result = solve_two_bone_ik(
        Vec2(), Vec2(x=8), 7, 7, pole_vector=Vec2(x=0, y=10)
    )
    assert result.joint.y > 0


def test_weighted_ik_blends_over_the_animated_pose():
    from storyrig.core.ik import IKConstraint, apply_ik_constraints

    rig = build_default_rig("hero")
    root = next(item for item in evaluate_rig(rig) if item.id == "upper_arm_l")
    target = Vec2(x=root.start.x + 30, y=root.start.y + 20)
    constraint = IKConstraint(
        id="left_hand_target",
        root_segment_id="upper_arm_l",
        mid_segment_id="forearm_l",
        target=target,
        pole_vector=Vec2(x=root.start.x, y=root.start.y + 40),
        weight=1,
    )
    base = RigPose(angle_overrides={"upper_arm_l": 0, "forearm_l": 0})
    solved = apply_ik_constraints(rig, base, [constraint])
    evaluated = {item.id: item for item in evaluate_rig(rig, solved)}
    assert evaluated["forearm_l"].end.x == pytest.approx(target.x, abs=1e-6)
    assert evaluated["forearm_l"].end.y == pytest.approx(target.y, abs=1e-6)

    disabled = apply_ik_constraints(
        rig, base, [constraint.model_copy(update={"weight": 0})]
    )
    assert disabled.angle_overrides == base.angle_overrides


def test_ik_constraint_ids_must_be_unique():
    from storyrig.core.ik import IKConstraint, apply_ik_constraints

    rig = build_default_rig("hero")
    constraint = IKConstraint(
        id="same",
        root_segment_id="upper_arm_l",
        mid_segment_id="forearm_l",
        target=Vec2(x=20, y=20),
    )
    with pytest.raises(ValueError, match="unique"):
        apply_ik_constraints(rig, RigPose(), [constraint, constraint])
