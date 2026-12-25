from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.animation.clips import (
    AnimationLayer,
    AnimationTrack,
    BlendMode,
    MotionClip,
    MotionKeyframe,
    blend_samples,
    evaluate_layers,
    sample_clip,
)


class TimelineClip(BaseModel):
    """A clip instance placed on the global timeline."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    clip: MotionClip
    start_seconds: Annotated[float, Field(ge=0)]
    speed: Annotated[float, Field(gt=0, le=8)] = 1
    weight: Annotated[float, Field(ge=0, le=1)] = 1
    mode: BlendMode = BlendMode.OVERRIDE

    @property
    def end_seconds(self) -> float:
        return self.start_seconds + self.clip.duration_seconds / self.speed


def _replace_timeline_clip(
    timeline: AnimationTimeline, clip_id: str, replacement: TimelineClip
) -> AnimationTimeline:
    if not any(item.id == clip_id for item in timeline.clips):
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    clips = [
        replacement if item.id == clip_id else item for item in timeline.clips
    ]
    return AnimationTimeline.model_validate(
        {**timeline.model_dump(), "clips": [item.model_dump() for item in clips]}
    )


def move_timeline_clip(
    timeline: AnimationTimeline, clip_id: str, start_seconds: float
) -> AnimationTimeline:
    """Move a clip instance while preserving its source animation and settings."""
    if start_seconds < 0:
        raise ValueError("Clip start cannot be negative")
    placement = next((item for item in timeline.clips if item.id == clip_id), None)
    if placement is None:
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    return _replace_timeline_clip(
        timeline, clip_id, placement.model_copy(update={"start_seconds": start_seconds})
    )


def retime_timeline_clip(
    timeline: AnimationTimeline, clip_id: str, speed: float
) -> AnimationTimeline:
    """Change playback speed without modifying source keyframes."""
    if not 0 < speed <= 8:
        raise ValueError("Clip speed must be greater than zero and at most eight")
    placement = next((item for item in timeline.clips if item.id == clip_id), None)
    if placement is None:
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    return _replace_timeline_clip(
        timeline, clip_id, placement.model_copy(update={"speed": speed})
    )


def trim_timeline_clip(
    timeline: AnimationTimeline,
    clip_id: str,
    *,
    trim_start_seconds: float = 0,
    trim_end_seconds: float = 0,
) -> AnimationTimeline:
    """Trim source-time from either edge, preserving interpolated boundary poses."""
    placement = next((item for item in timeline.clips if item.id == clip_id), None)
    if placement is None:
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    source = placement.clip
    if trim_start_seconds < 0 or trim_end_seconds < 0:
        raise ValueError("Trim amounts cannot be negative")
    window_end = source.duration_seconds - trim_end_seconds
    if trim_start_seconds >= window_end:
        raise ValueError("Trim must leave a positive clip duration")
    window_duration = window_end - trim_start_seconds
    tracks: list[AnimationTrack] = []
    for track in source.tracks:
        times = {
            trim_start_seconds,
            window_end,
            *(
                frame.time_seconds
                for frame in track.keyframes
                if trim_start_seconds < frame.time_seconds < window_end
            ),
        }
        frames = [
            MotionKeyframe(
                time_seconds=round(time - trim_start_seconds, 9),
                value=sample_clip(source, time)[track.channel],
            )
            for time in sorted(times)
        ]
        tracks.append(AnimationTrack(channel=track.channel, keyframes=frames))
    trimmed = MotionClip(
        id=source.id,
        duration_seconds=window_duration,
        tracks=tracks,
        loop=source.loop,
    )
    replacement = placement.model_copy(
        update={
            "clip": trimmed,
            "start_seconds": placement.start_seconds
            + trim_start_seconds / placement.speed,
        }
    )
    return _replace_timeline_clip(timeline, clip_id, replacement)



def _slice_motion_clip(
    source: MotionClip, start_seconds: float, end_seconds: float, suffix: str
) -> MotionClip:
    duration = end_seconds - start_seconds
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
        duration_seconds=duration,
        tracks=tracks,
        loop=False,
    )


def split_timeline_clip(
    timeline: AnimationTimeline,
    clip_id: str,
    split_at_seconds: float,
    second_clip_id: str,
) -> AnimationTimeline:
    """Split a placed clip at source time, preserving its global playback timing."""
    placement = next((item for item in timeline.clips if item.id == clip_id), None)
    if placement is None:
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    source = placement.clip
    if source.loop:
        raise ValueError("Looping clips must be made non-looping before splitting")
    if not 0 < split_at_seconds < source.duration_seconds:
        raise ValueError("Split point must be inside the source clip")
    if any(item.id == second_clip_id for item in timeline.clips):
        raise ValueError(f"Timeline clip ID already exists: {second_clip_id}")
    if any(
        clip_id in (item.from_clip_id, item.to_clip_id)
        for item in timeline.transitions
    ):
        raise ValueError("Remove transitions referencing the clip before splitting")

    first_clip = _slice_motion_clip(source, 0, split_at_seconds, "part1")
    second_clip = _slice_motion_clip(
        source, split_at_seconds, source.duration_seconds, "part2"
    )
    first_placement = placement.model_copy(update={"clip": first_clip})
    second_placement = TimelineClip(
        id=second_clip_id,
        clip=second_clip,
        start_seconds=placement.start_seconds + split_at_seconds / placement.speed,
        speed=placement.speed,
        weight=placement.weight,
        mode=placement.mode,
    )
    clips = [
        first_placement if item.id == clip_id else item for item in timeline.clips
    ]
    clips.append(second_placement)
    return AnimationTimeline.model_validate(
        {**timeline.model_dump(), "clips": [item.model_dump() for item in clips]}
    )

def update_timeline_clip_blend(
    timeline: AnimationTimeline,
    clip_id: str,
    *,
    weight: float | None = None,
    mode: BlendMode | None = None,
) -> AnimationTimeline:
    """Update a placed clip's blend weight or mode without changing its source."""
    placement = next((item for item in timeline.clips if item.id == clip_id), None)
    if placement is None:
        raise ValueError(f"Unknown timeline clip: {clip_id}")
    changes: dict[str, object] = {}
    if weight is not None:
        changes["weight"] = weight
    if mode is not None:
        changes["mode"] = mode
    replacement = placement.model_copy(update=changes)
    return _replace_timeline_clip(timeline, clip_id, replacement)


