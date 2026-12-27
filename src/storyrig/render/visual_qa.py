"""Deterministic inter-character collision diagnostics."""

from __future__ import annotations

from math import hypot, isfinite

from pydantic import BaseModel, Field

from storyrig.core.ik import apply_ik_constraints
from storyrig.animation.choreography import InteractionChoreography, sample_choreography
from storyrig.core.rig import CharacterRig, RigPose, evaluate_rig, evaluate_sockets
from storyrig.render.scene_svg import ScenePreviewRequest


class SegmentCollision(BaseModel):
    actor_a: str
    segment_a: str
    actor_b: str
    segment_b: str
    centerline_distance: float = Field(ge=0)
    penetration_depth: float = Field(ge=0)


class SceneCollisionReport(BaseModel):
    collisions: list[SegmentCollision]
    total_collision_count: int = Field(ge=0)
    max_penetration_depth: float = Field(ge=0)
    truncated: bool
    collision_free: bool


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _orientation(a, b, c):
    return _cross((b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1]))


def _on_segment(a, b, p):
    return (
        min(a[0], b[0]) - 1e-9 <= p[0] <= max(a[0], b[0]) + 1e-9
        and min(a[1], b[1]) - 1e-9 <= p[1] <= max(a[1], b[1]) + 1e-9
    )


def _intersects(a, b, c, d):
    o1, o2 = _orientation(a, b, c), _orientation(a, b, d)
    o3, o4 = _orientation(c, d, a), _orientation(c, d, b)
    if (((o1 > 1e-9 and o2 < -1e-9) or (o1 < -1e-9 and o2 > 1e-9))
        and ((o3 > 1e-9 and o4 < -1e-9) or (o3 < -1e-9 and o4 > 1e-9))):
        return True
    return (
        (abs(o1) <= 1e-9 and _on_segment(a, b, c))
        or (abs(o2) <= 1e-9 and _on_segment(a, b, d))
        or (abs(o3) <= 1e-9 and _on_segment(c, d, a))
        or (abs(o4) <= 1e-9 and _on_segment(c, d, b))
    )


def _point_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length_squared = dx * dx + dy * dy
    if length_squared <= 1e-18:
        return hypot(p[0] - a[0], p[1] - a[1])
    t = min(max(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length_squared, 0), 1)
    return hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _segment_distance(a, b, c, d):
    if _intersects(a, b, c, d):
        return 0.0
    return min(
        _point_distance(a, c, d), _point_distance(b, c, d),
        _point_distance(c, a, b), _point_distance(d, a, b),
    )


def _world_segments(character):
    sign = -1.0 if character.facing == "left" else 1.0
    pose = apply_ik_constraints(character.rig, character.pose, character.ik_constraints)
    return [
        (
            segment,
            (character.position.x + sign * segment.start.x, character.position.y + segment.start.y),
            (character.position.x + sign * segment.end.x, character.position.y + segment.end.y),
        )
        for segment in evaluate_rig(character.rig, pose)
    ]


def choreography_contact_exclusions(
    choreography: InteractionChoreography,
    rigs: dict[str, CharacterRig],
    time_seconds: float,
) -> set[tuple[str, str, str, str]]:
    """Map active authored socket contacts to segment pairs excluded from collision QA.

    Exclusions are limited to the named socket-bearing segments and the authored
    contact window. This intentionally does not suppress other body-part pairs.
    """
    sample = sample_choreography(choreography, time_seconds)
    active_ids = set(sample.active_contact_ids)
    if not active_ids:
        return set()

    socket_maps = {}
    for participant in choreography.participants:
        rig = rigs.get(participant.actor_id)
        if rig is None:
            raise ValueError(
                f"Choreography actor '{participant.actor_id}' has no scene rig"
            )
        socket_maps[participant.actor_id] = {
            socket.id: socket for socket in evaluate_sockets(rig, RigPose())
        }

    exclusions: set[tuple[str, str, str, str]] = set()
    for contact in choreography.contacts:
        if contact.id not in active_ids:
            continue
        socket_a = socket_maps[contact.actor_a].get(contact.socket_a)
        socket_b = socket_maps[contact.actor_b].get(contact.socket_b)
        if socket_a is None:
            raise ValueError(
                f"Choreography contact '{contact.id}' references unknown socket "
                f"'{contact.socket_a}' on actor '{contact.actor_a}'"
            )
        if socket_b is None:
            raise ValueError(
                f"Choreography contact '{contact.id}' references unknown socket "
                f"'{contact.socket_b}' on actor '{contact.actor_b}'"
            )
        if contact.actor_a < contact.actor_b:
            exclusions.add((
                contact.actor_a, socket_a.segment_id,
                contact.actor_b, socket_b.segment_id,
            ))
        else:
            exclusions.add((
                contact.actor_b, socket_b.segment_id,
                contact.actor_a, socket_a.segment_id,
            ))
    return exclusions


