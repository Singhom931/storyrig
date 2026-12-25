from __future__ import annotations

from math import acos, atan2, cos, degrees, hypot, isfinite, radians, sin
from typing import Literal

from pydantic import BaseModel, Field

from storyrig.core.models import Vec2
from storyrig.core.rig import CharacterRig, RigPose, evaluate_rig


class TwoBoneIKResult(BaseModel):
    """World-space solution for a two-segment chain."""

    root: Vec2
    joint: Vec2
    end_effector: Vec2
    upper_angle_degrees: float
    lower_angle_degrees: float
    reached_target: bool


class IKConstraint(BaseModel):
    """A weighted two-bone target with an optional world-space pole vector."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    root_segment_id: str
    mid_segment_id: str
    target: Vec2
    pole_vector: Vec2 | None = None
    bend_direction: Literal[-1, 1] = 1
    weight: float = Field(default=1, ge=0, le=1)


def solve_two_bone_ik(
    root: Vec2,
    target: Vec2,
    upper_length: float,
    lower_length: float,
    *,
    bend_direction: Literal[-1, 1] = 1,
    pole_vector: Vec2 | None = None,
) -> TwoBoneIKResult:
    """Solve a planar two-bone chain, clamping targets outside its reachable range.

    Angles are world-space degrees, measured counter-clockwise from +X.
    The bend direction selects which side of the root-to-target line the joint uses.
    """
    values = (root.x, root.y, target.x, target.y, upper_length, lower_length)
    if not all(isfinite(value) for value in values):
        raise ValueError("IK inputs must be finite numbers")
    if upper_length <= 0 or lower_length <= 0:
        raise ValueError("Bone lengths must be greater than zero")
    if bend_direction not in (-1, 1):
        raise ValueError("bend_direction must be -1 or 1")

    dx, dy = target.x - root.x, target.y - root.y
    requested_distance = hypot(dx, dy)
    minimum = abs(upper_length - lower_length)
    maximum = upper_length + lower_length
    distance = min(max(requested_distance, minimum), maximum)

    if pole_vector is not None:
        pole_dx = pole_vector.x - root.x
        pole_dy = pole_vector.y - root.y
        side = dx * pole_dy - dy * pole_dx
        if abs(side) > 1e-12:
            bend_direction = 1 if side > 0 else -1

    target_angle = atan2(dy, dx) if requested_distance > 1e-12 else 0.0
    safe_distance = max(distance, 1e-12)
    cosine = (
        distance * distance + upper_length * upper_length - lower_length * lower_length
    ) / (2 * safe_distance * upper_length)
    offset = acos(max(-1.0, min(1.0, cosine)))
    upper_angle = target_angle + bend_direction * offset
    joint = Vec2(
        x=root.x + cos(upper_angle) * upper_length,
        y=root.y + sin(upper_angle) * upper_length,
    )

    if distance <= 1e-12:
        lower_angle = upper_angle + radians(180)
        end = Vec2(x=root.x, y=root.y)
    else:
        end = Vec2(
            x=root.x + cos(target_angle) * distance,
            y=root.y + sin(target_angle) * distance,
        )
        lower_angle = atan2(end.y - joint.y, end.x - joint.x)

    return TwoBoneIKResult(
        root=root,
        joint=joint,
        end_effector=end,
        upper_angle_degrees=degrees(upper_angle),
        lower_angle_degrees=degrees(lower_angle),
        reached_target=abs(distance - requested_distance) <= 1e-9,
    )


def apply_two_bone_ik(
    rig: CharacterRig,
    pose: RigPose,
    root_segment_id: str,
    mid_segment_id: str,
    target: Vec2,
    *,
    bend_direction: Literal[-1, 1] = 1,
    pole_vector: Vec2 | None = None,
) -> RigPose:
    """Return a pose with a parent-child segment pair aimed at the target.

    The root segment's existing start position is retained. Returned overrides
    are local to the rig hierarchy and can be passed to evaluate_rig.
    """
    by_id = {segment.id: segment for segment in rig.segments}
    if root_segment_id not in by_id or mid_segment_id not in by_id:
        raise ValueError("IK chain references an unknown rig segment")
    root_segment = by_id[root_segment_id]
    mid_segment = by_id[mid_segment_id]
    if mid_segment.parent_id != root_segment_id:
        raise ValueError("IK mid segment must be a direct child of the root segment")

    evaluated = {segment.id: segment for segment in evaluate_rig(rig, pose)}
    root_world = evaluated[root_segment_id]
    parent_world_angle = (
        evaluated[root_segment.parent_id].angle_degrees
        if root_segment.parent_id is not None
        else 0.0
    )
    solution = solve_two_bone_ik(
        root_world.start,
        target,
        root_segment.length,
        mid_segment.length,
        bend_direction=bend_direction,
        pole_vector=pole_vector,
    )

    overrides = dict(pose.angle_overrides)
    root_local_angle = solution.upper_angle_degrees - parent_world_angle
    overrides[root_segment_id] = root_local_angle - root_segment.angle_degrees
    mid_local_angle = solution.lower_angle_degrees - solution.upper_angle_degrees
    overrides[mid_segment_id] = mid_local_angle - mid_segment.angle_degrees
    return pose.model_copy(update={"angle_overrides": overrides})



def apply_ik_constraints(
    rig: CharacterRig,
    pose: RigPose,
    constraints: list[IKConstraint],
) -> RigPose:
    """Apply ordered, weighted IK constraints over an animated/base rig pose."""
    result = pose
    seen: set[str] = set()
    for constraint in constraints:
        if constraint.id in seen:
            raise ValueError("IK constraint IDs must be unique")
        seen.add(constraint.id)
        if constraint.weight == 0:
            continue
        solved = apply_two_bone_ik(
            rig,
            result,
            constraint.root_segment_id,
            constraint.mid_segment_id,
            constraint.target,
            bend_direction=constraint.bend_direction,
            pole_vector=constraint.pole_vector,
        )
        blended = dict(result.angle_overrides)
        for segment_id in (constraint.root_segment_id, constraint.mid_segment_id):
            current = blended.get(segment_id, 0.0)
            target_angle = solved.angle_overrides[segment_id]
            delta = (target_angle - current + 180) % 360 - 180
            blended[segment_id] = current + delta * constraint.weight
        result = result.model_copy(update={"angle_overrides": blended})
    return result