class TimelineTransition(BaseModel):
    """A linear crossfade between two placed clips."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    from_clip_id: str
    to_clip_id: str
    start_seconds: Annotated[float, Field(ge=0)]
    end_seconds: Annotated[float, Field(gt=0)]

    @model_validator(mode="after")
    def validate_transition(self) -> TimelineTransition:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Transition end must be after its start")
        if self.from_clip_id == self.to_clip_id:
            raise ValueError("A transition must connect two different clips")
        return self


def set_timeline_transition(
    timeline: AnimationTimeline,
    transition: TimelineTransition,
) -> AnimationTimeline:
    """Create or replace a crossfade, validating clip references and overlap."""
    transitions = [
        item for item in timeline.transitions if item.id != transition.id
    ]
    transitions.append(transition)
    return AnimationTimeline.model_validate(
        {**timeline.model_dump(), "transitions": [item.model_dump() for item in transitions]}
    )


def remove_timeline_transition(
    timeline: AnimationTimeline, transition_id: str
) -> AnimationTimeline:
    """Remove a crossfade by ID; reject unknown IDs rather than silently no-op."""
    if not any(item.id == transition_id for item in timeline.transitions):
        raise ValueError(f"Unknown timeline transition: {transition_id}")
    transitions = [
        item.model_dump()
        for item in timeline.transitions
        if item.id != transition_id
    ]
    return AnimationTimeline.model_validate(
        {**timeline.model_dump(), "transitions": transitions}
    )


class TimelineEvent(BaseModel):
    """A structured marker emitted when playback crosses its timestamp."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    time_seconds: Annotated[float, Field(ge=0)]
    name: str = Field(min_length=1, max_length=100)
    payload: dict[str, str | int | float | bool] = Field(default_factory=dict)