def analyze_scene_collisions(
    request: ScenePreviewRequest,
    *,
    ignored_pairs: set[tuple[str, str, str, str]] | None = None,
    tolerance: float = 0.5,
    max_results: int = 500,
) -> SceneCollisionReport:
    """Find inter-character overlaps using capsules around evaluated rig segments.

    Ignored pairs are canonical (actor_a, segment_a, actor_b, segment_b)
    tuples, with actor_a sorted before actor_b. This is a diagnostic only:
    it does not resolve collisions or model props and soft-body deformation.
    """
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Collision tolerance must be finite and non-negative")
    if max_results < 1:
        raise ValueError("max_results must be positive")
    ignored = ignored_pairs or set()
    actors = [
        (character.definition.id, _world_segments(character))
        for character in sorted(request.characters, key=lambda item: item.definition.id)
    ]
    findings: list[SegmentCollision] = []
    total = 0
    maximum = 0.0
    for index, (actor_a, segments_a) in enumerate(actors):
        for actor_b, segments_b in actors[index + 1:]:
            actor_bounds_a = (
                min(min(a[0], b[0]) - s.thickness / 2 for s, a, b in segments_a),
                min(min(a[1], b[1]) - s.thickness / 2 for s, a, b in segments_a),
                max(max(a[0], b[0]) + s.thickness / 2 for s, a, b in segments_a),
                max(max(a[1], b[1]) + s.thickness / 2 for s, a, b in segments_a),
            )
            actor_bounds_b = (
                min(min(a[0], b[0]) - s.thickness / 2 for s, a, b in segments_b),
                min(min(a[1], b[1]) - s.thickness / 2 for s, a, b in segments_b),
                max(max(a[0], b[0]) + s.thickness / 2 for s, a, b in segments_b),
                max(max(a[1], b[1]) + s.thickness / 2 for s, a, b in segments_b),
            )
            if (actor_bounds_a[2] < actor_bounds_b[0] or actor_bounds_b[2] < actor_bounds_a[0]
                or actor_bounds_a[3] < actor_bounds_b[1] or actor_bounds_b[3] < actor_bounds_a[1]):
                continue
            for seg_a, start_a, end_a in segments_a:
                radius_a = seg_a.thickness / 2
                a_box = (min(start_a[0], end_a[0]) - radius_a,
                         min(start_a[1], end_a[1]) - radius_a,
                         max(start_a[0], end_a[0]) + radius_a,
                         max(start_a[1], end_a[1]) + radius_a)
                for seg_b, start_b, end_b in segments_b:
                    if (actor_a, seg_a.id, actor_b, seg_b.id) in ignored:
                        continue
                    radius_b = seg_b.thickness / 2
                    b_box = (min(start_b[0], end_b[0]) - radius_b,
                             min(start_b[1], end_b[1]) - radius_b,
                             max(start_b[0], end_b[0]) + radius_b,
                             max(start_b[1], end_b[1]) + radius_b)
                    if (a_box[2] + tolerance < b_box[0] or b_box[2] + tolerance < a_box[0]
                        or a_box[3] + tolerance < b_box[1] or b_box[3] + tolerance < a_box[1]):
                        continue
                    distance = _segment_distance(start_a, end_a, start_b, end_b)
                    penetration = radius_a + radius_b - distance
                    if penetration <= tolerance:
                        continue
                    total += 1
                    maximum = max(maximum, penetration)
                    if len(findings) < max_results:
                        findings.append(SegmentCollision(
                            actor_a=actor_a, segment_a=seg_a.id,
                            actor_b=actor_b, segment_b=seg_b.id,
                            centerline_distance=distance,
                            penetration_depth=penetration,
                        ))
    findings.sort(key=lambda item: (
        -item.penetration_depth, item.actor_a, item.segment_a, item.actor_b, item.segment_b
    ))
    return SceneCollisionReport(
        collisions=findings, total_collision_count=total,
        max_penetration_depth=maximum, truncated=total > len(findings),
        collision_free=total == 0,
    )
