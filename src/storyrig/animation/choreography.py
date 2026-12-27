"""Deterministic multi-actor choreography assembled from reusable performances."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from storyrig.animation.performances import (
    ActionPerformance,
    PerformanceSample,
    sample_performance,
)


class ChoreographyParticipant(BaseModel):
    """One actor's reusable performance and its offset on the shared timeline."""

    actor_id: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    performance: ActionPerformance
    start_offset_seconds: float = Field(default=0, ge=0)


class ChoreographyContact(BaseModel):
    """A named socket-to-socket contact interval on the shared timeline."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    actor_a: str = Field(min_length=1, max_length=100)
    socket_a: str = Field(min_length=1, max_length=80)
    actor_b: str = Field(min_length=1, max_length=100)
    socket_b: str = Field(min_length=1, max_length=80)
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)
    contact_type: Literal["hand_touch", "hand_grip", "body_contact", "prop_contact"]

    @model_validator(mode="after")
    def validate_contact(self) -> ChoreographyContact:
        if self.actor_a == self.actor_b:
            raise ValueError("Choreography contact must involve two different actors")
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Choreography contact end must follow its start")
        return self


class InteractionChoreography(BaseModel):
    """A synchronized, deterministic interaction between two or more actors."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    duration_seconds: float = Field(gt=0, le=600)
    participants: list[ChoreographyParticipant] = Field(min_length=2)
    contacts: list[ChoreographyContact] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_choreography(self) -> InteractionChoreography:
        actor_ids = [participant.actor_id for participant in self.participants]
        if len(actor_ids) != len(set(actor_ids)):
            raise ValueError("Choreography actor IDs must be unique")
        actor_set = set(actor_ids)
        for participant in self.participants:
            if participant.start_offset_seconds >= self.duration_seconds:
                raise ValueError("Participant starts outside choreography duration")
            if (
                participant.start_offset_seconds
                + participant.performance.duration_seconds
                > self.duration_seconds
            ):
                raise ValueError("Participant performance exceeds choreography duration")
        contact_ids = [contact.id for contact in self.contacts]
        if len(contact_ids) != len(set(contact_ids)):
            raise ValueError("Choreography contact IDs must be unique")
        for contact in self.contacts:
            if contact.actor_a not in actor_set or contact.actor_b not in actor_set:
                raise ValueError("Choreography contact references an unknown actor")
            if contact.end_seconds > self.duration_seconds:
                raise ValueError("Choreography contact exceeds choreography duration")
        return self


class ChoreographySample(BaseModel):
    """All actor poses and active shared contacts at one timeline time."""

    time_seconds: float
    actor_samples: dict[str, PerformanceSample]
    active_contact_ids: list[str]
    marker_events: list[str]


def sample_choreography(
    choreography: InteractionChoreography,
    time_seconds: float,
    previous_time_seconds: float | None = None,
) -> ChoreographySample:
    """Sample every actor against one shared clock without mutating source data.

    Participant offsets are translated into performance-local time. Contact
    windows and marker events remain on the shared choreography timeline.
    This layer coordinates authored motion and declares socket contacts; it
    does not solve IK or force socket positions to coincide.
    """
    if previous_time_seconds is not None:
        if previous_time_seconds > time_seconds:
            raise ValueError("Previous sample time cannot exceed current sample time")

    current = min(max(time_seconds, 0.0), choreography.duration_seconds)
    previous = (
        None
        if previous_time_seconds is None
        else min(max(previous_time_seconds, 0.0), choreography.duration_seconds)
    )

    actor_samples: dict[str, PerformanceSample] = {}
    marker_events: list[str] = []
    for participant in choreography.participants:
        local_time = current - participant.start_offset_seconds
        local_previous = (
            None
            if previous is None
            else previous - participant.start_offset_seconds
        )
        has_started = local_time >= 0
        crossed_start = (
            previous is not None
            and previous < participant.start_offset_seconds <= current
        )
        sample = sample_performance(
            participant.performance,
            max(0.0, local_time),
            previous_time_seconds=(
                None
                if local_previous is None or crossed_start
                else max(0.0, local_previous)
            ),
        )
        if not has_started:
            sample = sample.model_copy(
                update={
                    "phase_id": None,
                    "active_contact_ids": [],
                    "marker_ids": [],
                }
            )
        actor_samples[participant.actor_id] = sample
        if has_started:
            marker_events.extend(
                f"{participant.actor_id}:{marker_id}" for marker_id in sample.marker_ids
            )

    active_contacts = [
        contact.id
        for contact in choreography.contacts
        if contact.start_seconds <= current <= contact.end_seconds
    ]
    return ChoreographySample(
        time_seconds=current,
        actor_samples=actor_samples,
        active_contact_ids=active_contacts,
        marker_events=marker_events,
    )
