"""Validated, deterministic prop ownership and interaction timelines."""

# isort: skip_file

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

# isort: skip_file


PropInteractionAction = Literal["pickup", "drop", "handover", "equip", "attach", "use"]
PropInteractionState = Literal["grounded", "held", "equipped", "attached"]


class PropInteractionEvent(BaseModel):
    """One authored prop interaction at an absolute timeline timestamp."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    time_seconds: float = Field(ge=0)
    action: PropInteractionAction
    actor_id: str = Field(min_length=1, max_length=100)
    target_actor_id: str | None = Field(default=None, min_length=1, max_length=100)
    socket_id: str | None = Field(default=None, min_length=1, max_length=80)
    target_socket_id: str | None = Field(default=None, min_length=1, max_length=80)

    @model_validator(mode="after")
    def validate_action_fields(self) -> PropInteractionEvent:
        if self.action in {"pickup", "equip", "attach"} and not self.socket_id:
            raise ValueError(f"{self.action} requires a socket_id")
        if self.action == "handover":
            if not self.target_actor_id:
                raise ValueError("handover requires a target_actor_id")
            if self.target_actor_id == self.actor_id:
                raise ValueError("handover target must be a different actor")
            if not self.target_socket_id:
                raise ValueError("handover requires the recipient target_socket_id")
            if not self.socket_id:
                raise ValueError("handover requires the giver socket_id")
        elif self.target_actor_id is not None or self.target_socket_id is not None:
            raise ValueError("target actor and socket are only valid for handover")
        return self


class PropInteractionTimeline(BaseModel):
    """A single prop's ordered, replayable interaction history."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    prop_id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    duration_seconds: float = Field(gt=0, le=36000)
    events: list[PropInteractionEvent] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_event_sequence(self) -> PropInteractionTimeline:
        event_ids = [event.id for event in self.events]
        if len(event_ids) != len(set(event_ids)):
            raise ValueError("Prop interaction event IDs must be unique")
        previous_time = -1.0
        state: PropInteractionState = "grounded"
        holder_id: str | None = None
        socket_id: str | None = None

        for event in self.events:
            if event.time_seconds > self.duration_seconds:
                raise ValueError("Prop interaction event exceeds timeline duration")
            if event.time_seconds < previous_time:
                raise ValueError("Prop interaction events must be ordered by time")
            previous_time = event.time_seconds
            state, holder_id, socket_id = _apply_event(
                event, state, holder_id, socket_id
            )
        return self


class PropInteractionSample(BaseModel):
    """Reconstructed prop state at one timeline time."""

    time_seconds: float
    state: PropInteractionState
    holder_id: str | None = None
    socket_id: str | None = None
    last_event_id: str | None = None
    last_action: PropInteractionAction | None = None
    applied_event_ids: list[str] = Field(default_factory=list)


def _apply_event(
    event: PropInteractionEvent,
    state: PropInteractionState,
    holder_id: str | None,
    socket_id: str | None,
) -> tuple[PropInteractionState, str | None, str | None]:
    """Apply one transition, rejecting impossible ownership or state changes."""
    if event.action == "pickup":
        if state != "grounded":
            raise ValueError("pickup requires a grounded prop")
        return "held", event.actor_id, event.socket_id

    if event.action == "drop":
        if state not in {"held", "equipped", "attached"} or holder_id != event.actor_id:
            raise ValueError("drop requires the current prop holder")
        return "grounded", None, None

    if event.action == "handover":
        if state != "held" or holder_id != event.actor_id:
            raise ValueError("handover requires the current holder to hold the prop")
        return "held", event.target_actor_id, event.socket_id

    if event.action == "equip":
        if state != "held" or holder_id != event.actor_id:
            raise ValueError("equip requires the current holder to hold the prop")
        return "equipped", event.actor_id, event.socket_id

    if event.action == "attach":
        if state not in {"held", "equipped"} or holder_id != event.actor_id:
            raise ValueError("attach requires the current holder to control the prop")
        return "attached", event.actor_id, event.socket_id

    if state not in {"held", "equipped", "attached"} or holder_id != event.actor_id:
        raise ValueError("use requires the current holder to control the prop")
    return state, holder_id, socket_id


def sample_prop_interaction(
    timeline: PropInteractionTimeline, time_seconds: float
) -> PropInteractionSample:
    """Replay events through the requested time without mutating the timeline."""
    current = min(max(time_seconds, 0.0), timeline.duration_seconds)
    state: PropInteractionState = "grounded"
    holder_id: str | None = None
    socket_id: str | None = None
    applied: list[str] = []
    last_event: PropInteractionEvent | None = None

    for event in timeline.events:
        if event.time_seconds > current:
            break
        state, holder_id, socket_id = _apply_event(
            event, state, holder_id, socket_id
        )
        applied.append(event.id)
        last_event = event

    return PropInteractionSample(
        time_seconds=current,
        state=state,
        holder_id=holder_id,
        socket_id=socket_id,
        last_event_id=last_event.id if last_event else None,
        last_action=last_event.action if last_event else None,
        applied_event_ids=applied,
    )
