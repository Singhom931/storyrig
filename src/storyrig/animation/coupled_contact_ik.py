"""Symmetric deterministic IK for coupled two-actor socket contacts."""

from __future__ import annotations

from math import hypot, isfinite

from pydantic import BaseModel, Field

from storyrig.animation.choreography import InteractionChoreography
from storyrig.animation.contact_ik import solve_socket_contact
from storyrig.animation.ik import BendDirection
from storyrig.core.models import Vec2
from storyrig.core.rig import CharacterRig, RigPose, evaluate_sockets


class CoupledContactIKBinding(BaseModel):
    """Select a two-bone chain on each participant for one shared contact."""

    contact_id: str = Field(min_length=1)
    root_segment_a: str = Field(min_length=1)
    mid_segment_a: str = Field(min_length=1)
    root_segment_b: str = Field(min_length=1)
    mid_segment_b: str = Field(min_length=1)
    bend_direction_a: BendDirection = 1
    bend_direction_b: BendDirection = 1


class CoupledContactIKResult(BaseModel):
    """Final socket positions and diagnostics for one coupled contact."""

    target_position: Vec2
    position_a: Vec2
    position_b: Vec2
    distance_error: float = Field(ge=0)
    reachable_a: bool
    reachable_b: bool
    clamped_a: bool
    clamped_b: bool


class CoupledContactSetIKResult(BaseModel):
    """Solved poses and convergence diagnostics for all active coupled contacts."""

    poses: dict[str, RigPose]
    contact_results: dict[str, CoupledContactIKResult]
    active_contact_ids: list[str]
    all_reachable: bool
    converged: bool
    max_distance_error: float = Field(ge=0)


def _is_ancestor(rig: CharacterRig, possible_ancestor: str, segment_id: str) -> bool:
    by_id = {segment.id: segment for segment in rig.segments}
    current = by_id[segment_id]
    while current.parent_id is not None:
        if current.parent_id == possible_ancestor:
            return True
        current = by_id[current.parent_id]
    return False


