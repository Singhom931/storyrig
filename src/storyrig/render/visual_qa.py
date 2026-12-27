"""Deterministic inter-character collision diagnostics."""

from __future__ import annotations

from math import hypot, isfinite

from pydantic import BaseModel, Field

from storyrig.animation.choreography import InteractionChoreography, sample_choreography
from storyrig.animation.timeline import AnimationTimeline
from storyrig.core.ik import apply_ik_constraints
from storyrig.core.models import Vec2
from storyrig.core.rig import CharacterRig, evaluate_rig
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


class CollisionRootOffset(BaseModel):
    """A suggested, non-applied world-space translation for one actor."""

    actor_id: str
    x: float = Field(allow_inf_nan=False)
    y: float = Field(allow_inf_nan=False)


class CollisionSeparationProposal(BaseModel):
    """Bounded root-translation suggestions derived from a collision report."""

    offsets: list[CollisionRootOffset]
    collisions_considered: int = Field(ge=0)
    source_report_truncated: bool
    max_displacement: float = Field(ge=0)
    clearance: float = Field(ge=0)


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
            socket.id: socket.segment_id for socket in rig.sockets
        }

    exclusions: set[tuple[str, str, str, str]] = set()
    for contact in choreography.contacts:
        if contact.id not in active_ids:
            continue
        segment_a = socket_maps[contact.actor_a].get(contact.socket_a)
        segment_b = socket_maps[contact.actor_b].get(contact.socket_b)
        if segment_a is None:
            raise ValueError(
                f"Choreography contact '{contact.id}' references unknown socket "
                f"'{contact.socket_a}' on actor '{contact.actor_a}'"
            )
        if segment_b is None:
            raise ValueError(
                f"Choreography contact '{contact.id}' references unknown socket "
                f"'{contact.socket_b}' on actor '{contact.actor_b}'"
            )
        if contact.actor_a < contact.actor_b:
            exclusions.add((
                contact.actor_a, segment_a,
                contact.actor_b, segment_b,
            ))
        else:
            exclusions.add((
                contact.actor_b, segment_b,
                contact.actor_a, segment_a,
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


class TimelineCollisionFinding(BaseModel):
    """One segment collision observed at a specific sampled timeline time."""

    time_seconds: float = Field(ge=0)
    collision: SegmentCollision


class TimelineCollisionReport(BaseModel):
    """Bounded collision summary across explicitly sampled timeline frames."""

    sample_times: list[float]
    frames_checked: int = Field(ge=0)
    frames_with_collisions: int = Field(ge=0)
    total_collision_count: int = Field(ge=0)
    max_penetration_depth: float = Field(ge=0)
    collisions: list[TimelineCollisionFinding]
    truncated: bool
    collision_free: bool


def analyze_timeline_collisions(
    scene: ScenePreviewRequest,
    timeline: AnimationTimeline,
    sample_times: list[float],
    *,
    choreography: InteractionChoreography | None = None,
    tolerance: float = 0.5,
    max_results: int = 500,
) -> TimelineCollisionReport:
    """Analyze collision diagnostics at explicit, ordered timeline timestamps.

    Every frame is evaluated through the same scene-frame path used for
    rendering, so actor channels, facing, IK, and active choreography contacts
    are applied before collision analysis. Sampling is intentionally explicit:
    callers choose frame times or derive them from their render frame rate.
    """
    if not sample_times:
        raise ValueError("sample_times must contain at least one timestamp")
    if len(sample_times) > 10_000:
        raise ValueError("sample_times cannot exceed 10000 timestamps")
    if any(not isfinite(value) or value < 0 or value > timeline.duration_seconds
           for value in sample_times):
        raise ValueError("sample_times must be finite and within timeline duration")
    if any(right <= left for left, right in zip(sample_times, sample_times[1:], strict=False)):
        raise ValueError("sample_times must be strictly increasing")
    if max_results < 1:
        raise ValueError("max_results must be positive")

    from storyrig.render.scene_svg import SceneFrameRequest, render_scene_frame

    findings: list[TimelineCollisionFinding] = []
    total_collisions = 0
    frames_with_collisions = 0
    maximum_penetration = 0.0
    truncated = False
    previous_time = -1.0
    for time_seconds in sample_times:
        remaining = max_results - len(findings)
        frame = render_scene_frame(
            SceneFrameRequest(
                scene=scene,
                timeline=timeline,
                time_seconds=time_seconds,
                previous_time_seconds=previous_time,
                include_collision_report=True,
                choreography=choreography,
            )
        )
        report = SceneCollisionReport.model_validate(frame["collision_report"])
        previous_time = time_seconds
        if report.total_collision_count:
            frames_with_collisions += 1
        total_collisions += report.total_collision_count
        maximum_penetration = max(
            maximum_penetration, report.max_penetration_depth
        )
        if remaining:
            findings.extend(
                TimelineCollisionFinding(
                    time_seconds=time_seconds, collision=collision
                )
                for collision in report.collisions[:remaining]
            )
        if report.truncated or report.total_collision_count > remaining:
            truncated = True

    return TimelineCollisionReport(
        sample_times=sample_times,
        frames_checked=len(sample_times),
        frames_with_collisions=frames_with_collisions,
        total_collision_count=total_collisions,
        max_penetration_depth=maximum_penetration,
        collisions=findings,
        truncated=truncated,
        collision_free=total_collisions == 0,
    )


def suggest_collision_separation(
    request: ScenePreviewRequest,
    report: SceneCollisionReport | None = None,
    *,
    movable_actor_ids: set[str] | None = None,
    clearance: float = 2.0,
    max_displacement: float = 80.0,
) -> CollisionSeparationProposal:
    """Suggest bounded root offsets without changing the supplied scene.

    Each reported actor pair contributes a symmetric separation vector based
    on actor root positions and deepest segment penetration. If only one actor
    is movable, it receives the full pair displacement. Multiple pair
    suggestions are accumulated and each final vector is clamped.

    These are coarse placement hints, not a collision solver: articulated
    limbs, fixed contacts, props, and secondary effects must be re-evaluated
    before a caller applies any suggestion.
    """
    if not isfinite(clearance) or clearance < 0:
        raise ValueError("clearance must be finite and non-negative")
    if not isfinite(max_displacement) or max_displacement <= 0:
        raise ValueError("max_displacement must be finite and positive")

    source = report if report is not None else analyze_scene_collisions(request)
    actor_positions = {
        character.definition.id: character.position
        for character in request.characters
    }
    movable = (
        set(actor_positions)
        if movable_actor_ids is None
        else set(movable_actor_ids)
    )
    unknown = movable - set(actor_positions)
    if unknown:
        raise ValueError("Unknown movable actor IDs: " + ", ".join(sorted(unknown)))

    pair_penetration: dict[tuple[str, str], float] = {}
    for collision in source.collisions:
        pair = (collision.actor_a, collision.actor_b)
        pair_penetration[pair] = max(
            pair_penetration.get(pair, 0.0), collision.penetration_depth
        )

    accumulated = {actor_id: [0.0, 0.0] for actor_id in sorted(movable)}
    for (actor_a, actor_b), penetration in sorted(pair_penetration.items()):
        if actor_a not in actor_positions or actor_b not in actor_positions:
            raise ValueError("Collision report references an actor missing from the scene")
        can_move_a = actor_a in movable
        can_move_b = actor_b in movable
        if not can_move_a and not can_move_b:
            continue

        position_a = actor_positions[actor_a]
        position_b = actor_positions[actor_b]
        dx = position_b.x - position_a.x
        dy = position_b.y - position_a.y
        distance = hypot(dx, dy)
        if distance <= 1e-9:
            dx, dy, distance = 1.0, 0.0, 1.0
        else:
            dx /= distance
            dy /= distance

        required = penetration + clearance
        if can_move_a and can_move_b:
            share_a = share_b = required / 2
        elif can_move_a:
            share_a, share_b = required, 0.0
        else:
            share_a, share_b = 0.0, required

        if can_move_a:
            accumulated[actor_a][0] -= dx * share_a
            accumulated[actor_a][1] -= dy * share_a
        if can_move_b:
            accumulated[actor_b][0] += dx * share_b
            accumulated[actor_b][1] += dy * share_b

    offsets = []
    for actor_id, (offset_x, offset_y) in sorted(accumulated.items()):
        magnitude = hypot(offset_x, offset_y)
        if magnitude > max_displacement:
            scale = max_displacement / magnitude
            offset_x *= scale
            offset_y *= scale
        if hypot(offset_x, offset_y) > 1e-9:
            offsets.append(
                CollisionRootOffset(actor_id=actor_id, x=offset_x, y=offset_y)
            )

    return CollisionSeparationProposal(
        offsets=offsets,
        collisions_considered=len(source.collisions),
        source_report_truncated=source.truncated,
        max_displacement=max_displacement,
        clearance=clearance,
    )


def apply_collision_separation_proposal(
    request: ScenePreviewRequest,
    proposal: CollisionSeparationProposal,
) -> ScenePreviewRequest:
    """Apply a proposal to a validated copy of a scene, never the input object.

    This helper only applies root translations. It does not promise that the
    resulting scene is collision-free; callers must re-run collision QA and
    reject or revise the candidate when other constraints are affected.
    """
    characters = {
        character.definition.id: character
        for character in request.characters
    }
    offsets: dict[str, CollisionRootOffset] = {}
    for offset in proposal.offsets:
        if offset.actor_id not in characters:
            raise ValueError(
                f"Collision proposal references unknown actor: {offset.actor_id}"
            )
        if offset.actor_id in offsets:
            raise ValueError(
                f"Collision proposal contains duplicate actor offset: {offset.actor_id}"
            )
        if not isfinite(offset.x) or not isfinite(offset.y):
            raise ValueError("Collision proposal offsets must be finite")
        offsets[offset.actor_id] = offset

    updated_characters = []
    for actor_id, character in characters.items():
        offset = offsets.get(actor_id)
        if offset is None:
            updated_characters.append(character)
            continue
        updated_position = Vec2(
            x=character.position.x + offset.x,
            y=character.position.y + offset.y,
        )
        updated_characters.append(
            character.model_copy(update={"position": updated_position})
        )

    return request.model_copy(update={"characters": updated_characters})


class CollisionSeparationEvaluation(BaseModel):
    """Before/after QA result for a proposed scene correction."""

    scene: ScenePreviewRequest
    before: SceneCollisionReport
    after: SceneCollisionReport
    accepted: bool


def evaluate_collision_separation(
    request: ScenePreviewRequest,
    proposal: CollisionSeparationProposal,
    *,
    before_report: SceneCollisionReport | None = None,
    ignored_pairs: set[tuple[str, str, str, str]] | None = None,
    tolerance: float = 0.5,
    max_results: int = 500,
) -> CollisionSeparationEvaluation:
    """Apply a proposal to a copy and accept it only when both QA metrics improve safely.

    A candidate is accepted only if collision count and maximum penetration
    both do not increase, and at least one strictly decreases. Otherwise the
    returned scene is the original request. This conservative gate avoids
    trading fewer collisions for a more severe overlap (or vice versa).
    """
    before = before_report or analyze_scene_collisions(
        request,
        ignored_pairs=ignored_pairs,
        tolerance=tolerance,
        max_results=max_results,
    )
    candidate = apply_collision_separation_proposal(request, proposal)
    after = analyze_scene_collisions(
        candidate,
        ignored_pairs=ignored_pairs,
        tolerance=tolerance,
        max_results=max_results,
    )
    accepted = (
        after.total_collision_count <= before.total_collision_count
        and after.max_penetration_depth <= before.max_penetration_depth
        and (
            after.total_collision_count < before.total_collision_count
            or after.max_penetration_depth < before.max_penetration_depth
        )
    )
    return CollisionSeparationEvaluation(
        scene=candidate if accepted else request,
        before=before,
        after=after,
        accepted=accepted,
    )



class TimelineContactFinding(BaseModel):
    """One active choreography socket contact measured at a sampled time."""

    time_seconds: float = Field(ge=0)
    contact_id: str
    distance: float = Field(ge=0)


class TimelineContactReport(BaseModel):
    """Socket-separation diagnostics for active choreography contacts."""

    sample_times: list[float]
    contacts_checked: int = Field(ge=0)
    findings: list[TimelineContactFinding]
    max_distance: float = Field(ge=0)


def analyze_timeline_contacts(
    scene: ScenePreviewRequest,
    timeline: AnimationTimeline,
    choreography: InteractionChoreography,
    sample_times: list[float],
) -> TimelineContactReport:
    """Measure active authored socket distances using evaluated timeline poses.

    Actor position, facing, animation channels, and configured/director IK are
    resolved through the same character-state helper used by scene rendering.
    This reports contact quality; it does not run a contact IK solver.
    """
    if not sample_times:
        raise ValueError("sample_times must contain at least one timestamp")
    if len(sample_times) > 10_000:
        raise ValueError("sample_times cannot exceed 10000 timestamps")
    if any(
        not isfinite(value) or value < 0 or value > timeline.duration_seconds
        for value in sample_times
    ):
        raise ValueError("sample_times must be finite and within timeline duration")
    if any(
        right <= left
        for left, right in zip(sample_times, sample_times[1:], strict=False)
    ):
        raise ValueError("sample_times must be strictly increasing")
    if any(value > choreography.duration_seconds for value in sample_times):
        raise ValueError("sample_times must be within choreography duration")

    from storyrig.animation.choreography import sample_choreography
    from storyrig.core.rig import evaluate_sockets
    from storyrig.render.scene_svg import _sample_character_state

    characters = {
        character.definition.id: character for character in scene.characters
    }
    socket_positions: dict[tuple[float, str, str], Vec2] = {}
    findings: list[TimelineContactFinding] = []
    for time_seconds in sample_times:
        sample = sample_choreography(choreography, time_seconds)
        active = set(sample.active_contact_ids)
        if not active:
            continue
        for contact in choreography.contacts:
            if contact.id not in active:
                continue
            for actor_id, socket_id in (
                (contact.actor_a, contact.socket_a),
                (contact.actor_b, contact.socket_b),
            ):
                character = characters.get(actor_id)
                if character is None:
                    raise ValueError(
                        f"Choreography actor '{actor_id}' has no scene character"
                    )
                position, facing, pose = _sample_character_state(
                    character, timeline, time_seconds
                )
                sockets = {
                    item.id: item
                    for item in evaluate_sockets(character.rig, pose)
                }
                socket = sockets.get(socket_id)
                if socket is None:
                    raise ValueError(
                        f"Choreography contact '{contact.id}' references unknown "
                        f"socket '{socket_id}' on actor '{actor_id}'"
                    )
                sign = -1.0 if facing == "left" else 1.0
                socket_positions[(time_seconds, contact.id, actor_id)] = Vec2(
                    x=position.x + sign * socket.position.x,
                    y=position.y + socket.position.y,
                )
            point_a = socket_positions[(time_seconds, contact.id, contact.actor_a)]
            point_b = socket_positions[(time_seconds, contact.id, contact.actor_b)]
            findings.append(
                TimelineContactFinding(
                    time_seconds=time_seconds,
                    contact_id=contact.id,
                    distance=hypot(
                        point_a.x - point_b.x,
                        point_a.y - point_b.y,
                    ),
                )
            )

    return TimelineContactReport(
        sample_times=list(sample_times),
        contacts_checked=len(findings),
        findings=findings,
        max_distance=max(
            (finding.distance for finding in findings),
            default=0.0,
        ),
    )


class TimelineCollisionSeparationEvaluation(BaseModel):
    """Before/after timeline QA result for a proposed scene correction."""

    scene: ScenePreviewRequest
    before: TimelineCollisionReport
    after: TimelineCollisionReport
    before_contacts: TimelineContactReport | None = None
    after_contacts: TimelineContactReport | None = None
    accepted: bool


def suggest_timeline_collision_separation(
    scene: ScenePreviewRequest,
    timeline: AnimationTimeline,
    sample_times: list[float],
    *,
    choreography: InteractionChoreography | None = None,
    movable_actor_ids: set[str] | None = None,
    clearance: float = 2.0,
    max_displacement: float = 80.0,
    tolerance: float = 0.5,
    max_results: int = 500,
) -> CollisionSeparationProposal:
    """Suggest one bounded root correction using collisions across sampled frames.

    Segment-pair findings are aggregated across time using their maximum
    observed penetration. The resulting proposal is only a starting point:
    evaluate it with `evaluate_timeline_collision_separation` before use.
    """
    report = analyze_timeline_collisions(
        scene,
        timeline,
        sample_times,
        choreography=choreography,
        tolerance=tolerance,
        max_results=max_results,
    )
    deepest_by_pair: dict[tuple[str, str, str, str], SegmentCollision] = {}
    for finding in report.collisions:
        collision = finding.collision
        key = (
            collision.actor_a,
            collision.segment_a,
            collision.actor_b,
            collision.segment_b,
        )
        previous = deepest_by_pair.get(key)
        if previous is None or collision.penetration_depth > previous.penetration_depth:
            deepest_by_pair[key] = collision

    scene_report = SceneCollisionReport(
        collisions=list(deepest_by_pair.values()),
        total_collision_count=len(deepest_by_pair),
        max_penetration_depth=report.max_penetration_depth,
        truncated=report.truncated,
        collision_free=report.collision_free,
    )
    return suggest_collision_separation(
        scene,
        scene_report,
        movable_actor_ids=movable_actor_ids,
        clearance=clearance,
        max_displacement=max_displacement,
    )


def evaluate_timeline_collision_separation(
    scene: ScenePreviewRequest,
    timeline: AnimationTimeline,
    proposal: CollisionSeparationProposal,
    sample_times: list[float],
    *,
    choreography: InteractionChoreography | None = None,
    before_report: TimelineCollisionReport | None = None,
    tolerance: float = 0.5,
    max_results: int = 500,
    contact_tolerance: float = 1e-6,
) -> TimelineCollisionSeparationEvaluation:
    """Accept a root correction only when sampled timeline QA does not worsen.

    The candidate is applied to a copied base scene and the complete requested
    sample schedule is re-evaluated. A correction is accepted only when total
    collision count and maximum penetration are both non-increasing and at
    least one strictly improves. Absolute actor-position animation channels
    may override base positions; in that case a root-only proposal naturally
    fails this gate unless the evaluated timeline actually improves.
    """
    if before_report is not None and before_report.sample_times != sample_times:
        raise ValueError("before_report sample_times must match sample_times")
    if not isfinite(contact_tolerance) or contact_tolerance < 0:
        raise ValueError("contact_tolerance must be finite and non-negative")
    before_contacts = (
        analyze_timeline_contacts(scene, timeline, choreography, sample_times)
        if choreography is not None
        else None
    )
    before = before_report or analyze_timeline_collisions(
        scene,
        timeline,
        sample_times,
        choreography=choreography,
        tolerance=tolerance,
        max_results=max_results,
    )
    candidate = apply_collision_separation_proposal(scene, proposal)
    after = analyze_timeline_collisions(
        candidate,
        timeline,
        sample_times,
        choreography=choreography,
        tolerance=tolerance,
        max_results=max_results,
    )
    after_contacts = (
        analyze_timeline_contacts(candidate, timeline, choreography, sample_times)
        if choreography is not None
        else None
    )
    contacts_preserved = True
    if before_contacts is not None and after_contacts is not None:
        before_distances = {
            (item.time_seconds, item.contact_id): item.distance
            for item in before_contacts.findings
        }
        after_distances = {
            (item.time_seconds, item.contact_id): item.distance
            for item in after_contacts.findings
        }
        contacts_preserved = (
            before_distances.keys() == after_distances.keys()
            and all(
                after_distances[key] <= distance + contact_tolerance
                for key, distance in before_distances.items()
            )
        )
    accepted = (
        contacts_preserved
        and after.total_collision_count <= before.total_collision_count
        and after.max_penetration_depth <= before.max_penetration_depth
        and (
            after.total_collision_count < before.total_collision_count
            or after.max_penetration_depth < before.max_penetration_depth
        )
    )
    return TimelineCollisionSeparationEvaluation(
        scene=candidate if accepted else scene,
        before=before,
        after=after,
        before_contacts=before_contacts,
        after_contacts=after_contacts,
        accepted=accepted,
    )
