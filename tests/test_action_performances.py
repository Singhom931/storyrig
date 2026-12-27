import pytest
from pydantic import ValidationError

from storyrig.animation.clips import AnimationTrack, MotionKeyframe
from storyrig.animation.performances import (
    ActionPerformance,
    PerformanceContact,
    PerformanceMarker,
    PerformancePhase,
    PerformancePhaseKind,
    sample_performance,
)


def make_performance() -> ActionPerformance:
    return ActionPerformance(
        id="wave",
        name="Wave with planted feet",
        duration_seconds=2,
        tracks=[
            AnimationTrack(
                channel="joint.right_arm",
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=1, value=90),
                    MotionKeyframe(time_seconds=2, value=0),
                ],
            )
        ],
        phases=[
            PerformancePhase(
                id="anticipate",
                kind=PerformancePhaseKind.ANTICIPATION,
                start_seconds=0,
                end_seconds=0.25,
                label="Lift the shoulder before the wave",
            ),
            PerformancePhase(
                id="wave",
                kind=PerformancePhaseKind.EXECUTION,
                start_seconds=0.25,
                end_seconds=1.5,
                label="Wave",
            ),
            PerformancePhase(
                id="settle",
                kind=PerformancePhaseKind.RECOVERY,
                start_seconds=1.5,
                end_seconds=2,
                label="Lower the arm",
            ),
        ],
        contacts=[
            PerformanceContact(
                id="left-foot-plant",
                start_seconds=0,
                end_seconds=2,
                actor_socket="left_foot",
                target_socket="ground",
                contact_type="foot_plant",
            )
        ],
        markers=[
            PerformanceMarker(id="wave-start", time_seconds=0.25, name="gesture.wave"),
            PerformanceMarker(id="wave-finish", time_seconds=1.5, name="gesture.finish"),
        ],
    )


def test_performance_samples_channels_and_named_phase_deterministically():
    performance = make_performance()
    first = sample_performance(performance, 0.5)
    second = sample_performance(performance, 0.5)
    assert first == second
    assert first.phase_id == "wave"
    assert first.channels["joint.right_arm"] == pytest.approx(45)
    assert first.active_contact_ids == ["left-foot-plant"]


def test_performance_markers_are_emitted_only_when_crossed():
    performance = make_performance()
    assert sample_performance(performance, 1).marker_ids == ["wave-start"]
    assert sample_performance(performance, 1.75, 1).marker_ids == ["wave-finish"]
    assert sample_performance(performance, 1.75, 1.75).marker_ids == []


def test_performance_clamps_non_looping_time_and_wraps_looping_time():
    performance = make_performance()
    assert sample_performance(performance, 5).time_seconds == 2
    looping = performance.model_copy(update={"loop": True})
    assert sample_performance(looping, 2.5).time_seconds == pytest.approx(0.5)


def test_performance_rejects_overlapping_phases_and_out_of_range_markers():
    with pytest.raises(ValidationError, match="cannot overlap"):
        ActionPerformance(
            id="bad",
            name="Bad phases",
            duration_seconds=2,
            tracks=make_performance().tracks,
            phases=[
                PerformancePhase(
                    id="a", kind="anticipation", start_seconds=0,
                    end_seconds=1, label="A"
                ),
                PerformancePhase(
                    id="b", kind="execution", start_seconds=0.5,
                    end_seconds=1.5, label="B"
                ),
            ],
        )
    with pytest.raises(ValidationError, match="exceeds performance duration"):
        ActionPerformance(
            id="bad-marker",
            name="Bad marker",
            duration_seconds=1,
            tracks=[
                AnimationTrack(
                    channel="root.x",
                    keyframes=[MotionKeyframe(time_seconds=0, value=0)],
                )
            ],
            phases=[
                PerformancePhase(
                    id="all", kind="hold", start_seconds=0,
                    end_seconds=1, label="Hold"
                )
            ],
            markers=[PerformanceMarker(id="late", time_seconds=2, name="late")],
        )


def test_performance_rejects_backwards_event_sampling():
    with pytest.raises(ValueError, match="cannot exceed"):
        sample_performance(make_performance(), 0.5, 1)



def test_looping_performance_emits_markers_across_loop_boundary():
    performance = make_performance().model_copy(update={"loop": True})
    sample = sample_performance(performance, 2.5, 1.75)
    assert sample.time_seconds == pytest.approx(0.5)
    assert sample.marker_ids == ["wave-start"]