def solve_coupled_contact_set(
    choreography: InteractionChoreography,
    rigs: dict[str, CharacterRig],
    poses: dict[str, RigPose],
    bindings: list[CoupledContactIKBinding],
    time_seconds: float,
    *,
    tolerance: float = 1e-4,
) -> CoupledContactSetIKResult:
    """Move both participants' effectors toward each contact's shared midpoint.

    All target midpoints are computed from the initial socket positions before
    any pose is changed. Each participant's selected chain then solves toward
    the same midpoint. Multiple contacts can be solved in one pass when their
    driven chains are independent; duplicate or ancestor-overlapping roots are
    rejected because they would move one another's pivots.

    This symmetric solve avoids arbitrarily fixing one participant as an
    anchor. It is deterministic and does not mutate caller-owned poses.
    """
    if not isfinite(time_seconds):
        raise ValueError("Contact solve time must be finite")
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Contact solve tolerance must be finite and non-negative")
    current_time = min(max(time_seconds, 0.0), choreography.duration_seconds)

    contact_by_id = {contact.id: contact for contact in choreography.contacts}
    binding_by_id: dict[str, CoupledContactIKBinding] = {}
    for binding in bindings:
        if binding.contact_id not in contact_by_id:
            raise ValueError("Coupled contact binding references an unknown contact")
        if binding.contact_id in binding_by_id:
            raise ValueError("Coupled contact bindings must have unique contact IDs")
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
            f"Active choreography contacts are missing coupled IK bindings: {sorted(missing)}"
        )

    required_actors = {
        actor_id
        for contact in active_contacts
        for actor_id in (contact.actor_a, contact.actor_b)
    }
    missing_rigs = required_actors - set(rigs)
    missing_poses = required_actors - set(poses)
    if missing_rigs:
        raise ValueError(f"Coupled contact solve is missing rigs: {sorted(missing_rigs)}")
    if missing_poses:
        raise ValueError(f"Coupled contact solve is missing poses: {sorted(missing_poses)}")

    roots_by_actor: dict[str, list[str]] = {}
    for contact in active_contacts:
        binding = binding_by_id[contact.id]
        roots_by_actor.setdefault(contact.actor_a, []).append(binding.root_segment_a)
        roots_by_actor.setdefault(contact.actor_b, []).append(binding.root_segment_b)

    for actor_id, roots in roots_by_actor.items():
        rig = rigs[actor_id]
        if len(roots) != len(set(roots)):
            raise ValueError(
                f"Actor '{actor_id}' cannot use one IK root for multiple active contacts"
            )
        for index, root_id in enumerate(roots):
            if root_id not in {segment.id for segment in rig.segments}:
                raise ValueError(
                    f"Coupled contact references unknown IK root '{root_id}' "
                    f"on actor '{actor_id}'"
                )
            for other_root in roots[index + 1 :]:
                if other_root not in {segment.id for segment in rig.segments}:
                    raise ValueError(
                        f"Coupled contact references unknown IK root '{other_root}' "
                        f"on actor '{actor_id}'"
                    )
                if _is_ancestor(rig, root_id, other_root) or _is_ancestor(
                    rig, other_root, root_id
                ):
                    raise ValueError(
                        f"Actor '{actor_id}' has ancestor-overlapping contact IK chains"
                    )

    solved_poses = {
        actor_id: pose.model_copy(deep=True) for actor_id, pose in poses.items()
    }
    initial_targets: dict[str, Vec2] = {}
    for contact in active_contacts:
        sockets_a = {
            socket.id: socket
            for socket in evaluate_sockets(rigs[contact.actor_a], poses[contact.actor_a])
        }
        sockets_b = {
            socket.id: socket
            for socket in evaluate_sockets(rigs[contact.actor_b], poses[contact.actor_b])
        }
        if contact.socket_a not in sockets_a:
            raise ValueError(
                f"Contact '{contact.id}' references unknown socket '{contact.socket_a}' "
                f"on actor '{contact.actor_a}'"
            )
        if contact.socket_b not in sockets_b:
            raise ValueError(
                f"Contact '{contact.id}' references unknown socket '{contact.socket_b}' "
                f"on actor '{contact.actor_b}'"
            )
        position_a = sockets_a[contact.socket_a].position
        position_b = sockets_b[contact.socket_b].position
        initial_targets[contact.id] = Vec2(
            x=(position_a.x + position_b.x) / 2,
            y=(position_a.y + position_b.y) / 2,
        )

    reachability: dict[str, tuple[bool, bool, bool, bool, Vec2]] = {}
    for contact in active_contacts:
        binding = binding_by_id[contact.id]
        target = initial_targets[contact.id]
        result_a = solve_socket_contact(
            rigs[contact.actor_a],
            solved_poses[contact.actor_a],
            binding.root_segment_a,
            binding.mid_segment_a,
            contact.socket_a,
            target,
            bend_direction=binding.bend_direction_a,
        )
        solved_poses[contact.actor_a] = result_a.pose
        result_b = solve_socket_contact(
            rigs[contact.actor_b],
            solved_poses[contact.actor_b],
            binding.root_segment_b,
            binding.mid_segment_b,
            contact.socket_b,
            target,
            bend_direction=binding.bend_direction_b,
        )
        solved_poses[contact.actor_b] = result_b.pose
        reachability[contact.id] = (
            result_a.reachable,
            result_b.reachable,
            result_a.clamped,
            result_b.clamped,
            target,
        )

    contact_results: dict[str, CoupledContactIKResult] = {}
    for contact in active_contacts:
        sockets_a = {
            socket.id: socket
            for socket in evaluate_sockets(
                rigs[contact.actor_a], solved_poses[contact.actor_a]
            )
        }
        sockets_b = {
            socket.id: socket
            for socket in evaluate_sockets(
                rigs[contact.actor_b], solved_poses[contact.actor_b]
            )
        }
        position_a = sockets_a[contact.socket_a].position
        position_b = sockets_b[contact.socket_b].position
        error = hypot(
            position_a.x - position_b.x,
            position_a.y - position_b.y,
        )
        reachable_a, reachable_b, clamped_a, clamped_b, target = reachability[
            contact.id
        ]
        contact_results[contact.id] = CoupledContactIKResult(
            target_position=target,
            position_a=position_a,
            position_b=position_b,
            distance_error=error,
            reachable_a=reachable_a,
            reachable_b=reachable_b,
            clamped_a=clamped_a,
            clamped_b=clamped_b,
        )

    errors = [result.distance_error for result in contact_results.values()]
    max_error = max(errors, default=0.0)
    return CoupledContactSetIKResult(
        poses=solved_poses,
        contact_results=contact_results,
        active_contact_ids=active_ids,
        all_reachable=all(
            result.reachable_a and result.reachable_b
            for result in contact_results.values()
        ),
        converged=max_error <= tolerance,
        max_distance_error=max_error,
    )
