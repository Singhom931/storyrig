from math import hypot

import pytest

from storyrig.animation.choreography import (
    ChoreographyContact,
    ChoreographyParticipant,
    InteractionChoreography,
)
from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.performances import (
    ActionPerformance,
    PerformancePhase,
    PerformancePhaseKind,
)
from storyrig.animation.timeline import AnimationTimeline, TimelineClip
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import CharacterRig, RigSegment, build_default_rig
from storyrig.render.scene_svg import ScenePreviewCharacter, ScenePreviewRequest
from storyrig.render.visual_qa import (
    CollisionRootOffset,
    CollisionSeparationProposal,
    analyze_scene_collisions,
    analyze_timeline_collisions,
    analyze_timeline_contacts,
    apply_collision_separation_proposal,
    choreography_contact_exclusions,
    evaluate_collision_separation,
    evaluate_timeline_collision_separation,
    suggest_collision_separation,
    suggest_timeline_collision_separation,
)


def _character(actor_id, x=0, y=0, facing="right"):
    return ScenePreviewCharacter(
        definition=CharacterDefinition(id=actor_id, name=actor_id.title()),
        rig=build_default_rig(actor_id),
        position=Vec2(x=x, y=y),
        facing=facing,
    )


def _scene(*characters):
    return ScenePreviewRequest(
        id="collision_test", title="Collision test",
        width=640, height=360, characters=list(characters),
    )


def test_reports_overlapping_characters_with_segment_diagnostics():
    report = analyze_scene_collisions(_scene(_character("alice"), _character("bob")))
    assert not report.collision_free
    assert report.total_collision_count > 0
    assert report.max_penetration_depth > 0
    assert report.collisions[0].penetration_depth == report.max_penetration_depth
    assert report.collisions[0].actor_a == "alice"
    assert report.collisions[0].actor_b == "bob"


def test_reports_separated_characters_as_collision_free():
    report = analyze_scene_collisions(
        _scene(_character("alice", x=-400), _character("bob", x=400))
    )
    assert report.collision_free
    assert report.total_collision_count == 0
    assert report.collisions == []


def test_facing_direction_changes_world_space_geometry():
    horizontal = CharacterRig(
        id="alice_rig",
        character_id="alice",
        segments=[
            RigSegment(id="arm", length=80, angle_degrees=0, thickness=8),
        ],
    )
    vertical = CharacterRig(
        id="bob_rig",
        character_id="bob",
        segments=[
            RigSegment(id="body", length=80, angle_degrees=90, thickness=8),
        ],
    )
    alice_right = ScenePreviewCharacter(
        definition=CharacterDefinition(id="alice", name="Alice"),
        rig=horizontal,
        position=Vec2(x=-50, y=0),
        facing="right",
    )
    alice_left = alice_right.model_copy(update={"facing": "left"})
    bob = ScenePreviewCharacter(
        definition=CharacterDefinition(id="bob", name="Bob"),
        rig=vertical,
        position=Vec2(x=0, y=-40),
    )

    right = analyze_scene_collisions(_scene(alice_right, bob))
    left = analyze_scene_collisions(_scene(alice_left, bob))

    assert right.total_collision_count == 1
    assert left.total_collision_count == 0


def test_ignored_contact_pair_suppresses_only_the_named_segments():
    report = analyze_scene_collisions(
        _scene(_character("alice"), _character("bob")),
        ignored_pairs={("alice", "hand_r", "bob", "hand_l")},
    )
    assert all(
        not (item.actor_a == "alice" and item.segment_a == "hand_r"
             and item.actor_b == "bob" and item.segment_b == "hand_l")
        for item in report.collisions
    )


