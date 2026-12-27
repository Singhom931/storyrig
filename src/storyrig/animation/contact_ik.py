"""Deterministic IK for bringing a rig attachment socket to a world target."""

from __future__ import annotations

from math import acos, atan2, degrees, hypot, pi, radians

from pydantic import BaseModel, Field

from storyrig.animation.ik import BendDirection
from storyrig.core.models import Vec2
from storyrig.core.rig import (
    CharacterRig,
    RigPose,
    evaluate_rig,
    evaluate_sockets,
)


class SocketContactIKResult(BaseModel):
    """Solved pose and diagnostics for one socket-to-target contact."""

    pose: RigPose
    socket_id: str
    target_position: Vec2
    reached_position: Vec2
    reachable: bool
    clamped: bool
    distance_error: float = Field(ge=0)


def solve_socket_contact(
    rig: CharacterRig,
    pose: RigPose,
    root_segment_id: str,
    mid_segment_id: str,
    effector_socket_id: str,
    target_position: Vec2,
    *,
    bend_direction: BendDirection = 1,
) -> SocketContactIKResult:
    """Solve a two-bone chain so a descendant attachment socket reaches a target.

    The effector socket may be attached to the second segment or any of its
    descendants. Its current offset from the second segment's pivot is reduced
    to a local-space vector, so hand sockets beyond a forearm endpoint are
    handled without pretending that the forearm endpoint is the hand socket.

    Descendant local transforms and unrelated pose overrides are preserved.
    Targets outside the effective two-link reach are clamped and reported.
    """
    by_id = {segment.id: segment for segment in rig.segments}
    if root_segment_id not in by_id or mid_segment_id not in by_id:
        raise ValueError("IK chain references an unknown rig segment")
    root = by_id[root_segment_id]
    mid = by_id[mid_segment_id]
    if mid.parent_id != root.id:
        raise ValueError("IK segments must form a direct parent-child chain")
    if abs(mid.pivot.x - root.length) > 1e-6 or abs(mid.pivot.y) > 1e-6:
        raise ValueError("Child segment pivot must coincide with parent endpoint")

    sockets = {socket.id: socket for socket in rig.sockets}
    if effector_socket_id not in sockets:
        raise ValueError("IK effector references an unknown attachment socket")
    socket = sockets[effector_socket_id]

    current_segment_id = socket.segment_id
    while current_segment_id != mid.id:
        current_segment = by_id[current_segment_id]
        if current_segment.parent_id is None:
            raise ValueError("Effector socket must be attached to the IK chain's second segment or a descendant")
        current_segment_id = current_segment.parent_id

    evaluated = {segment.id: segment for segment in evaluate_rig(rig, pose)}
    evaluated_sockets = {
        item.id: item for item in evaluate_sockets(rig, pose)
    }
    root_start = evaluated[root.id].start
    mid_segment = evaluated[mid.id]
    effector_position = evaluated_sockets[effector_socket_id].position

    # Express the complete descendant socket offset in the second segment's
    # local frame. It rotates with the second segment during the IK solve.
    world_dx = effector_position.x - mid_segment.start.x
    world_dy = effector_position.y - mid_segment.start.y
    inverse_angle = radians(-mid_segment.angle_degrees)
    local_x = world_dx * __import__("math").cos(inverse_angle) - world_dy * __import__("math").sin(inverse_angle)
    local_y = world_dx * __import__("math").sin(inverse_angle) + world_dy * __import__("math").cos(inverse_angle)
    effector_length = hypot(local_x, local_y)
    if effector_length <= 1e-9:
        raise ValueError("Effector socket must not coincide with the second segment pivot")
    effector_angle = atan2(local_y, local_x)

    first_length = root.length
    dx = target_position.x - root_start.x
    dy = target_position.y - root_start.y
    target_distance = hypot(dx, dy)
    epsilon = min(first_length, effector_length, 1.0) * 1e-6
    minimum_distance = abs(first_length - effector_length) + epsilon
    maximum_distance = first_length + effector_length - epsilon
    solved_distance = min(max(target_distance, minimum_distance), maximum_distance)
    clamped = abs(solved_distance - target_distance) > 1e-8

    target_angle = (
        atan2(dy, dx)
        if target_distance > 1e-9
        else radians(evaluated[root.id].angle_degrees)
    )
    root_cosine = (
        first_length * first_length
        + solved_distance * solved_distance
        - effector_length * effector_length
    ) / (2.0 * first_length * solved_distance)
    root_offset = acos(max(-1.0, min(1.0, root_cosine)))
    desired_root_world = target_angle - bend_direction * root_offset

    effector_cosine = (
        effector_length * effector_length
        + solved_distance * solved_distance
        - first_length * first_length
    ) / (2.0 * effector_length * solved_distance)
    effector_offset = acos(max(-1.0, min(1.0, effector_cosine)))
    desired_effector_world = target_angle + bend_direction * effector_offset
    desired_mid_world = desired_effector_world - effector_angle

    parent_world_angle = (
        0.0
        if root.parent_id is None
        else evaluated[root.parent_id].angle_degrees
    )
    overrides = dict(pose.angle_overrides)
    overrides[root.id] = (
        degrees(desired_root_world)
        - parent_world_angle
        - root.angle_degrees
    )
    overrides[mid.id] = (
        degrees(desired_mid_world - desired_root_world)
        - mid.angle_degrees
    )
    solved_pose = pose.model_copy(update={"angle_overrides": overrides})

    solved_sockets = {
        item.id: item for item in evaluate_sockets(rig, solved_pose)
    }
    reached = solved_sockets[effector_socket_id].position
    error = hypot(
        target_position.x - reached.x,
        target_position.y - reached.y,
    )
    return SocketContactIKResult(
        pose=solved_pose,
        socket_id=effector_socket_id,
        target_position=target_position,
        reached_position=reached,
        reachable=not clamped,
        clamped=clamped,
        distance_error=error,
    )
