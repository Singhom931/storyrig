import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.timeline import (
    AnimationTimeline,
    TimelineClip,
    TimelineEvent,
    TimelineTransition,
    move_timeline_clip,
    remove_timeline_transition,
    retime_timeline_clip,
    sample_timeline,
    set_timeline_transition,
    split_timeline_clip,
    trim_timeline_clip,
    update_timeline_clip_blend,
)
from storyrig.api.app import app

client = TestClient(app)


def clip(clip_id: str, channel: str, start: float, end: float) -> MotionClip:
    return MotionClip(
        id=clip_id,
        duration_seconds=2,
        tracks=[
            AnimationTrack(
                channel=channel,
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=start),
                    MotionKeyframe(time_seconds=2, value=end),
                ],
            )
        ],
    )


def test_timeline_samples_clip_at_global_time_with_speed():
    timeline = AnimationTimeline(
        id="scene",
        duration_seconds=4,
        clips=[
            TimelineClip(
                id="raise",
                clip=clip("raise", "joint.arm", 0, 100),
                start_seconds=1,
                speed=2,
            )
        ],
    )
    assert sample_timeline(timeline, 1.5)["channels"] == {"joint.arm": 50}


def test_timeline_crossfades_overlapping_clips_linearly():
    timeline = AnimationTimeline(
        id="blend",
        duration_seconds=4,
        clips=[
            TimelineClip(id="a", clip=clip("a", "joint.arm", 0, 0), start_seconds=0),
            TimelineClip(id="b", clip=clip("b", "joint.arm", 100, 100), start_seconds=0),
        ],
        transitions=[
            TimelineTransition(
                id="crossfade",
                from_clip_id="a",
                to_clip_id="b",
                start_seconds=0,
                end_seconds=2,
            )
        ],
    )
    assert sample_timeline(timeline, 1)["channels"] == {"joint.arm": 50}


def test_timeline_events_are_emitted_only_when_crossed():
    timeline = AnimationTimeline(
        id="events",
        duration_seconds=3,
        events=[
            TimelineEvent(id="door", time_seconds=1, name="door.open"),
            TimelineEvent(id="line", time_seconds=2, name="dialogue", payload={"text": "Hello"}),
        ],
    )
    assert [item["id"] for item in sample_timeline(timeline, 1)["events"]] == ["door"]
    assert [item["id"] for item in sample_timeline(timeline, 2, 1)["events"]] == ["line"]
    assert sample_timeline(timeline, 2, 2)["events"] == []


def test_timeline_rejects_clip_outside_duration_and_invalid_transition():
    with pytest.raises(ValidationError, match="exceeds timeline duration"):
        AnimationTimeline(
            id="bad",
            duration_seconds=1,
            clips=[TimelineClip(id="long", clip=clip("long", "x", 0, 1), start_seconds=0)],
        )
    with pytest.raises(ValidationError, match="overlap"):
        AnimationTimeline(
            id="bad",
            duration_seconds=5,
            clips=[
                TimelineClip(id="a", clip=clip("a", "x", 0, 1), start_seconds=0),
                TimelineClip(id="b", clip=clip("b", "x", 1, 2), start_seconds=3),
            ],
            transitions=[
                TimelineTransition(
                    id="bad-transition",
                    from_clip_id="a",
                    to_clip_id="b",
                    start_seconds=3,
                    end_seconds=4,
                )
            ],
        )


def test_timeline_rejects_backwards_sampling_time():
    timeline = AnimationTimeline(id="scene", duration_seconds=2)
    with pytest.raises(ValueError, match="cannot exceed"):
        sample_timeline(timeline, 0.5, 1)


def test_timeline_sample_api_returns_channels_and_events():
    response = client.post(
        "/api/v1/animation/timeline/sample",
        json={
            "timeline": {
                "id": "scene",
                "duration_seconds": 2,
                "clips": [
                    {
                        "id": "arm",
                        "clip": {
                            "id": "raise",
                            "duration_seconds": 2,
                            "tracks": [{
                                "channel": "joint.arm",
                                "keyframes": [
                                    {"time_seconds": 0, "value": 0},
                                    {"time_seconds": 2, "value": 80},
                                ],
                            }],
                        },
                        "start_seconds": 0,
                    }
                ],
                "events": [{"id": "sfx", "time_seconds": 1, "name": "sound.effect"}],
            },
            "time_seconds": 1,
        },
    )
    assert response.status_code == 200
    assert response.json()["channels"] == {"joint.arm": 40}
    assert response.json()["events"][0]["name"] == "sound.effect"