def test_collision_results_are_bounded_and_report_truncation():
    report = analyze_scene_collisions(
        _scene(_character("alice"), _character("bob")), max_results=2
    )
    assert len(report.collisions) <= 2
    assert report.truncated == (report.total_collision_count > 2)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"tolerance": -1}, "tolerance"),
        ({"tolerance": float("nan")}, "tolerance"),
        ({"max_results": 0}, "max_results"),
    ],
)
def test_rejects_invalid_options(kwargs, message):
    with pytest.raises(ValueError, match=message):
        analyze_scene_collisions(_scene(_character("alice")), **kwargs)


def _contact_choreography(*, socket_a="right_hand"):
    performance = ActionPerformance(
        id="hold_pose",
        name="Hold pose",
        duration_seconds=1,
        tracks=[
            AnimationTrack(
                channel="root.x",
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=1, value=0),
                ],
            )
        ],
        phases=[
            PerformancePhase(
                id="hold",
                kind=PerformancePhaseKind.HOLD,
                start_seconds=0,
                end_seconds=1,
                label="Hold",
            )
        ],
    )
    return InteractionChoreography(
        id="contact_qa",
        name="Contact QA",
        duration_seconds=1,
        participants=[
            ChoreographyParticipant(
                actor_id="alice", role="Alice", performance=performance
            ),
            ChoreographyParticipant(
                actor_id="bob", role="Bob", performance=performance
            ),
        ],
        contacts=[
            ChoreographyContact(
                id="handshake",
                actor_a="alice",
                socket_a=socket_a,
                actor_b="bob",
                socket_b="left_hand",
                start_seconds=0.2,
                end_seconds=0.8,
                contact_type="hand_touch",
            )
        ],
    )


def test_active_choreography_contact_excludes_only_socket_segments():
    choreography = _contact_choreography()
    rigs = {
        "alice": build_default_rig("alice"),
        "bob": build_default_rig("bob"),
    }

    before = choreography_contact_exclusions(choreography, rigs, 0.1)
    during = choreography_contact_exclusions(choreography, rigs, 0.5)
    after = choreography_contact_exclusions(choreography, rigs, 0.9)

    assert before == set()
    assert during == {("alice", "hand_r", "bob", "hand_l")}
    assert after == set()


def test_choreography_contact_exclusions_reject_unknown_socket():
    choreography = _contact_choreography(socket_a="missing_socket")
    rigs = {
        "alice": build_default_rig("alice"),
        "bob": build_default_rig("bob"),
    }

    with pytest.raises(ValueError, match="unknown socket"):
        choreography_contact_exclusions(choreography, rigs, 0.5)


def test_choreography_contact_exclusions_reject_missing_scene_actor():
    choreography = _contact_choreography()
    rigs = {"alice": build_default_rig("alice")}

    with pytest.raises(ValueError, match="no scene rig"):
        choreography_contact_exclusions(choreography, rigs, 0.5)


def test_timeline_collision_analysis_tracks_findings_at_each_sample_time():
    scene = _scene(_character("alice"), _character("bob"))
    timeline = AnimationTimeline(
        id="collision_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="move_bob",
                clip=MotionClip(
                    id="move_bob_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.bob.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=500),
                            ],
                        )
                    ],
                ),
                start_seconds=0,
            )
        ],
    )

    report = analyze_timeline_collisions(scene, timeline, [0, 1])

    assert report.frames_checked == 2
    assert report.frames_with_collisions == 1
    assert report.total_collision_count > 0
    assert report.max_penetration_depth > 0
    assert all(item.time_seconds == 0 for item in report.collisions)
    assert not report.collision_free


@pytest.mark.parametrize(
    "sample_times",
    [
        [],
        [-0.1],
        [1.1],
        [0.5, 0.5],
        [0.75, 0.25],
        [float("nan")],
    ],
)
def test_timeline_collision_analysis_rejects_invalid_sample_times(sample_times):
    timeline = AnimationTimeline(id="valid_timeline", duration_seconds=1)

    with pytest.raises(ValueError, match="sample_times"):
        analyze_timeline_collisions(
            _scene(_character("alice")),
            timeline,
            sample_times,
        )