class AnimationTimeline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    duration_seconds: Annotated[float, Field(gt=0, le=3600)]
    clips: list[TimelineClip] = Field(default_factory=list)
    transitions: list[TimelineTransition] = Field(default_factory=list)
    events: list[TimelineEvent] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_timeline(self) -> AnimationTimeline:
        clip_ids = [item.id for item in self.clips]
        if len(clip_ids) != len(set(clip_ids)):
            raise ValueError("Timeline clip IDs must be unique")
        event_ids = [item.id for item in self.events]
        if len(event_ids) != len(set(event_ids)):
            raise ValueError("Timeline event IDs must be unique")
        transition_ids = [item.id for item in self.transitions]
        if len(transition_ids) != len(set(transition_ids)):
            raise ValueError("Timeline transition IDs must be unique")
        by_id = {item.id: item for item in self.clips}
        for item in self.clips:
            if item.end_seconds > self.duration_seconds:
                raise ValueError("Timeline clip exceeds timeline duration")
        for transition in self.transitions:
            if transition.from_clip_id not in by_id or transition.to_clip_id not in by_id:
                raise ValueError("Transition references an unknown timeline clip")
            source = by_id[transition.from_clip_id]
            target = by_id[transition.to_clip_id]
            if transition.start_seconds < max(source.start_seconds, target.start_seconds):
                raise ValueError("Transition starts before both clips are active")
            if transition.end_seconds > min(source.end_seconds, target.end_seconds):
                raise ValueError("Transition must fit inside both clips' overlap")
            if transition.end_seconds > self.duration_seconds:
                raise ValueError("Transition exceeds timeline duration")
        for index, transition in enumerate(self.transitions):
            transition_clips = {transition.from_clip_id, transition.to_clip_id}
            for other in self.transitions[index + 1 :]:
                if not transition_clips.intersection(
                    {other.from_clip_id, other.to_clip_id}
                ):
                    continue
                overlaps = max(transition.start_seconds, other.start_seconds) < min(
                    transition.end_seconds, other.end_seconds
                )
                if overlaps:
                    raise ValueError(
                        "Transitions sharing a clip cannot overlap in time"
                    )
        if any(event.time_seconds > self.duration_seconds for event in self.events):
            raise ValueError("Timeline event exceeds timeline duration")
        return self


class TimelineSampleRequest(BaseModel):
    timeline: AnimationTimeline
    time_seconds: Annotated[float, Field(ge=0)]
    previous_time_seconds: Annotated[float, Field(ge=-1)] = -1


def sample_timeline(
    timeline: AnimationTimeline,
    time_seconds: float,
    previous_time_seconds: float = -1,
) -> dict[str, object]:
    """Evaluate active clips and return events crossed since the previous sample."""
    if time_seconds > timeline.duration_seconds:
        raise ValueError("Sample time exceeds timeline duration")
    if previous_time_seconds > time_seconds:
        raise ValueError("Previous sample time cannot exceed current sample time")
    if previous_time_seconds > timeline.duration_seconds:
        raise ValueError("Previous sample time exceeds timeline duration")

    placements = {item.id: item for item in timeline.clips}
    transitioned: set[str] = set()
    transition_samples: list[tuple[dict[str, float], float]] = []
    for transition in timeline.transitions:
        if transition.start_seconds <= time_seconds <= transition.end_seconds:
            progress = (time_seconds - transition.start_seconds) / (
                transition.end_seconds - transition.start_seconds
            )
            source = placements[transition.from_clip_id]
            target = placements[transition.to_clip_id]
            source_local = (time_seconds - source.start_seconds) * source.speed
            target_local = (time_seconds - target.start_seconds) * target.speed
            transition_samples.extend(
                [
                    (sample_clip(source.clip, source_local), (1 - progress) * source.weight),
                    (sample_clip(target.clip, target_local), progress * target.weight),
                ]
            )
            transitioned.update((source.id, target.id))

    layers: list[AnimationLayer] = []
    for placement in timeline.clips:
        if placement.id in transitioned:
            continue
        starts_another_clip = any(
            other.id != placement.id and other.start_seconds == time_seconds
            for other in timeline.clips
        )
        if (
            placement.start_seconds <= time_seconds <= placement.end_seconds
            and not (placement.end_seconds == time_seconds and starts_another_clip)
        ):
            local_time = (time_seconds - placement.start_seconds) * placement.speed
            layers.append(
                AnimationLayer(
                    clip=placement.clip,
                    time_seconds=local_time,
                    weight=placement.weight,
                    mode=placement.mode,
                )
            )

    channels = evaluate_layers(layers) if layers else {}
    if transition_samples:
        channels = {**channels, **blend_samples(transition_samples)}

    events = [
        event.model_dump()
        for event in timeline.events
        if previous_time_seconds < event.time_seconds <= time_seconds
    ]
    return {
        "timeline_id": timeline.id,
        "time_seconds": time_seconds,
        "channels": channels,
        "events": events,
    }


class ProjectTimelineUpdateRequest(BaseModel):
    """Optimistic update contract for a project's persisted animation timeline."""

    model_config = ConfigDict(extra="forbid")

    timeline: AnimationTimeline
    expected_version: Annotated[int, Field(ge=0)]
    updated_by: str = Field(min_length=1, max_length=120)


class ProjectTimelineRestoreRequest(BaseModel):
    """Restore an immutable timeline revision as a new current version."""

    model_config = ConfigDict(extra="forbid")

    source_version: Annotated[int, Field(ge=1)]
    expected_version: Annotated[int, Field(ge=1)]
    restored_by: str = Field(min_length=1, max_length=120)
