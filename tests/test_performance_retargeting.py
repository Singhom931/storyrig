import pytest

from storyrig.animation.clips import AnimationTrack, MotionKeyframe
from storyrig.animation.performances import (
    ActionPerformance,
    PerformancePhase,
    PerformancePhaseKind,
)
from storyrig.animation.retarget import retarget_performance
from storyrig.core.rig import build_default_rig


def _wave_performance():
    return ActionPerformance(
        id="test_wave",
        name="Test wave",
        duration_seconds=1.0,
        tracks=[
            AnimationTrack(
                channel=channel,
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=1, value=value),
                ],
            )
            for channel, value in [
                ("joint.upper_arm_r", -30),
                ("joint.forearm_r", -20),
                ("joint.hand_r", 10),
            ]
        ],
        phases=[
            PerformancePhase(
                id="execution",
                kind=PerformancePhaseKind.EXECUTION,
                start_seconds=0,
                end_seconds=1,
                label="Wave",
            )
        ],
    )


def test_right_facing_retarget_preserves_channels_and_values():
    rig = build_default_rig("actor")
    source = _wave_performance()
    result = retarget_performance(source, rig, facing="right")

    assert result.rig_id == rig.id
    assert result.unmapped_channels == []
    assert "joint.upper_arm_r->joint.upper_arm_r" in result.mapped_channels
    source_track = source.tracks[0]
    result_track = result.performance.tracks[0]
    assert result_track.channel == source_track.channel
    assert [x.value for x in result_track.keyframes] == [
        x.value for x in source_track.keyframes
    ]


def test_left_facing_retarget_swaps_sides_and_reverses_angles():
    rig = build_default_rig("actor")
    source = _wave_performance()
    result = retarget_performance(source, rig, facing="left")

    tracks = {track.channel: track for track in result.performance.tracks}
    assert "joint.upper_arm_l" in tracks
    assert "joint.forearm_l" in tracks
    assert "joint.hand_l" in tracks
    original = next(x for x in source.tracks if x.channel == "joint.upper_arm_r")
    mirrored = tracks["joint.upper_arm_l"]
    assert [x.value for x in mirrored.keyframes] == [
        -x.value for x in original.keyframes
    ]
    assert set(result.mirrored_channels) == set(tracks)


def test_retargeting_does_not_mutate_shared_library_template():
    rig = build_default_rig("actor")
    source = _wave_performance()
    retarget_performance(source, rig, facing="left")
    again = _wave_performance()
    assert [track.channel for track in again.tracks] == [
        track.channel for track in source.tracks
    ]


def test_unknown_channels_are_reported_or_rejected_in_strict_mode():
    rig = build_default_rig("actor")
    source = _wave_performance()
    source.tracks.append(
        source.tracks[0].model_copy(update={"channel": "joint.tail"})
    )
    result = retarget_performance(source, rig)
    assert result.unmapped_channels == ["joint.tail"]

    with pytest.raises(ValueError, match="unsupported by target rig"):
        retarget_performance(source, rig, strict=True)
