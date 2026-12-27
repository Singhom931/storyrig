import pytest

from storyrig.animation.contact_ik import solve_socket_contact
from storyrig.core.models import Vec2
from storyrig.core.rig import (
    AttachmentSocket,
    RigPose,
    build_default_rig,
    evaluate_sockets,
)


def _socket_position(rig, pose, socket_id):
    return next(
        socket.position
        for socket in evaluate_sockets(rig, pose)
        if socket.id == socket_id
    )


def test_socket_contact_ik_reaches_a_descendant_hand_socket():
    driven_rig = build_default_rig("giver")
    target_rig = build_default_rig("receiver")
    driven_pose = RigPose(root_position=Vec2(x=0, y=0))
    target_pose = RigPose(root_position=Vec2(x=120, y=-30))
    target = _socket_position(target_rig, target_pose, "left_hand")

    result = solve_socket_contact(
        driven_rig,
        driven_pose,
        "upper_arm_r",
        "forearm_r",
        "right_hand",
        target,
    )

    assert result.reachable
    assert not result.clamped
    assert result.distance_error < 1e-5
    assert result.reached_position.x == pytest.approx(target.x, abs=1e-5)
    assert result.reached_position.y == pytest.approx(target.y, abs=1e-5)


def test_socket_contact_ik_preserves_unrelated_pose_overrides():
    rig = build_default_rig("actor")
    pose = RigPose(
        root_position=Vec2(x=10, y=5),
        angle_overrides={"torso": 8, "thigh_l": -12},
    )
    target = Vec2(x=55, y=15)

    result = solve_socket_contact(
        rig, pose, "upper_arm_r", "forearm_r", "right_hand", target
    )

    assert result.pose.angle_overrides["torso"] == 8
    assert result.pose.angle_overrides["thigh_l"] == -12
    assert pose.angle_overrides == {"torso": 8, "thigh_l": -12}


def test_socket_contact_ik_reports_unreachable_target():
    rig = build_default_rig("actor")
    result = solve_socket_contact(
        rig,
        RigPose(),
        "upper_arm_r",
        "forearm_r",
        "right_hand",
        Vec2(x=1000, y=1000),
    )

    assert not result.reachable
    assert result.clamped
    assert result.distance_error > 1000


def test_socket_contact_ik_rejects_socket_outside_chain():
    rig = build_default_rig("actor")
    with pytest.raises(ValueError, match="second segment or a descendant"):
        solve_socket_contact(
            rig,
            RigPose(),
            "upper_arm_r",
            "forearm_r",
            "head",
            Vec2(x=20, y=20),
        )


def test_socket_contact_ik_rejects_unknown_socket_and_zero_offset():
    rig = build_default_rig("actor")
    with pytest.raises(ValueError, match="unknown attachment socket"):
        solve_socket_contact(
            rig,
            RigPose(),
            "upper_arm_r",
            "forearm_r",
            "missing",
            Vec2(x=20, y=20),
        )

    zero_offset_rig = rig.model_copy(
        update={
            "sockets": [
                AttachmentSocket(
                    id="zero_offset",
                    segment_id="forearm_r",
                    offset=Vec2(),
                )
            ]
        }
    )
    with pytest.raises(ValueError, match="must not coincide"):
        solve_socket_contact(
            zero_offset_rig,
            RigPose(),
            "upper_arm_r",
            "forearm_r",
            "zero_offset",
            Vec2(x=20, y=20),
        )
