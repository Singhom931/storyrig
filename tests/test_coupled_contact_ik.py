import pytest

from storyrig.animation.choreography import (
    ChoreographyContact,
    ChoreographyParticipant,
    InteractionChoreography,
)
from storyrig.animation.coupled_contact_ik import (
    CoupledContactIKBinding,
    solve_coupled_contact_set,
)
from storyrig.animation.library import get_action_performance
from storyrig.core.models import Vec2
from storyrig.core.rig import RigPose, build_default_rig, evaluate_sockets


def _choreography(contacts):
    return InteractionChoreography(
        id="coupled_contacts",
        name="Coupled contact set",
        duration_seconds=3,
        participants=[
            ChoreographyParticipant(
                actor_id=actor_id,
                role=actor_id,
                performance=get_action_performance("idle_breathing"),
            )
            for actor_id in sorted(
                {actor for contact in contacts for actor in (contact.actor_a, contact.actor_b)}
            )
        ],
        contacts=contacts,
    )


def _socket(rig, pose, socket_id):
    return next(
        socket.position
        for socket in evaluate_sockets(rig, pose)
        if socket.id == socket_id
    )


def test_coupled_contact_ik_solves_both_hands_between_two_actors():
    contacts = [
        ChoreographyContact(
            id="left_hand_contact",
            actor_a="actor_a",
            socket_a="left_hand",
            actor_b="actor_b",
            socket_b="right_hand",
            start_seconds=0.5,
            end_seconds=2.0,
            contact_type="hand_grip",
        ),
        ChoreographyContact(
            id="right_hand_contact",
            actor_a="actor_a",
            socket_a="right_hand",
            actor_b="actor_b",
            socket_b="left_hand",
            start_seconds=0.5,
            end_seconds=2.0,
            contact_type="hand_grip",
        ),
    ]
    choreography = _choreography(contacts)
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["actor_a", "actor_b"]}
    poses = {"actor_a": RigPose(), "actor_b": RigPose()}
    bindings = [
        CoupledContactIKBinding(
            contact_id="left_hand_contact",
            root_segment_a="upper_arm_l",
            mid_segment_a="forearm_l",
            root_segment_b="upper_arm_r",
            mid_segment_b="forearm_r",
        ),
        CoupledContactIKBinding(
            contact_id="right_hand_contact",
            root_segment_a="upper_arm_r",
            mid_segment_a="forearm_r",
            root_segment_b="upper_arm_l",
            mid_segment_b="forearm_l",
        ),
    ]

    result = solve_coupled_contact_set(choreography, rigs, poses, bindings, 1.0)

    assert result.active_contact_ids == ["left_hand_contact", "right_hand_contact"]
    assert result.all_reachable
    assert result.converged
    assert result.max_distance_error < 1e-5
    assert all(item.distance_error < 1e-5 for item in result.contact_results.values())
    assert poses["actor_a"].angle_overrides == {}
    assert poses["actor_b"].angle_overrides == {}


def test_coupled_contact_ik_reports_unreachable_contact():
    contact = ChoreographyContact(
        id="too_far",
        actor_a="actor_a",
        socket_a="right_hand",
        actor_b="actor_b",
        socket_b="left_hand",
        start_seconds=0,
        end_seconds=2,
        contact_type="hand_touch",
    )
    choreography = _choreography([contact])
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["actor_a", "actor_b"]}
    poses = {
        "actor_a": RigPose(),
        "actor_b": RigPose(root_position=Vec2(x=300, y=0)),
    }
    binding = CoupledContactIKBinding(
        contact_id="too_far",
        root_segment_a="upper_arm_r",
        mid_segment_a="forearm_r",
        root_segment_b="upper_arm_l",
        mid_segment_b="forearm_l",
    )

    result = solve_coupled_contact_set(
        choreography, rigs, poses, [binding], 1.0
    )

    assert not result.all_reachable
    assert not result.converged
    assert result.contact_results["too_far"].clamped_a
    assert result.contact_results["too_far"].clamped_b
    assert result.max_distance_error > 100


def test_coupled_contact_ik_ignores_inactive_contacts():
    contact = ChoreographyContact(
        id="not_yet",
        actor_a="actor_a",
        socket_a="right_hand",
        actor_b="actor_b",
        socket_b="left_hand",
        start_seconds=1.0,
        end_seconds=2.0,
        contact_type="hand_touch",
    )
    choreography = _choreography([contact])
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["actor_a", "actor_b"]}
    poses = {"actor_a": RigPose(), "actor_b": RigPose()}

    result = solve_coupled_contact_set(choreography, rigs, poses, [], 0.5)

    assert result.active_contact_ids == []
    assert result.contact_results == {}
    assert result.all_reachable
    assert result.converged
    assert result.max_distance_error == 0


def test_coupled_contact_ik_rejects_overlapping_chain_roots():
    contacts = [
        ChoreographyContact(
            id="first",
            actor_a="actor_a",
            socket_a="left_hand",
            actor_b="actor_b",
            socket_b="right_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
        ChoreographyContact(
            id="second",
            actor_a="actor_a",
            socket_a="right_hand",
            actor_b="actor_b",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
    ]
    choreography = _choreography(contacts)
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["actor_a", "actor_b"]}
    poses = {"actor_a": RigPose(), "actor_b": RigPose()}
    bindings = [
        CoupledContactIKBinding(
            contact_id="first",
            root_segment_a="torso",
            mid_segment_a="upper_arm_l",
            root_segment_b="upper_arm_r",
            mid_segment_b="forearm_r",
        ),
        CoupledContactIKBinding(
            contact_id="second",
            root_segment_a="upper_arm_r",
            mid_segment_a="forearm_r",
            root_segment_b="upper_arm_l",
            mid_segment_b="forearm_l",
        ),
    ]

    with pytest.raises(ValueError, match="ancestor-overlapping"):
        solve_coupled_contact_set(choreography, rigs, poses, bindings, 1.0)