def test_timeline_clip_can_move_without_changing_source_animation():
    timeline = AnimationTimeline(
        id="move",
        duration_seconds=6,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=1,
            )
        ],
    )
    moved = move_timeline_clip(timeline, "actor-a", 3)
    assert moved.clips[0].start_seconds == 3
    assert moved.clips[0].clip == timeline.clips[0].clip
    assert sample_timeline(moved, 4)["channels"] == {"joint.arm": 50}


def test_timeline_clip_can_change_speed_and_revalidates_duration():
    timeline = AnimationTimeline(
        id="speed",
        duration_seconds=5,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=1,
            )
        ],
    )
    faster = retime_timeline_clip(timeline, "actor-a", 2)
    assert faster.clips[0].speed == 2
    assert sample_timeline(faster, 1.5)["channels"] == {"joint.arm": 50}
    with pytest.raises(ValidationError, match="exceeds timeline duration"):
        retime_timeline_clip(
            AnimationTimeline(
                id="short",
                duration_seconds=2,
                clips=[
                    TimelineClip(
                        id="actor-a",
                        clip=clip("walk", "joint.arm", 0, 100),
                        start_seconds=0,
                    )
                ],
            ),
            "actor-a",
            0.5,
        )


def test_timeline_clip_trim_preserves_interpolated_boundary_keyframes():
    timeline = AnimationTimeline(
        id="trim",
        duration_seconds=5,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=1,
            )
        ],
    )
    trimmed = trim_timeline_clip(
        timeline,
        "actor-a",
        trim_start_seconds=0.5,
        trim_end_seconds=0.5,
    )
    placed = trimmed.clips[0]
    assert placed.start_seconds == 1.5
    assert placed.clip.duration_seconds == 1
    assert [frame.time_seconds for frame in placed.clip.tracks[0].keyframes] == [
        0,
        1,
    ]
    assert [frame.value for frame in placed.clip.tracks[0].keyframes] == [25, 75]
    assert sample_timeline(trimmed, 1.5)["channels"] == {"joint.arm": 25}
    assert sample_timeline(trimmed, 2.5)["channels"] == {"joint.arm": 75}


def test_timeline_clip_transform_rejects_invalid_target_and_trim():
    timeline = AnimationTimeline(
        id="safe",
        duration_seconds=3,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=0,
            )
        ],
    )
    with pytest.raises(ValueError, match="Unknown timeline clip"):
        move_timeline_clip(timeline, "missing", 1)
    with pytest.raises(ValueError, match="positive clip duration"):
        trim_timeline_clip(
            timeline,
            "actor-a",
            trim_start_seconds=1,
            trim_end_seconds=1,
        )



def test_timeline_clip_blend_settings_can_be_updated_and_sampled():
    timeline = AnimationTimeline(
        id="blend-settings",
        duration_seconds=2,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=0,
            )
        ],
    )
    updated = update_timeline_clip_blend(
        timeline, "actor-a", weight=0.4, mode="additive"
    )
    assert updated.clips[0].weight == 0.4
    assert updated.clips[0].mode.value == "additive"
    assert updated.clips[0].clip == timeline.clips[0].clip
    assert updated.clips[0].start_seconds == timeline.clips[0].start_seconds


def test_timeline_clip_blend_update_rejects_invalid_values_and_ids():
    timeline = AnimationTimeline(
        id="blend-settings",
        duration_seconds=2,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=0,
            )
        ],
    )
    with pytest.raises(ValidationError):
        update_timeline_clip_blend(timeline, "actor-a", weight=1.5)
    with pytest.raises(ValueError, match="Unknown timeline clip"):
        update_timeline_clip_blend(timeline, "missing", weight=0.5)



def test_timeline_transition_can_be_created_updated_and_removed():
    timeline = AnimationTimeline(
        id="transition-edit",
        duration_seconds=4,
        clips=[
            TimelineClip(
                id="a",
                clip=clip("a", "joint.arm", 0, 20),
                start_seconds=0,
            ),
            TimelineClip(
                id="b",
                clip=clip("b", "joint.arm", 80, 100),
                start_seconds=1,
            ),
        ],
    )
    first = set_timeline_transition(
        timeline,
        TimelineTransition(
            id="fade",
            from_clip_id="a",
            to_clip_id="b",
            start_seconds=1,
            end_seconds=2,
        ),
    )
    assert len(first.transitions) == 1
    updated = set_timeline_transition(
        first,
        TimelineTransition(
            id="fade",
            from_clip_id="a",
            to_clip_id="b",
            start_seconds=1.25,
            end_seconds=1.75,
        ),
    )
    assert len(updated.transitions) == 1
    assert updated.transitions[0].start_seconds == 1.25
    assert updated.transitions[0].end_seconds == 1.75
    removed = remove_timeline_transition(updated, "fade")
    assert removed.transitions == []


