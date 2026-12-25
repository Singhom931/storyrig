import pytest

from storyrig.animation.clips import sample_clip
from storyrig.animation.motions import build_motion_clip
from storyrig.core.rig import build_default_rig


def test_motion_library_builds_clips_for_every_supported_motion():
    rig = build_default_rig("hero")
    segment_ids = {segment.id for segment in rig.segments}
    motions = (
        "idle", "walk", "run", "jump", "wave",
        "point", "punch", "kick", "talk", "fall",
    )
    for motion in motions:
        clip = build_motion_clip(motion, duration_seconds=2.5)
        assert clip.duration_seconds == 2.5
        assert clip.tracks
        assert clip.loop is (motion in {"idle", "walk", "run"})
        for track in clip.tracks:
            if track.channel.startswith("joint."):
                assert track.channel.removeprefix("joint.") in segment_ids
            assert track.keyframes[0].time_seconds == 0
            assert track.keyframes[-1].time_seconds == 2.5


def test_motion_clip_scales_keyframes_and_samples_rig_channels():
    clip = build_motion_clip("jump", duration_seconds=2)
    channels = sample_clip(clip, 1)
    assert channels["root.y"] == pytest.approx(-42)
    assert channels["joint.upper_arm_l"] == pytest.approx(-65)


def test_motion_library_rejects_unknown_motion_and_nonpositive_duration():
    with pytest.raises(ValueError, match="Unknown motion"):
        build_motion_clip("teleport")
    with pytest.raises(ValueError, match="positive"):
        build_motion_clip("walk", duration_seconds=0)
