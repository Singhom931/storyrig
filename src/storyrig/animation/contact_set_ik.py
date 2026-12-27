"""Deterministic composition of independent active socket-contact IK constraints."""

from __future__ import annotations

from math import isfinite

from pydantic import BaseModel, Field

from storyrig.animation.choreography import (
    ChoreographyContact,
    InteractionChoreography,
)
from storyrig.animation.contact_ik import (
    SocketContactIKResult,
    solve_socket_contact,
)
from storyrig.animation.ik import BendDirection
from storyrig.core.rig import CharacterRig, RigPose, evaluate_sockets


class ContactIKBinding(BaseModel):
    """Select the actor and two-bone chain that will satisfy one contact."""

    contact_id: str = Field(min_length=1)
    driven_actor_id: str = Field(min_length=1)
    root_segment_id: str = Field(min_length=1)
    mid_segment_id: str = Field(min_length=1)
    bend_direction: BendDirection = 1


class ContactSetIKResult(BaseModel):
    """Solved actor poses and per-contact diagnostics for one shared time."""

    poses: dict[str, RigPose]
    contact_results: dict[str, SocketContactIKResult]
    active_contact_ids: list[str]
    all_reachable: bool
    max_distance_error: float = Field(ge=0)


def solve_active_contact_set(
    choreography: InteractionChoreography,
    rigs: dict[str, CharacterRig],
    poses: dict[str, RigPose],
    bindings: list[ContactIKBinding],
    time_seconds: float,
) -> ContactSetIKResult:
    """Solve all bound active contacts in one deterministic pass.

    Each binding drives one actor's named contact socket toward the other
    actor's socket. Multiple independent limbs on the same driven actor are
    supported. To avoid order-dependent cyclic solving, an actor cannot be
    both driven and an anchor in the same active contact set, and a driven
    actor cannot use the same chain for two contacts.

    The function copies the supplied poses and never mutates caller-owned data.
    """
    if not isfinite(time_seconds):
        raise ValueError("Contact solve time must be finite")
    current_time = min(max(time_seconds, 0.0), choreography.duration_seconds)

    contact_by_id = {contact.id: contact for contact in choreography.contacts}
    binding_by_id: dict[str, ContactIKBinding] = {}
    for binding in bindings:
        if binding.contact_id not in contact_by_id:
            raise ValueError("Contact IK binding references an unknown contact")
        if binding.contact_id in binding_by_id:
            raise ValueError("Contact IK bindings must have unique contact IDs")
        binding_by_id[binding.contact_id] = binding

    active_contacts = [
        contact
        for contact in choreography.contacts
        if contact.start_seconds <= current_time <= contact.end_seconds
    ]
    active_ids = [contact.id for contact in active_contacts]
    missing = [contact_id for contact_id in active_ids if contact_id not in binding_by_id]
    if missing:
        raise ValueError(
            f"Active choreography contacts are missing IK bindings: {sorted(missing)}"
        )

    driven_actors: set[str] = set()
    anchor_actors: set[str] = set()
    used_chains: set[tuple[str, str, str]] = set()
    for contact in active_contacts:
        binding = binding_by_id[contact.id]
        if binding.driven_actor_id == contact.actor_a:
            anchor_actor = contact.actor_b
        elif binding.driven_actor_id == contact.actor_b:
            anchor_actor = contact.actor_a
        else:
            raise ValueError(
                f"Driven actor for contact '{contact.id}' must be one of its participants"
            )
        driven_actors.add(binding.driven_actor_id)
        anchor_actors.add(anchor_actor)
        chain_key = (
            binding.driven_actor_id,
            binding.root_segment_id,
            binding.mid_segment_id,
        )
        if chain_key in used_chains:
            raise ValueError("A driven IK chain cannot satisfy multiple active contacts")
        used_chains.add(chain_key)

    if driven_actors & anchor_actors:
        raise ValueError(
            "An actor cannot be both driven and an anchor in the same contact set"
        )

    required_actors = driven_actors | anchor_actors
    missing_rigs = required_actors - set(rigs)
    missing_poses = required_actors - set(poses)
    if missing_rigs:
        raise ValueError(f"Contact solve is missing rigs for actors: {sorted(missing_rigs)}")
    if missing_poses:
        raise ValueError(f"Contact solve is missing poses for actors: {sorted(missing_poses)}")

    solved_poses = {
        actor_id: pose.model_copy(deep=True) for actor_id, pose in poses.items()
    }
    contact_results: dict[str, SocketContactIKResult] = {}
    for contact in active_contacts:
        binding = binding_by_id[contact.id]
        if binding.driven_actor_id == contact.actor_a:
            driven_socket_id = contact.socket_a
            anchor_actor_id = contact.actor_b
            anchor_socket_id = contact.socket_b
        else:
            driven_socket_id = contact.socket_b
            anchor_actor_id = contact.actor_a
            anchor_socket_id = contact.socket_a

        anchor_sockets = {
            socket.id: socket
            for socket in evaluate_sockets(
                rigs[anchor_actor_id], solved_poses[anchor_actor_id]
            )
        }
        if anchor_socket_id not in anchor_sockets:
            raise ValueError(
                f"Contact '{contact.id}' references unknown anchor socket "
                f"'{anchor_socket_id}' on actor '{anchor_actor_id}'"
            )

        result = solve_socket_contact(
            rigs[binding.driven_actor_id],
            solved_poses[binding.driven_actor_id],
            binding.root_segment_id,
            binding.mid_segment_id,
            driven_socket_id,
            anchor_sockets[anchor_socket_id].position,
            bend_direction=binding.bend_direction,
        )
        solved_poses[binding.driven_actor_id] = result.pose
        contact_results[contact.id] = result

    errors = [result.distance_error for result in contact_results.values()]
    return ContactSetIKResult(
        poses=solved_poses,
        contact_results=contact_results,
        active_contact_ids=active_ids,
        all_reachable=all(result.reachable for result in contact_results.values()),
        max_distance_error=max(errors, default=0.0),
    )
