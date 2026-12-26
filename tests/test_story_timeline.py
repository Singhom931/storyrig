from storyrig.animation.clips import AnimationTrack, MotionKeyframe
from storyrig.animation.timeline import AnimationTimeline, TimelineClip, TimelineEvent
from storyrig.core.dialogue import DialogueCue, DialogueTrack
from storyrig.core.director import (
    DirectorDialogueLine,
    DirectorSceneDraft,
    StoryDraft,
)
from storyrig.core.story_timeline import build_story_timeline, locate_story_scene


def _draft() -> StoryDraft:
    return StoryDraft(
        story_id="story",
        title="A short story",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="The story begins.",
                dramatic_purpose="Introduce the cast.",
                duration_seconds=8,
                character_ids=["maya"],
                dialogue=[
                    DirectorDialogueLine(
                        speaker_id="maya",
                        text="Hello.",
                        start_seconds=1,
                        end_seconds=2,
                    )
                ],
            ),
            DirectorSceneDraft(
                scene_id="ending",
                title="Ending",
                summary="The story ends.",
                dramatic_purpose="Resolve the conflict.",
                duration_seconds=5,
                character_ids=["maya"],
            ),
        ],
    )


def test_story_timeline_offsets_scene_dialogue_and_orders_tracks() -> None:
    dialogue = DialogueTrack(
        id="dialogue",
        duration_seconds=13,
        cues=[
            DialogueCue(
                id="global-line",
                speaker_id="maya",
                text="Goodbye.",
                start_seconds=9,
                end_seconds=10,
                audio_file="dialogue/goodbye.wav",
            )
        ],
    )
    result = build_story_timeline(
        _draft(),
        dialogue_track=dialogue,
        production_audio_tracks=[
            {"file": "music/theme.mp3", "role": "music", "start_seconds": 2, "volume": 0.5},
            {
                "file": "effects/door.wav",
                "role": "effects",
                "start_seconds": 11,
                "source_start_seconds": 1,
                "source_end_seconds": 3,
                "volume": 1,
            },
        ],
        versions={"draft": 3, "dialogue": 2, "audio_mix": 1},
    )

    assert result["duration_seconds"] == 13
    assert result["scenes"] == [
        {
            "scene_id": "opening",
            "title": "Opening",
            "start_seconds": 0,
            "end_seconds": 8,
            "duration_seconds": 8.0,
        },
        {
            "scene_id": "ending",
            "title": "Ending",
            "start_seconds": 8,
            "end_seconds": 13,
            "duration_seconds": 5.0,
        },
    ]
    cues = result["tracks"]["dialogue"]
    assert [(cue["id"], cue["start_seconds"]) for cue in cues] == [
        ("opening-dialogue-1", 1),
        ("global-line", 9),
    ]
    assert cues[0]["scene_id"] == "opening"
    assert cues[1]["scene_id"] is None
    assert result["tracks"]["production_audio"][1]["end_seconds"] == 13
    assert result["tracks"]["production_audio"][1]["source_start_seconds"] == 1
    assert result["tracks"]["production_audio"][1]["source_end_seconds"] == 3
    assert result["tracks"]["production_audio"][0]["source_start_seconds"] == 0
    assert result["versions"] == {"draft": 3, "dialogue": 2, "audio_mix": 1}


def test_story_timeline_includes_animation_clips_and_events() -> None:
    timeline = AnimationTimeline(
        id="animation",
        duration_seconds=13,
        clips=[
            TimelineClip(
                id="walk",
                start_seconds=4,
                clip={
                    "id": "walk-source",
                    "duration_seconds": 2,
                    "tracks": [
                        AnimationTrack(
                            channel="maya.root.x",
                            keyframes=[MotionKeyframe(time_seconds=0, value=0)],
                        )
                    ],
                },
            )
        ],
        events=[TimelineEvent(id="door", time_seconds=6, name="Door opens")],
    )
    result = build_story_timeline(_draft(), animation_timeline=timeline)

    assert result["tracks"]["animation"]["clips"][0]["end_seconds"] == 6
    assert result["tracks"]["animation"]["events"][0]["time_seconds"] == 6


def test_locate_story_scene_maps_global_time_to_local_time() -> None:
    scenes = build_story_timeline(_draft())["scenes"]

    assert locate_story_scene(scenes, 0) == {
        "scene_id": "opening",
        "scene_time_seconds": 0,
        "story_time_seconds": 0,
    }
    assert locate_story_scene(scenes, 8) == {
        "scene_id": "ending",
        "scene_time_seconds": 0,
        "story_time_seconds": 8,
    }
    assert locate_story_scene(scenes, 11) == {
        "scene_id": "ending",
        "scene_time_seconds": 3,
        "story_time_seconds": 11,
    }
    assert locate_story_scene(scenes, 13) == {
        "scene_id": "ending",
        "scene_time_seconds": 5,
        "story_time_seconds": 13,
    }


def test_locate_story_scene_rejects_out_of_range_time() -> None:
    scenes = build_story_timeline(_draft())["scenes"]

    assert locate_story_scene(scenes, -0.01) is None
    assert locate_story_scene(scenes, 13.01) is None
    assert locate_story_scene([], 0) is None


def test_story_duration_includes_longer_project_tracks() -> None:
    result = build_story_timeline(
        _draft(),
        dialogue_track=DialogueTrack(
            id="dialogue",
            duration_seconds=22,
        ),
    )

    assert result["duration_seconds"] == 22
