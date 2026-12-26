from __future__ import annotations

from typing import Any

from storyrig.animation.timeline import AnimationTimeline
from storyrig.core.dialogue import DialogueTrack
from storyrig.core.director import StoryDraft


def build_story_timeline(
    draft: StoryDraft,
    *,
    animation_timeline: AnimationTimeline | None = None,
    dialogue_track: DialogueTrack | None = None,
    production_audio_tracks: list[dict[str, Any]] | None = None,
    versions: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Build a read-only, story-time index across scene-local and project tracks.

    Director-authored dialogue is scene-relative and is shifted by each scene's
    cumulative story offset. DialogueTrack cues and animation placements are
    already project-relative and are kept on the global clock.
    """
    scenes: list[dict[str, Any]] = []
    dialogue: list[dict[str, Any]] = []
    cursor = 0.0

    for scene in draft.scenes:
        start = cursor
        end = start + float(scene.duration_seconds)
        scenes.append(
            {
                "scene_id": scene.scene_id,
                "title": scene.title,
                "start_seconds": start,
                "end_seconds": end,
                "duration_seconds": float(scene.duration_seconds),
            }
        )
        for line_index, line in enumerate(scene.dialogue):
            dialogue.append(
                {
                    "id": f"{scene.scene_id}-dialogue-{line_index + 1}",
                    "scene_id": scene.scene_id,
                    "speaker_id": line.speaker_id,
                    "text": line.text,
                    "start_seconds": start + line.start_seconds,
                    "end_seconds": start + line.end_seconds,
                    "source": "story_draft",
                }
            )
        cursor = end

    if dialogue_track is not None:
        for cue in dialogue_track.cues:
            dialogue.append(
                {
                    "id": cue.id,
                    "scene_id": None,
                    "speaker_id": cue.speaker_id,
                    "text": cue.text,
                    "start_seconds": cue.start_seconds,
                    "end_seconds": cue.end_seconds,
                    "audio_file": cue.audio_file,
                    "source": "dialogue_track",
                }
            )

    dialogue.sort(
        key=lambda item: (
            item["start_seconds"],
            item["end_seconds"],
            item["scene_id"] or "",
            item["id"],
        )
    )

    animation = {"clips": [], "events": []}
    if animation_timeline is not None:
        animation = {
            "duration_seconds": animation_timeline.duration_seconds,
            "clips": [
                {
                    "id": clip.id,
                    "start_seconds": clip.start_seconds,
                    "end_seconds": clip.end_seconds,
                    "speed": clip.speed,
                    "weight": clip.weight,
                    "mode": clip.mode.value,
                }
                for clip in animation_timeline.clips
            ],
            "events": [
                event.model_dump(mode="json")
                for event in animation_timeline.events
            ],
        }

    audio = []
    for index, track in enumerate(production_audio_tracks or []):
        start = float(track.get("start_seconds", 0))
        source_start = float(track.get("source_start_seconds") or 0)
        source_end = track.get("source_end_seconds")
        end = (
            start + max(0.0, float(source_end) - source_start)
            if source_end is not None
            else None
        )
        audio.append(
            {
                "id": f"production-audio-{index + 1}",
                "file": track.get("file"),
                "role": track.get("role", "effects"),
                "start_seconds": start,
                "end_seconds": end,
                "source_start_seconds": source_start,
                "source_end_seconds": (
                    float(source_end) if source_end is not None else None
                ),
                "volume": float(track.get("volume", 1)),
            }
        )

    audio.sort(key=lambda item: (item["start_seconds"], item["id"]))
    total_duration = cursor
    if animation_timeline is not None:
        total_duration = max(total_duration, animation_timeline.duration_seconds)
    if dialogue_track is not None:
        total_duration = max(total_duration, dialogue_track.duration_seconds)
    if audio:
        total_duration = max(
            total_duration,
            max((item["end_seconds"] or item["start_seconds"]) for item in audio),
        )

    return {
        "story_id": draft.story_id,
        "title": draft.title,
        "duration_seconds": total_duration,
        "scenes": scenes,
        "tracks": {
            "dialogue": dialogue,
            "animation": animation,
            "production_audio": audio,
        },
        "versions": versions or {},
    }


def locate_story_scene(
    scenes: list[dict[str, Any]], time_seconds: float
) -> dict[str, Any] | None:
    """Return the scene and scene-local time for a global story timestamp.

    Scene intervals are half-open, so an exact boundary belongs to the next
    scene. The final story endpoint remains addressable in the last scene.
    """
    if not scenes or time_seconds < 0:
        return None
    for scene in scenes:
        if scene["start_seconds"] <= time_seconds < scene["end_seconds"]:
            return {
                "scene_id": scene["scene_id"],
                "scene_time_seconds": time_seconds - scene["start_seconds"],
                "story_time_seconds": time_seconds,
            }
    last = scenes[-1]
    if time_seconds == last["end_seconds"]:
        return {
            "scene_id": last["scene_id"],
            "scene_time_seconds": last["duration_seconds"],
            "story_time_seconds": time_seconds,
        }
    return None