def test_timeline_collision_analysis_rejects_invalid_result_limit():
    timeline = AnimationTimeline(id="valid_timeline", duration_seconds=1)

    with pytest.raises(ValueError, match="max_results"):
        analyze_timeline_collisions(
            _scene(_character("alice")),
            timeline,
            [0],
            max_results=0,
        )


def test_collision_separation_proposal_splits_root_offset_between_actors():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    proposal = suggest_collision_separation(scene, clearance=4)

    offsets = {item.actor_id: item for item in proposal.offsets}
    assert set(offsets) == {"alice", "bob"}
    assert offsets["alice"].x < 0
    assert offsets["bob"].x > 0
    assert offsets["alice"].x == pytest.approx(-offsets["bob"].x)
    assert offsets["alice"].y == pytest.approx(0)
    assert proposal.collisions_considered > 0
    assert not proposal.source_report_truncated


def test_collision_separation_proposal_moves_only_allowed_actor():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    proposal = suggest_collision_separation(
        scene,
        movable_actor_ids={"bob"},
        clearance=3,
    )

    assert [item.actor_id for item in proposal.offsets] == ["bob"]
    assert proposal.offsets[0].x > 0


def test_collision_separation_proposal_is_bounded_and_does_not_mutate_scene():
    scene = _scene(_character("alice"), _character("bob"))
    before = [item.position.model_dump() for item in scene.characters]
    proposal = suggest_collision_separation(
        scene,
        clearance=20,
        max_displacement=5,
    )

    assert proposal.offsets
    assert all(hypot(item.x, item.y) <= 5 + 1e-9 for item in proposal.offsets)
    assert [item.position.model_dump() for item in scene.characters] == before


def test_collision_separation_proposal_returns_empty_for_collision_free_scene():
    scene = _scene(_character("alice", x=-400), _character("bob", x=400))

    proposal = suggest_collision_separation(scene)

    assert proposal.offsets == []
    assert proposal.collisions_considered == 0


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"clearance": -1}, "clearance"),
        ({"clearance": float("inf")}, "clearance"),
        ({"max_displacement": 0}, "max_displacement"),
        ({"max_displacement": float("nan")}, "max_displacement"),
        ({"movable_actor_ids": {"unknown"}}, "Unknown movable actor"),
    ],
)
def test_collision_separation_proposal_rejects_invalid_options(kwargs, message):
    with pytest.raises(ValueError, match=message):
        suggest_collision_separation(
            _scene(_character("alice"), _character("bob")),
            **kwargs,
        )


def test_apply_collision_proposal_returns_copy_and_preserves_original_scene():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    proposal = suggest_collision_separation(scene, movable_actor_ids={"bob"})
    original_positions = {
        item.definition.id: item.position.model_dump()
        for item in scene.characters
    }

    candidate = apply_collision_separation_proposal(scene, proposal)

    assert candidate is not scene
    assert candidate.characters[1].position.x > scene.characters[1].position.x
    assert {
        item.definition.id: item.position.model_dump()
        for item in scene.characters
    } == original_positions
    assert candidate.characters[0].position == scene.characters[0].position


def test_applied_collision_proposal_can_be_rechecked_with_scene_collision_qa():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    proposal = suggest_collision_separation(scene, clearance=5)
    candidate = apply_collision_separation_proposal(scene, proposal)

    before = analyze_scene_collisions(scene)
    after = analyze_scene_collisions(candidate)

    assert after.total_collision_count <= before.total_collision_count
    assert after.max_penetration_depth <= before.max_penetration_depth


def test_apply_collision_proposal_rejects_unknown_actor_and_duplicate_offsets():
    scene = _scene(_character("alice"))
    unknown = CollisionSeparationProposal(
        offsets=[CollisionRootOffset(actor_id="missing", x=1, y=0)],
        collisions_considered=1,
        source_report_truncated=False,
        max_displacement=10,
        clearance=1,
    )
    duplicate = CollisionSeparationProposal(
        offsets=[
            CollisionRootOffset(actor_id="alice", x=1, y=0),
            CollisionRootOffset(actor_id="alice", x=2, y=0),
        ],
        collisions_considered=1,
        source_report_truncated=False,
        max_displacement=10,
        clearance=1,
    )

    with pytest.raises(ValueError, match="unknown actor"):
        apply_collision_separation_proposal(scene, unknown)
    with pytest.raises(ValueError, match="duplicate actor offset"):
        apply_collision_separation_proposal(scene, duplicate)


