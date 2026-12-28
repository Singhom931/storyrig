from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe, sample_clip
from storyrig.animation.timeline import (
    AnimationTimeline,
    TimelineClip,
    TimelineEvent,
    TimelineTransition,
)
from storyrig.core.director import (
    DraftApprovalStatus,
    StoryDraft,
    compile_approved_scenes,
    compile_approved_timeline,
)


class ProductionScene(BaseModel):
    """A scene's position and identity in an approved story's render order."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    sequence_index: int = Field(ge=0)
    scene_id: str
    title: str
    start_seconds: float = Field(ge=0)
    duration_seconds: float = Field(gt=0)
    character_ids: tuple[str, ...]
    location_id: str | None = None

    @model_validator(mode="after")
    def validate_character_ids(self) -> ProductionScene:
        if len(self.character_ids) != len(set(self.character_ids)):
            raise ValueError("Production scene character IDs must be unique.")
        return self


class ProductionManifest(BaseModel):
    """Deterministic, renderer-independent package for an approved story."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    story_id: str
    title: str
    duration_seconds: float = Field(gt=0)
    scenes: tuple[ProductionScene, ...] = Field(min_length=1)
    timeline: AnimationTimeline

    @model_validator(mode="after")
    def validate_scene_sequence(self) -> ProductionManifest:
        scene_ids = [scene.scene_id for scene in self.scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise ValueError("Production scene IDs must be unique.")

        cursor = 0.0
        for index, scene in enumerate(self.scenes):
            if scene.sequence_index != index:
                raise ValueError("Production scene sequence indexes must be contiguous.")
            if abs(scene.start_seconds - cursor) > 1e-6:
                raise ValueError("Production scene start times must be contiguous.")
            cursor += scene.duration_seconds

        if abs(cursor - self.duration_seconds) > 1e-6:
            raise ValueError("Production duration must equal the sum of scene durations.")
        if abs(self.timeline.duration_seconds - self.duration_seconds) > 1e-6:
            raise ValueError("Production timeline duration must match the manifest.")
        return self


def _slice_clip_source(
    source: MotionClip, start_seconds: float, end_seconds: float, suffix: str
) -> MotionClip:
    """Copy a source-time window while preserving interpolated boundary poses."""
    tracks: list[AnimationTrack] = []
    for track in source.tracks:
        times = {
            start_seconds,
            end_seconds,
            *(
                frame.time_seconds
                for frame in track.keyframes
                if start_seconds < frame.time_seconds < end_seconds
            ),
        }
        frames = [
            MotionKeyframe(
                time_seconds=round(time - start_seconds, 9),
                value=sample_clip(source, time)[track.channel],
            )
            for time in sorted(times)
        ]
        tracks.append(AnimationTrack(channel=track.channel, keyframes=frames))
    return MotionClip(
        id=f"{source.id}-{suffix}",
        duration_seconds=end_seconds - start_seconds,
        tracks=tracks,
        loop=False,
    )


def extract_production_scene_timeline(
    manifest: ProductionManifest, scene_id: str
) -> AnimationTimeline:
    """Return one scene's timeline with clips/events rebased to scene-local time.

    Clips that cross a scene boundary are trimmed at interpolated poses rather than
    discarded. Events use half-open scene intervals to avoid duplicate boundary events.
    """
    scene = next((item for item in manifest.scenes if item.scene_id == scene_id), None)
    if scene is None:
        raise ValueError(f"Unknown production scene: {scene_id}")

    scene_start = scene.start_seconds
    scene_end = scene_start + scene.duration_seconds
    is_last_scene = scene.sequence_index == len(manifest.scenes) - 1
    placements: dict[str, TimelineClip] = {}
    for placement in manifest.timeline.clips:
        overlap_start = max(scene_start, placement.start_seconds)
        overlap_end = min(scene_end, placement.end_seconds)
        if overlap_end - overlap_start <= 1e-9:
            continue
        source_start = (overlap_start - placement.start_seconds) * placement.speed
        source_end = (overlap_end - placement.start_seconds) * placement.speed
        clipped_source = _slice_clip_source(
            placement.clip, source_start, source_end, scene_id
        )
        placements[placement.id] = TimelineClip(
            id=placement.id,
            clip=clipped_source,
            start_seconds=overlap_start - scene_start,
            speed=placement.speed,
            weight=placement.weight,
            mode=placement.mode,
        )

    transitions: list[TimelineTransition] = []
    for transition in manifest.timeline.transitions:
        source = placements.get(transition.from_clip_id)
        target = placements.get(transition.to_clip_id)
        if source is None or target is None:
            continue
        original_source = next(
            item for item in manifest.timeline.clips if item.id == transition.from_clip_id
        )
        original_target = next(
            item for item in manifest.timeline.clips if item.id == transition.to_clip_id
        )
        start = max(
            transition.start_seconds,
            scene_start,
            original_source.start_seconds,
            original_target.start_seconds,
        )
        end = min(
            transition.end_seconds,
            scene_end,
            original_source.end_seconds,
            original_target.end_seconds,
        )
        if end - start <= 1e-9:
            continue
        transitions.append(
            TimelineTransition(
                id=transition.id,
                from_clip_id=transition.from_clip_id,
                to_clip_id=transition.to_clip_id,
                start_seconds=start - scene_start,
                end_seconds=end - scene_start,
            )
        )

    events = [
        TimelineEvent(
            **{
                **event.model_dump(),
                "time_seconds": event.time_seconds - scene_start,
            }
        )
        for event in manifest.timeline.events
        if scene_start <= event.time_seconds < scene_end
        or (is_last_scene and event.time_seconds == scene_end)
    ]
    return AnimationTimeline(
        id=f"{manifest.story_id}_{scene.scene_id}_timeline",
        duration_seconds=scene.duration_seconds,
        clips=list(placements.values()),
        transitions=transitions,
        events=events,
    )


def compile_production_manifest(
    draft: StoryDraft, *, require_approval: bool = True
) -> ProductionManifest:
    """Compile a story into ordered scene metadata and one global timeline."""
    if require_approval and draft.approval_status != DraftApprovalStatus.APPROVED:
        raise ValueError("Story draft must be approved before production compilation.")

    plans = compile_approved_scenes(draft, require_approval=require_approval)
    timeline = compile_approved_timeline(draft, require_approval=require_approval)
    scenes: list[ProductionScene] = []
    cursor = 0.0
    for index, (source, plan) in enumerate(zip(draft.scenes, plans, strict=True)):
        scenes.append(
            ProductionScene(
                sequence_index=index,
                scene_id=plan.id,
                title=plan.title,
                start_seconds=cursor,
                duration_seconds=source.duration_seconds,
                character_ids=tuple(character.character_id for character in plan.characters),
                location_id=source.location_id,
            )
        )
        cursor += source.duration_seconds

    return ProductionManifest(
        story_id=draft.story_id,
        title=draft.title,
        duration_seconds=cursor,
        scenes=tuple(scenes),
        timeline=timeline,
    )
