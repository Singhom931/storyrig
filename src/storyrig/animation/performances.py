from __future__ import annotations

from bisect import bisect_right
from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator

from storyrig.animation.clips import AnimationTrack
from storyrig.core.compat import StringEnum


class PerformancePhaseKind(StringEnum):
    ANTICIPATION = "anticipation"
    EXECUTION = "execution"
    CONTACT = "contact"
    FOLLOW_THROUGH = "follow_through"
    RECOVERY = "recovery"
    HOLD = "hold"


class PerformancePhase(BaseModel):
    """A named beat in an authored action, expressed in clip-local time."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    kind: PerformancePhaseKind
    start_seconds: Annotated[float, Field(ge=0)]
    end_seconds: Annotated[float, Field(gt=0)]
    label: str = Field(min_length=1, max_length=120)

    @model_validator(mode="after")
    def validate_interval(self) -> PerformancePhase:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Performance phase end must be after its start")
        return self


class PerformanceContact(BaseModel):
    """A time-bounded contact constraint between named rig sockets."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    start_seconds: Annotated[float, Field(ge=0)]
    end_seconds: Annotated[float, Field(gt=0)]
    actor_socket: str = Field(min_length=1, max_length=80)
    target_socket: str = Field(min_length=1, max_length=80)
    contact_type: Literal["foot_plant", "hand_touch", "hand_grip", "body_contact", "prop_contact"]

    @model_validator(mode="after")
    def validate_interval(self) -> PerformanceContact:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Contact end must be after its start")
        return self


class PerformanceMarker(BaseModel):
    """A deterministic one-shot event emitted at a clip-local timestamp."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    time_seconds: Annotated[float, Field(ge=0)]
    name: str = Field(min_length=1, max_length=120)
    payload: dict[str, str | int | float | bool] = Field(default_factory=dict)


class ActionPerformance(BaseModel):
    """Reusable, data-driven acting performance layered over StoryRig channels."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    duration_seconds: Annotated[float, Field(gt=0, le=600)]
    tracks: list[AnimationTrack] = Field(min_length=1)
    phases: list[PerformancePhase] = Field(min_length=1)
    contacts: list[PerformanceContact] = Field(default_factory=list)
    markers: list[PerformanceMarker] = Field(default_factory=list)
    loop: bool = False
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_performance(self) -> ActionPerformance:
        channels = [track.channel for track in self.tracks]
        if len(channels) != len(set(channels)):
            raise ValueError("Performance track channels must be unique")

        phase_ids = [phase.id for phase in self.phases]
        if len(phase_ids) != len(set(phase_ids)):
            raise ValueError("Performance phase IDs must be unique")
        previous_end = 0.0
        for phase in self.phases:
            if phase.end_seconds > self.duration_seconds:
                raise ValueError("Performance phase exceeds performance duration")
            if phase.start_seconds < previous_end:
                raise ValueError("Performance phases cannot overlap or move backwards")
            previous_end = phase.end_seconds

        contact_ids = [contact.id for contact in self.contacts]
        if len(contact_ids) != len(set(contact_ids)):
            raise ValueError("Performance contact IDs must be unique")
        for contact in self.contacts:
            if contact.end_seconds > self.duration_seconds:
                raise ValueError("Performance contact exceeds performance duration")

        marker_ids = [marker.id for marker in self.markers]
        if len(marker_ids) != len(set(marker_ids)):
            raise ValueError("Performance marker IDs must be unique")
        for marker in self.markers:
            if marker.time_seconds > self.duration_seconds:
                raise ValueError("Performance marker exceeds performance duration")

        for track in self.tracks:
            times = [keyframe.time_seconds for keyframe in track.keyframes]
            if times[0] != 0:
                raise ValueError("Every performance track must start at time zero")
            if times[-1] > self.duration_seconds:
                raise ValueError("Performance track exceeds performance duration")
        return self


class PerformanceSample(BaseModel):
    """Compact, deterministic result for one sampled performance time."""

    time_seconds: float
    channels: dict[str, float]
    phase_id: str | None = None
    active_contact_ids: list[str] = Field(default_factory=list)
    marker_ids: list[str] = Field(default_factory=list)


def _sample_track(track: AnimationTrack, time_seconds: float) -> float:
    frames = track.keyframes
    if time_seconds <= frames[0].time_seconds:
        return frames[0].value
    if time_seconds >= frames[-1].time_seconds:
        return frames[-1].value

    right_index = bisect_right(
        frames, time_seconds, key=lambda frame: frame.time_seconds
    )
    left, right = frames[right_index - 1], frames[right_index]
    progress = (time_seconds - left.time_seconds) / (
        right.time_seconds - left.time_seconds
    )
    # Smoothstep gives authored ease-in/ease-out without introducing a
    # runtime dependency or changing the existing linear MotionClip format.
    progress = progress * progress * (3.0 - 2.0 * progress)
    return left.value + (right.value - left.value) * progress


def sample_performance(
    performance: ActionPerformance,
    time_seconds: float,
    previous_time_seconds: float | None = None,
) -> PerformanceSample:
    """Sample channels and acting metadata without mutating the source.

    Event markers are emitted only when crossed. Passing no previous time
    emits markers at or before the requested time, which is useful for
    initial state reconstruction and deterministic seeking.
    """
    if previous_time_seconds is not None and previous_time_seconds > time_seconds:
        raise ValueError("Previous sample time cannot exceed current sample time")

    if performance.loop:
        sample_time = time_seconds % performance.duration_seconds
        previous_time = (
            None
            if previous_time_seconds is None
            else previous_time_seconds % performance.duration_seconds
        )
    else:
        sample_time = min(max(time_seconds, 0.0), performance.duration_seconds)
        previous_time = (
            None
            if previous_time_seconds is None
            else min(max(previous_time_seconds, 0.0), performance.duration_seconds)
        )

    channels = {
        track.channel: _sample_track(track, sample_time)
        for track in performance.tracks
    }
    phase_id = next(
        (
            phase.id
            for phase in performance.phases
            if phase.start_seconds <= sample_time <= phase.end_seconds
        ),
        None,
    )
    active_contacts = [
        contact.id
        for contact in performance.contacts
        if contact.start_seconds <= sample_time <= contact.end_seconds
    ]
    marker_ids = []
    for marker in performance.markers:
        if previous_time is None:
            crossed = marker.time_seconds <= sample_time
        elif performance.loop:
            # Compare absolute timeline time so events still fire when a
            # sample interval crosses the loop boundary.
            cycle = int(
                (previous_time_seconds - marker.time_seconds)
                // performance.duration_seconds
            ) + 1
            occurrence = (
                marker.time_seconds + cycle * performance.duration_seconds
            )
            crossed = occurrence <= time_seconds
        else:
            crossed = previous_time < marker.time_seconds <= sample_time
        if crossed:
            marker_ids.append(marker.id)
    return PerformanceSample(
        time_seconds=sample_time,
        channels=channels,
        phase_id=phase_id,
        active_contact_ids=active_contacts,
        marker_ids=marker_ids,
    )