def test_collision_root_offset_rejects_non_finite_values():
    with pytest.raises(ValueError):
        CollisionRootOffset(actor_id="alice", x=float("nan"), y=0)
    with pytest.raises(ValueError):
        CollisionRootOffset(actor_id="alice", x=0, y=float("inf"))


def test_evaluate_collision_separation_accepts_only_non_worsening_improvement():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    proposal = suggest_collision_separation(scene, clearance=5)

    result = evaluate_collision_separation(scene, proposal)

    assert result.accepted
    assert result.scene is not scene
    assert result.after.total_collision_count <= result.before.total_collision_count
    assert result.after.max_penetration_depth <= result.before.max_penetration_depth
    assert (
        result.after.total_collision_count < result.before.total_collision_count
        or result.after.max_penetration_depth < result.before.max_penetration_depth
    )


def test_evaluate_collision_separation_rejects_no_op_and_returns_original_scene():
    scene = _scene(_character("alice"), _character("bob"))
    proposal = CollisionSeparationProposal(
        offsets=[],
        collisions_considered=0,
        source_report_truncated=False,
        max_displacement=20,
        clearance=2,
    )

    result = evaluate_collision_separation(scene, proposal)

    assert not result.accepted
    assert result.scene is scene
    assert result.after.total_collision_count == result.before.total_collision_count
    assert result.after.max_penetration_depth == result.before.max_penetration_depth


def test_evaluate_collision_separation_respects_ignored_contact_pairs():
    scene = _scene(_character("alice"), _character("bob"))
    ignored = {
        (item.actor_a, item.segment_a, item.actor_b, item.segment_b)
        for item in analyze_scene_collisions(scene).collisions
    }
    proposal = CollisionSeparationProposal(
        offsets=[],
        collisions_considered=0,
        source_report_truncated=False,
        max_displacement=20,
        clearance=2,
    )

    result = evaluate_collision_separation(
        scene,
        proposal,
        ignored_pairs=ignored,
    )

    assert result.before.collision_free
    assert result.after.collision_free
    assert not result.accepted
    assert result.scene is scene


def test_timeline_separation_proposal_aggregates_collisions_across_samples():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    timeline = AnimationTimeline(id="timeline_proposal", duration_seconds=1)

    proposal = suggest_timeline_collision_separation(
        scene, timeline, [0, 0.5, 1], clearance=5
    )

    assert proposal.offsets
    assert proposal.collisions_considered > 0
    assert not proposal.source_report_truncated


def test_timeline_separation_evaluation_accepts_only_safe_improvement():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    timeline = AnimationTimeline(id="timeline_evaluate", duration_seconds=1)
    sample_times = [0, 0.5, 1]
    proposal = suggest_timeline_collision_separation(
        scene, timeline, sample_times, clearance=5
    )

    result = evaluate_timeline_collision_separation(
        scene, timeline, proposal, sample_times
    )

    assert result.accepted
    assert result.scene is not scene
    assert result.after.frames_checked == len(sample_times)
    assert result.after.total_collision_count <= result.before.total_collision_count
    assert result.after.max_penetration_depth <= result.before.max_penetration_depth
    assert (
        result.after.total_collision_count < result.before.total_collision_count
        or result.after.max_penetration_depth < result.before.max_penetration_depth
    )


