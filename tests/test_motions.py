import pytest

from storyrig.animation.clips import sample_clip
from storyrig.animation.motions import build_motion_clip
from storyrig.core.catalog import MOTIONS
from storyrig.core.rig import build_default_rig


def test_motion_library_builds_clips_for_every_supported_motion():
    rig = build_default_rig("hero")
    segment_ids = {segment.id for segment in rig.segments}
    motions = tuple(MOTIONS)
    for motion in motions:
        clip = build_motion_clip(motion, duration_seconds=2.5)
        assert clip.duration_seconds == 2.5
        assert clip.tracks
        assert clip.loop is (motion in {"idle", "walk", "run", "sneak"})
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



def test_new_storytelling_motions_cover_distinct_body_actions():
    expected_channels = {
        "crouch": {"root.y", "joint.thigh_l", "joint.shin_r"},
        "sit": {"joint.thigh_l", "joint.shin_l", "joint.torso"},
        "shrug": {"joint.upper_arm_l", "joint.forearm_r"},
        "celebrate": {"joint.upper_arm_l", "joint.upper_arm_r", "root.y"},
        "recoil": {"root.x", "joint.torso", "joint.upper_arm_r"},
        "reach": {"joint.upper_arm_r", "joint.forearm_r"},
        "sneak": {"joint.thigh_l", "joint.shin_r", "root.y"},
        "kneel": {"joint.thigh_l", "joint.shin_l", "root.y"},
        "clap": {"joint.upper_arm_l", "joint.upper_arm_r", "joint.forearm_l"},
        "hands_up": {"joint.upper_arm_l", "joint.upper_arm_r", "root.y"},
        "bow": {"joint.torso", "joint.upper_arm_l"},
        "nod": {"joint.torso"},
        "look_around": {"joint.torso", "joint.upper_arm_r"},
    }
    for motion, required in expected_channels.items():
        clip = build_motion_clip(motion, duration_seconds=2)
        assert required <= {track.channel for track in clip.tracks}
        assert clip.tracks
        assert clip.loop is (motion == "sneak")