def test_timeline_rejects_overlapping_transitions_that_share_a_clip():
    placements = [
        TimelineClip(id="a", clip=clip("a", "joint.arm", 0, 10), start_seconds=0),
        TimelineClip(id="b", clip=clip("b", "joint.arm", 20, 30), start_seconds=0),
        TimelineClip(id="c", clip=clip("c", "joint.arm", 40, 50), start_seconds=0),
    ]
    with pytest.raises(ValidationError, match="sharing a clip cannot overlap"):
        AnimationTimeline(
            id="overlapping-fades",
            duration_seconds=2,
            clips=placements,
            transitions=[
                TimelineTransition(
                    id="fade-a-b",
                    from_clip_id="a",
                    to_clip_id="b",
                    start_seconds=0,
                    end_seconds=1.5,
                ),
                TimelineTransition(
                    id="fade-b-c",
                    from_clip_id="b",
                    to_clip_id="c",
                    start_seconds=0.5,
                    end_seconds=2,
                ),
            ],
        )


def test_timeline_transition_edit_rejects_invalid_overlap_and_unknown_id():
    timeline = AnimationTimeline(
        id="transition-edit",
        duration_seconds=4,
        clips=[
            TimelineClip(
                id="a",
                clip=clip("a", "joint.arm", 0, 20),
                start_seconds=0,
            ),
            TimelineClip(
                id="b",
                clip=clip("b", "joint.arm", 80, 100),
                start_seconds=1,
            ),
        ],
    )
    with pytest.raises(ValidationError, match="overlap"):
        set_timeline_transition(
            timeline,
            TimelineTransition(
                id="bad",
                from_clip_id="a",
                to_clip_id="b",
                start_seconds=2,
                end_seconds=3,
            ),
        )
    with pytest.raises(ValueError, match="Unknown timeline transition"):
        remove_timeline_transition(timeline, "missing")



def test_timeline_clip_can_split_and_preserve_global_pose_continuity():
    timeline = AnimationTimeline(
        id="split",
        duration_seconds=5,
        clips=[
            TimelineClip(
                id="actor-a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=1,
                speed=2,
                weight=0.7,
                mode="additive",
            )
        ],
    )
    split = split_timeline_clip(timeline, "actor-a", 0.5, "actor-a-second")
    first, second = split.clips
    assert first.clip.duration_seconds == 0.5
    assert second.clip.duration_seconds == 1.5
    assert second.start_seconds == 1.25
    assert second.speed == first.speed == 2
    assert second.weight == first.weight == 0.7
    assert second.mode == first.mode
    assert sample_timeline(split, 1.25)["channels"] == {"joint.arm": 25}
    assert sample_timeline(split, 1.5)["channels"] == {"joint.arm": 50}
    assert sample_timeline(split, 2.25)["channels"] == {"joint.arm": 100}


def test_timeline_clip_split_rejects_invalid_or_transitioned_clips():
    timeline = AnimationTimeline(
        id="split-safe",
        duration_seconds=4,
        clips=[
            TimelineClip(
                id="a",
                clip=clip("walk", "joint.arm", 0, 100),
                start_seconds=0,
            ),
            TimelineClip(
                id="b",
                clip=clip("run", "joint.arm", 0, 100),
                start_seconds=0,
            ),
        ],
        transitions=[
            TimelineTransition(
                id="fade",
                from_clip_id="a",
                to_clip_id="b",
                start_seconds=0,
                end_seconds=2,
            )
        ],
    )
    with pytest.raises(ValueError, match="Remove transitions"):
        split_timeline_clip(timeline, "a", 1, "a-second")
    without_transition = timeline.model_copy(update={"transitions": []})
    with pytest.raises(ValueError, match="inside the source clip"):
        split_timeline_clip(without_transition, "a", 2, "a-second")
    with pytest.raises(ValueError, match="already exists"):
        split_timeline_clip(without_transition, "a", 1, "b")