def test_timeline_separation_evaluation_rejects_no_op_and_preserves_scene():
    scene = _scene(_character("alice"), _character("bob"))
    timeline = AnimationTimeline(id="timeline_noop", duration_seconds=1)
    proposal = CollisionSeparationProposal(
        offsets=[],
        collisions_considered=0,
        source_report_truncated=False,
        max_displacement=20,
        clearance=2,
    )

    result = evaluate_timeline_collision_separation(
        scene, timeline, proposal, [0, 0.5, 1]
    )

    assert not result.accepted
    assert result.scene is scene
    assert result.after.total_collision_count == result.before.total_collision_count
    assert result.after.max_penetration_depth == result.before.max_penetration_depth


def test_timeline_separation_evaluation_rejects_mismatched_before_report():
    scene = _scene(_character("alice"), _character("bob"))
    timeline = AnimationTimeline(id="timeline_mismatch", duration_seconds=1)
    proposal = CollisionSeparationProposal(
        offsets=[],
        collisions_considered=0,
        source_report_truncated=False,
        max_displacement=20,
        clearance=2,
    )
    before = analyze_timeline_collisions(scene, timeline, [0])

    with pytest.raises(ValueError, match="before_report sample_times"):
        evaluate_timeline_collision_separation(
            scene, timeline, proposal, [0, 1], before_report=before
        )


def test_timeline_separation_rejects_offsets_overridden_by_absolute_position_channels():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    timeline = AnimationTimeline(
        id="timeline_absolute_positions",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="absolute_positions",
                clip=MotionClip(
                    id="absolute_positions_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.alice.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=0),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.bob.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=0),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    sample_times = [0, 0.5, 1]
    proposal = suggest_timeline_collision_separation(
        scene, timeline, sample_times
    )

    result = evaluate_timeline_collision_separation(
        scene, timeline, proposal, sample_times
    )

    assert not result.accepted
    assert result.scene is scene
    assert result.after.total_collision_count == result.before.total_collision_count
    assert result.after.max_penetration_depth == result.before.max_penetration_depth


def test_timeline_separation_proposal_respects_movable_actor_and_displacement_limit():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    timeline = AnimationTimeline(id="timeline_bounded", duration_seconds=1)

    proposal = suggest_timeline_collision_separation(
        scene,
        timeline,
        [0, 0.5, 1],
        movable_actor_ids={"bob"},
        max_displacement=3,
    )

    assert [item.actor_id for item in proposal.offsets] == ["bob"]
    assert hypot(proposal.offsets[0].x, proposal.offsets[0].y) <= 3 + 1e-9


def test_timeline_contact_analysis_measures_active_evaluated_socket_distance():
    scene = _scene(_character("alice", x=-30), _character("bob", x=30))
    timeline = AnimationTimeline(id="contact_distance_timeline", duration_seconds=1)
    choreography = _contact_choreography()

    report = analyze_timeline_contacts(
        scene, timeline, choreography, [0.1, 0.5, 0.9]
    )

    assert report.contacts_checked == 1
    assert len(report.findings) == 1
    assert report.findings[0].contact_id == "handshake"
    assert report.findings[0].time_seconds == 0.5
    assert report.max_distance == pytest.approx(report.findings[0].distance)


def test_timeline_collision_correction_rejects_contact_regression():
    scene = _scene(_character("alice", x=-20), _character("bob", x=20))
    timeline = AnimationTimeline(id="contact_safe_timeline", duration_seconds=1)
    choreography = _contact_choreography()
    sample_times = [0.2, 0.5, 0.8]
    proposal = CollisionSeparationProposal(
        offsets=[CollisionRootOffset(actor_id="bob", x=-25, y=0)],
        collisions_considered=1,
        source_report_truncated=False,
        max_displacement=80,
        clearance=2,
    )

    result = evaluate_timeline_collision_separation(
        scene,
        timeline,
        proposal,
        sample_times,
        choreography=choreography,
    )

    assert result.before_contacts is not None
    assert result.after_contacts is not None
    assert result.after_contacts.max_distance > result.before_contacts.max_distance
    assert not result.accepted
    assert result.scene is scene
