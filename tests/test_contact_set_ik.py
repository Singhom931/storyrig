import pytest

from storyrig.animation.choreography import (
    ChoreographyContact,
    ChoreographyParticipant,
    InteractionChoreography,
)
from storyrig.animation.contact_set_ik import (
    ContactIKBinding,
    solve_active_contact_set,
)
from storyrig.animation.library import get_action_performance
from storyrig.core.models import Vec2
from storyrig.core.rig import RigPose, build_default_rig, evaluate_sockets


def _choreography(contacts, actor_ids):
    return InteractionChoreography(
        id="contact_set",
        name="Contact set",
        duration_seconds=3,
        participants=[
            ChoreographyParticipant(
                actor_id=actor_id,
                role=f"participant {actor_id}",
                performance=get_action_performance("idle_breathing"),
            )
            for actor_id in actor_ids
        ],
        contacts=contacts,
    )


def _socket(rig, pose, socket_id):
    return next(
        item.position
        for item in evaluate_sockets(rig, pose)
        if item.id == socket_id
    )


def test_contact_set_solves_two_independent_hand_contacts_on_one_actor():
    contacts = [
        ChoreographyContact(
            id="left_handshake",
            actor_a="performer",
            socket_a="left_hand",
            actor_b="left_anchor",
            socket_b="right_hand",
            start_seconds=0.5,
            end_seconds=2.0,
            contact_type="hand_grip",
        ),
        ChoreographyContact(
            id="right_handshake",
            actor_a="performer",
            socket_a="right_hand",
            actor_b="right_anchor",
            socket_b="left_hand",
            start_seconds=0.5,
            end_seconds=2.0,
            contact_type="hand_grip",
        ),
    ]
    choreography = _choreography(
        contacts, ["performer", "left_anchor", "right_anchor"]
    )
    rigs = {
        actor_id: build_default_rig(actor_id)
        for actor_id in ["performer", "left_anchor", "right_anchor"]
    }
    poses = {
        "performer": RigPose(),
        "left_anchor": RigPose(root_position=Vec2(x=-30, y=-30)),
        "right_anchor": RigPose(root_position=Vec2(x=30, y=-30)),
    }
    bindings = [
        ContactIKBinding(
            contact_id="left_handshake",
            driven_actor_id="performer",
            root_segment_id="upper_arm_l",
            mid_segment_id="forearm_l",
        ),
        ContactIKBinding(
            contact_id="right_handshake",
            driven_actor_id="performer",
            root_segment_id="upper_arm_r",
            mid_segment_id="forearm_r",
        ),
    ]

    result = solve_active_contact_set(choreography, rigs, poses, bindings, 1.0)

    assert result.active_contact_ids == ["left_handshake", "right_handshake"]
    assert set(result.contact_results) == {"left_handshake", "right_handshake"}
    assert result.all_reachable
    assert result.max_distance_error < 1e-5
    assert result.contact_results["left_handshake"].distance_error < 1e-5
    assert result.contact_results["right_handshake"].distance_error < 1e-5
    assert poses["performer"].angle_overrides == {}


def test_contact_set_does_not_solve_contacts_outside_their_active_window():
    contact = ChoreographyContact(
        id="later",
        actor_a="performer",
        socket_a="right_hand",
        actor_b="anchor",
        socket_b="left_hand",
        start_seconds=1.0,
        end_seconds=2.0,
        contact_type="hand_touch",
    )
    choreography = _choreography([contact], ["performer", "anchor"])
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["performer", "anchor"]}
    poses = {"performer": RigPose(), "anchor": RigPose()}

    result = solve_active_contact_set(choreography, rigs, poses, [], 0.5)

    assert result.active_contact_ids == []
    assert result.contact_results == {}
    assert result.all_reachable
    assert result.max_distance_error == 0


def test_contact_set_requires_bindings_for_every_active_contact():
    contact = ChoreographyContact(
        id="missing_binding",
        actor_a="performer",
        socket_a="right_hand",
        actor_b="anchor",
        socket_b="left_hand",
        start_seconds=0,
        end_seconds=2,
        contact_type="hand_touch",
    )
    choreography = _choreography([contact], ["performer", "anchor"])

    with pytest.raises(ValueError, match="missing IK bindings"):
        solve_active_contact_set(
            choreography,
            {"performer": build_default_rig("performer"), "anchor": build_default_rig("anchor")},
            {"performer": RigPose(), "anchor": RigPose()},
            [],
            1.0,
        )


def test_contact_set_rejects_cyclic_driven_and_anchor_roles():
    contacts = [
        ChoreographyContact(
            id="a_to_b",
            actor_a="actor_a",
            socket_a="right_hand",
            actor_b="actor_b",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
        ChoreographyContact(
            id="b_to_a",
            actor_a="actor_b",
            socket_a="right_hand",
            actor_b="actor_a",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
    ]
    choreography = _choreography(contacts, ["actor_a", "actor_b"])
    rigs = {actor_id: build_default_rig(actor_id) for actor_id in ["actor_a", "actor_b"]}
    poses = {"actor_a": RigPose(), "actor_b": RigPose()}
    bindings = [
        ContactIKBinding(
            contact_id="a_to_b",
            driven_actor_id="actor_a",
            root_segment_id="upper_arm_r",
            mid_segment_id="forearm_r",
        ),
        ContactIKBinding(
            contact_id="b_to_a",
            driven_actor_id="actor_b",
            root_segment_id="upper_arm_r",
            mid_segment_id="forearm_r",
        ),
    ]

    with pytest.raises(ValueError, match="both driven and an anchor"):
        solve_active_contact_set(choreography, rigs, poses, bindings, 1.0)


def test_contact_set_rejects_reusing_one_limb_for_two_active_contacts():
    contacts = [
        ChoreographyContact(
            id="first",
            actor_a="performer",
            socket_a="right_hand",
            actor_b="anchor_one",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
        ChoreographyContact(
            id="second",
            actor_a="performer",
            socket_a="right_hand",
            actor_b="anchor_two",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=2,
            contact_type="hand_touch",
        ),
    ]
    choreography = _choreography(
        contacts, ["performer", "anchor_one", "anchor_two"]
    )
    rigs = {
        actor_id: build_default_rig(actor_id)
        for actor_id in ["performer", "anchor_one", "anchor_two"]
    }
    poses = {actor_id: RigPose() for actor_id in rigs}
    bindings = [
        ContactIKBinding(
            contact_id=contact_id,
            driven_actor_id="performer",
            root_segment_id="upper_arm_r",
            mid_segment_id="forearm_r",
        )
        for contact_id in ["first", "second"]
    ]

    with pytest.raises(ValueError, match="cannot satisfy multiple active contacts"):
        solve_active_contact_set(choreography, rigs, poses, bindings, 1.0)
