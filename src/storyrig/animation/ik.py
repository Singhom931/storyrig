"""Deterministic planar inverse kinematics for two-segment rig chains."""

from __future__ import annotations

from math import acos, atan2, degrees, hypot, pi, radians

from typing import Literal

from pydantic import BaseModel, Field

from storyrig.core.models import Vec2
from storyrig.core.rig import CharacterRig, RigPose, evaluate_rig


BendDirection = Literal[-1, 1]


class TwoBoneIKResult(BaseModel):
    """Solved pose and diagnostics for a two-segment planar IK chain."""

    pose: RigPose
    target: Vec2
    reached_position: Vec2
    reachable: bool
    clamped: bool
    distance_error: float = Field(ge=0)


def solve_two_bone_ik(
    rig: CharacterRig,
    pose: RigPose,
    root_segment_id: str,
    mid_segment_id: str,
    target: Vec2,
    *,
    bend_direction: BendDirection = 1,
) -> TwoBoneIKResult:
    """Solve a planar two-bone chain while preserving all unrelated pose channels.

    The two segments must form a direct parent-child chain, with the child's
    pivot at the end of the parent segment. The target is the endpoint of the
    second segment (for an arm, normally the wrist/hand attachment point).

    Targets outside the chain's reachable annulus are clamped to the nearest
    reachable distance. The returned diagnostics make that limitation
    explicit instead of silently claiming that an unreachable target was met.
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

    evaluated = {segment.id: segment for segment in evaluate_rig(rig, pose)}
    shoulder = evaluated[root.id].start
    parent_world_angle = (
        0.0
        if root.parent_id is None
        else evaluated[root.parent_id].angle_degrees
    )
    first_length = root.length
    second_length = mid.length
    dx = target.x - shoulder.x
    dy = target.y - shoulder.y
    target_distance = hypot(dx, dy)

    epsilon = min(first_length, second_length, 1.0) * 1e-6
    minimum_distance = abs(first_length - second_length) + epsilon
    maximum_distance = first_length + second_length - epsilon
    solved_distance = min(max(target_distance, minimum_distance), maximum_distance)
    clamped = abs(solved_distance - target_distance) > 1e-8

    target_angle = (
        atan2(dy, dx)
        if target_distance > 1e-9
        else radians(evaluated[root.id].angle_degrees)
    )
    shoulder_cosine = (
        first_length * first_length
        + solved_distance * solved_distance
        - second_length * second_length
    ) / (2.0 * first_length * solved_distance)
    shoulder_offset = acos(max(-1.0, min(1.0, shoulder_cosine)))
    desired_root_world = target_angle - bend_direction * shoulder_offset

    elbow_cosine = (
        first_length * first_length
        + second_length * second_length
        - solved_distance * solved_distance
    ) / (2.0 * first_length * second_length)
    elbow_angle = acos(max(-1.0, min(1.0, elbow_cosine)))
    desired_mid_local = bend_direction * (pi - elbow_angle)

    overrides = dict(pose.angle_overrides)
    overrides[root.id] = (
        degrees(desired_root_world)
        - parent_world_angle
        - root.angle_degrees
    )
    overrides[mid.id] = degrees(desired_mid_local) - mid.angle_degrees
    solved_pose = pose.model_copy(update={"angle_overrides": overrides})

    solved_segments = {
        segment.id: segment for segment in evaluate_rig(rig, solved_pose)
    }
    reached = solved_segments[mid.id].end
    error = hypot(target.x - reached.x, target.y - reached.y)
    return TwoBoneIKResult(
        pose=solved_pose,
        target=target,
        reached_position=reached,
        reachable=not clamped,
        clamped=clamped,
        distance_error=error,
    )
