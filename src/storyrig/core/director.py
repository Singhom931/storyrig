from __future__ import annotations

from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.motions import build_motion_clip
from storyrig.animation.prop_interactions import PropInteractionTimeline
from storyrig.animation.timeline import (
    AnimationTimeline,
    TimelineClip,
    TimelineEvent,
)
from storyrig.core.catalog import MOTIONS
from storyrig.core.compat import StringEnum
from storyrig.core.models import CharacterState, SceneAction, ScenePlan, Vec2


class DraftApprovalStatus(StringEnum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"


class StoryBrief(BaseModel):
    """Bounded input contract for a provider-independent story director."""

    model_config = ConfigDict(extra="forbid")

    story_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    premise: str = Field(min_length=20, max_length=4000)
    genre: str = Field(min_length=1, max_length=60)
    tone: str = Field(min_length=1, max_length=60)
    target_duration_seconds: int = Field(ge=5, le=3600, default=120)
    desired_scene_count: int = Field(ge=1, le=12, default=3)
    cast_ids: list[str] = Field(min_length=1, max_length=20)
    location_ids: list[str] = Field(default_factory=list, max_length=30)
    cast_roles: dict[str, str] = Field(default_factory=dict, max_length=20)
    cast_profiles: dict[str, str] = Field(default_factory=dict, max_length=20)

    @model_validator(mode="after")
    def validate_reference_lists(self) -> StoryBrief:
        if len(self.cast_ids) != len(set(self.cast_ids)):
            raise ValueError("Story brief cast IDs must be unique.")
        if len(self.location_ids) != len(set(self.location_ids)):
            raise ValueError("Story brief location IDs must be unique.")
        unknown_role_ids = sorted(set(self.cast_roles) - set(self.cast_ids))
        if unknown_role_ids:
            raise ValueError(f"Cast roles reference unknown character IDs: {unknown_role_ids}.")
        unknown_profile_ids = sorted(set(self.cast_profiles) - set(self.cast_ids))
        if unknown_profile_ids:
            raise ValueError(
                f"Cast profiles reference unknown character IDs: {unknown_profile_ids}."
            )
        if any(not role.strip() or len(role) > 100 for role in self.cast_roles.values()):
            raise ValueError("Cast roles must be non-empty and at most 100 characters.")
        if any(
            not profile.strip() or len(profile) > 2500
            for profile in self.cast_profiles.values()
        ):
            raise ValueError("Cast profiles must be non-empty and at most 2500 characters.")
        return self


class DirectorDialogueLine(BaseModel):
    """A spoken line timed relative to the start of its scene."""

    model_config = ConfigDict(extra="forbid")

    speaker_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    text: str = Field(min_length=1, max_length=5000)
    start_seconds: float = Field(ge=0, le=900)
    end_seconds: float = Field(gt=0, le=900)

    @model_validator(mode="after")
    def validate_line(self) -> DirectorDialogueLine:
        if not self.text.strip():
            raise ValueError("Dialogue text must not be blank.")
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Dialogue line end_seconds must be after start_seconds.")
        return self


class DirectorSceneDraft(BaseModel):
    """One proposed scene; fields are descriptive and never executable code."""

    model_config = ConfigDict(extra="forbid")

    scene_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    summary: str = Field(min_length=1, max_length=1200)
    dramatic_purpose: str = Field(min_length=1, max_length=500)
    duration_seconds: int = Field(ge=1, le=900)
    character_ids: list[str] = Field(min_length=1, max_length=20)
    location_id: str | None = None
    actions: list[SceneAction] = Field(default_factory=list, max_length=40)
    prop_interactions: list[PropInteractionTimeline] = Field(default_factory=list, max_length=40)
    dialogue: list[DirectorDialogueLine] = Field(default_factory=list, max_length=40)
    starting_positions: dict[str, Vec2] = Field(default_factory=dict)
    starting_facings: dict[str, Literal["left", "right"]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_dialogue(self) -> DirectorSceneDraft:
        for line in self.dialogue:
            if line.speaker_id not in self.character_ids:
                raise ValueError(
                    f"Dialogue speaker '{line.speaker_id}' must be present in the scene cast."
                )
            if line.end_seconds > self.duration_seconds:
                raise ValueError("Dialogue line exceeds its scene duration.")
        unknown_position_ids = sorted(set(self.starting_positions) - set(self.character_ids))
        if unknown_position_ids:
            raise ValueError(
                "Starting positions reference characters outside the scene cast: "
                f"{unknown_position_ids}."
            )
        unknown_facing_ids = sorted(
            set(self.starting_facings) - set(self.character_ids)
        )
        if unknown_facing_ids:
            raise ValueError(
                "Starting facings reference characters outside the scene cast: "
                f"{unknown_facing_ids}."
            )
        for timeline in self.prop_interactions:
            if timeline.duration_seconds > self.duration_seconds:
                raise ValueError(
                    f"Prop interaction timeline '{timeline.id}' exceeds its scene duration."
                )
            for event in timeline.events:
                if (
                    event.action in {"pickup", "drop", "handover"}
                    and event.time_seconds >= self.duration_seconds
                ):
                    raise ValueError(
                        f"Prop interaction event '{event.id}' must leave time "
                        "for its native scene action."
                    )
                if event.actor_id not in self.character_ids:
                    raise ValueError(
                        f"Prop interaction actor '{event.actor_id}' must be present "
                        "in the scene cast."
                    )
                if (
                    event.target_actor_id is not None
                    and event.target_actor_id not in self.character_ids
                ):
                    raise ValueError(
                        f"Prop interaction target '{event.target_actor_id}' must be "
                        "present in the scene cast."
                    )
        for action in self.actions:
            target_actor_id = action.target_actor_id
            if target_actor_id is None:
                continue
            if action.actor_id not in self.character_ids:
                raise ValueError(
                    f"Interaction actor '{action.actor_id}' must be present "
                    "in the scene cast."
                )
            if target_actor_id not in self.character_ids:
                raise ValueError(
                    f"Interaction target '{target_actor_id}' must be present "
                    "in the scene cast."
                )
            missing_positions = sorted(
                {action.actor_id, target_actor_id} - set(self.starting_positions)
            )
            if missing_positions:
                raise ValueError(
                    "Character interactions require starting positions for both "
                    f"participants: {missing_positions}."
                )
        return self


class StoryDraft(BaseModel):
    """Untrusted provider output, held in a pending state until a human approves it."""

    model_config = ConfigDict(extra="forbid")

    schema_version: int = Field(default=1, ge=1, le=1)
    story_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    scenes: list[DirectorSceneDraft] = Field(min_length=1, max_length=12)
    approval_status: DraftApprovalStatus = DraftApprovalStatus.PENDING_APPROVAL

    @model_validator(mode="after")
    def validate_unique_scenes(self) -> StoryDraft:
        scene_ids = [scene.scene_id for scene in self.scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise ValueError("Director scene IDs must be unique.")
        return self


class ContinuityIssue(BaseModel):
    """A review finding tied to one or more proposed scenes."""

    model_config = ConfigDict(extra="forbid")

    code: str
    severity: str
    message: str
    scene_ids: list[str] = Field(default_factory=list)


class ContinuityReport(BaseModel):
    """Deterministic cross-scene checks; warnings require editorial judgement."""

    model_config = ConfigDict(extra="forbid")

    valid: bool
    issues: list[ContinuityIssue] = Field(default_factory=list)

    @property
    def errors(self) -> list[ContinuityIssue]:
        return [issue for issue in self.issues if issue.severity == "error"]

    @property
    def warnings(self) -> list[ContinuityIssue]:
        return [issue for issue in self.issues if issue.severity == "warning"]


def validate_story_continuity(
    brief: StoryBrief, draft: StoryDraft
) -> ContinuityReport:
    """Check references and flag cast/location gaps across the ordered scene list."""
    issues = [
        ContinuityIssue(
            code="draft_reference_error",
            severity="error",
            message=message,
        )
        for message in validate_story_draft(brief, draft)
    ]
    cast_scene_indexes: dict[str, list[int]] = {
        character_id: [
            index
            for index, scene in enumerate(draft.scenes)
            if character_id in scene.character_ids
        ]
        for character_id in brief.cast_ids
    }
    for character_id, indexes in cast_scene_indexes.items():
        if not indexes:
            issues.append(
                ContinuityIssue(
                    code="unused_cast_member",
                    severity="warning",
                    message=(
                        f"Cast member '{character_id}' is not assigned to any scene."
                    ),
                )
            )
        elif len(indexes) > 1 and any(
            right - left > 1 for left, right in zip(indexes, indexes[1:], strict=False)
        ):
            issues.append(
                ContinuityIssue(
                    code="character_reentry",
                    severity="warning",
                    message=(
                        f"Cast member '{character_id}' leaves and later re-enters "
                        "the scene sequence; review their off-screen continuity."
                    ),
                    scene_ids=[
                        draft.scenes[index].scene_id for index in indexes
                    ],
                )
            )
    used_locations = {
        scene.location_id for scene in draft.scenes if scene.location_id is not None
    }
    for location_id in brief.location_ids:
        if location_id not in used_locations:
            issues.append(
                ContinuityIssue(
                    code="unused_location",
                    severity="warning",
                    message=(
                        f"Location '{location_id}' is supplied in the brief but "
                        "is not used by any scene."
                    ),
                )
            )
    if brief.location_ids:
        for scene in draft.scenes:
            if scene.location_id is None:
                issues.append(
                    ContinuityIssue(
                        code="missing_scene_location",
                        severity="warning",
                        message=f"Scene '{scene.scene_id}' has no location assignment.",
                        scene_ids=[scene.scene_id],
                    )
                )
    return ContinuityReport(
        valid=not any(issue.severity == "error" for issue in issues),
        issues=issues,
    )


class DirectorProvider(Protocol):
    """Adapter contract implemented by hosted or local model providers."""

    def generate(self, brief: StoryBrief, *, output_schema: dict[str, object]) -> object:
        """Return a JSON-compatible structured draft; it is always treated as untrusted."""


def validate_story_draft(brief: StoryBrief, draft: StoryDraft) -> list[str]:
    """Apply semantic checks that a JSON schema cannot express."""
    errors: list[str] = []
    if draft.story_id != brief.story_id:
        errors.append("Draft story_id must match the submitted brief.")
    if len(draft.scenes) != brief.desired_scene_count:
        errors.append(
            f"Draft must contain exactly {brief.desired_scene_count} scenes."
        )
    known_cast = set(brief.cast_ids)
    known_locations = set(brief.location_ids)
    total_duration = 0
    for index, scene in enumerate(draft.scenes):
        unknown_cast = sorted(set(scene.character_ids) - known_cast)
        if unknown_cast:
            errors.append(f"Scene {index} references unknown cast IDs: {unknown_cast}.")
        if len(scene.character_ids) != len(set(scene.character_ids)):
            errors.append(f"Scene {index} contains duplicate character IDs.")
        if scene.location_id and scene.location_id not in known_locations:
            errors.append(
                f"Scene {index} references unknown location '{scene.location_id}'."
            )
        total_duration += scene.duration_seconds
        for action_index, action in enumerate(scene.actions):
            if action.actor_id not in scene.character_ids:
                errors.append(
                    f"Scene {index} action {action_index} references actor "
                    f"'{action.actor_id}' who is not assigned to the scene."
                )
            if action.motion not in MOTIONS:
                errors.append(
                    f"Scene {index} action {action_index} uses unknown motion "
                    f"'{action.motion}'."
                )
            if (
                action.target_actor_id is not None
                and action.target_actor_id not in scene.character_ids
            ):
                errors.append(
                    f"Scene {index} action {action_index} references interaction target "
                    f"'{action.target_actor_id}' who is not assigned to the scene."
                )
            if action.start_seconds + action.duration_seconds > scene.duration_seconds:
                errors.append(
                    f"Scene {index} action {action_index} exceeds the scene duration."
                )
    if total_duration > brief.target_duration_seconds * 2:
        errors.append("Draft scene durations exceed twice the requested story duration.")
    return errors


_NATIVE_ACTION_FALLBACKS: dict[str, str] = {
    "smile": "happy",
    "grin": "happy",
    "laugh": "funny",
    "sigh": "sad",
    "cry": "cry",
    "gasp": "gasp",
    "nod": "nod",
    "point": "point",
    "beckon": "wave",
    "offerhand": "reach",
    "backaway": "backaway",
    "run": "run",
    "walk": "walk",
    "sit": "sit",
    "kneel": "kneel",
    "crouch": "crouch",
    "push": "combat_push",
    "shove": "combat_shove",
    "punch": "punch",
    "kick": "kick",
    "stumble": "stumble",
    "fall": "fall",
    "dance": "dance",
    "celebrate": "celebrate",
    "shrug": "shrug",
    "bow": "bow",
    "wave": "wave",
    "clap": "clap",
}


def _normalize_provider_action_fields(raw: object) -> object:
    """Normalize common model shorthand while keeping engine validation strict.

    Bare CharAI action names are completed to calls, prop shorthand is routed
    through StoryRig's typed prop contract, and prop ownership is reconciled
    against the timeline's replayable state.
    """
    if not isinstance(raw, dict):
        return raw

    from storyrig.render.charai_renderer import CharAIActionKeyframe

    normalized = dict(raw)
    scenes = raw.get("scenes")
    if not isinstance(scenes, list):
        return normalized

    normalized_scenes: list[object] = []
    action_prop_holders: dict[str, str] = {}
    for scene in scenes:
        if not isinstance(scene, dict):
            normalized_scenes.append(scene)
            continue
        scene_copy = dict(scene)
        actions = scene.get("actions")
        if isinstance(actions, list):
            normalized_actions: list[object] = []
            for action in actions:
                if not isinstance(action, dict):
                    normalized_actions.append(action)
                    continue
                action_copy = dict(action)
                if (
                    action_copy.get("target_actor_id") is not None
                    and action_copy.get("target") is not None
                ):
                    action_copy.pop("target", None)

                prop_action = action_copy.get("prop_action")
                if action_copy.get("reach_target") is not None:
                    if prop_action == "handover":
                        if action_copy.get("handover_reach_target") is None:
                            action_copy["handover_reach_target"] = action_copy[
                                "reach_target"
                            ]
                        action_copy.pop("reach_target", None)
                    elif prop_action != "pickup":
                        action_copy.pop("reach_target", None)

                approach_distance = action_copy.get("approach_distance")
                if (
                    isinstance(approach_distance, (int, float))
                    and approach_distance <= 0
                ):
                    action_copy["approach_distance"] = 80

                charai_action = action_copy.get("charai_action")
                if isinstance(charai_action, str):
                    candidate = charai_action.strip()
                    action_name = candidate.split("(", 1)[0].strip().lower()
                    # Native prop interactions carry ownership and socket data;
                    # do not leave these actions as untyped CharAI side effects.
                    if action_name in {"pickup", "putdown", "drop"} and action_copy.get(
                        "prop_id"
                    ):
                        action_copy["prop_action"] = (
                            "pickup" if action_name == "pickup" else "release"
                        )
                        action_copy["charai_action"] = None
                    elif (
                        action_name == "give"
                        and action_copy.get("prop_id")
                        and action_copy.get("target_actor_id")
                    ):
                        action_copy["prop_action"] = "handover"
                        action_copy["charai_action"] = None
                    else:
                        if action_name == "sit" and candidate == "sit":
                            candidate = "sit(on=chair)"
                        elif "(" not in candidate and candidate.replace("_", "").isalnum():
                            candidate += "()"
                        try:
                            CharAIActionKeyframe(time_seconds=0, action=candidate)
                        except (TypeError, ValueError):
                            # Preserve the intended beat using a native StoryRig
                            # performance when the CharAI call is unavailable or
                            # omitted required arguments.
                            fallback_motion = _NATIVE_ACTION_FALLBACKS.get(action_name)
                            if action_name == "give" and action_copy.get("prop_id"):
                                if action_copy.get("target_actor_id"):
                                    action_copy["prop_action"] = "handover"
                                else:
                                    fallback_motion = "reach"
                            elif action_name == "pickup" and action_copy.get("prop_id"):
                                action_copy["prop_action"] = "pickup"
                            elif action_name in {"putdown", "drop"} and action_copy.get(
                                "prop_id"
                            ):
                                action_copy["prop_action"] = "release"
                            if fallback_motion is not None:
                                action_copy["motion"] = fallback_motion
                            action_copy["charai_action"] = None
                        else:
                            action_copy["charai_action"] = candidate
                # CharAI shorthand may establish prop_action above, so validate
                # interaction-only fields only after shorthand has been normalized.
                normalized_prop_action = action_copy.get("prop_action")
                if (
                    action_copy.get("prop_grip_pose_id") is not None
                    and normalized_prop_action != "pickup"
                ):
                    action_copy.pop("prop_grip_pose_id", None)
                if (
                    action_copy.get("handover_grip_pose_id") is not None
                    and normalized_prop_action != "handover"
                ):
                    action_copy.pop("handover_grip_pose_id", None)
                if (
                    action_copy.get("handover_reach_target") is not None
                    and normalized_prop_action != "handover"
                ):
                    action_copy.pop("handover_reach_target", None)
                normalized_actions.append(action_copy)
            # Prop ownership is independent of the actor performing the visible
            # beat. Reconcile action-based release/throw/handover events against
            # the preceding pickup so a provider cannot release a prop as the
            # wrong character (or release a prop that nobody picked up).
            ownership_events = [
                (index, action_copy)
                for index, action_copy in enumerate(normalized_actions)
                if isinstance(action_copy, dict)
            ]
            # Mirror the compiler's actor-scoped scheduling exactly. Explicit
            # start_seconds can delay an action, while actions for the same actor
            # remain sequential. Ownership transitions occur when the prop event
            # is emitted (pickup at start unless it has a reach target; all other
            # prop actions at action end).
            actor_offsets: dict[str, float] = {}
            ownership_times: dict[int, float] = {}
            for index, action_copy in enumerate(normalized_actions):
                if not isinstance(action_copy, dict):
                    continue
                actor_id = action_copy.get("actor_id")
                if not isinstance(actor_id, str):
                    continue
                raw_start = action_copy.get("start_seconds", 0)
                requested_start = (
                    float(raw_start)
                    if isinstance(raw_start, (int, float))
                    and not isinstance(raw_start, bool)
                    else 0.0
                )
                duration = action_copy.get("duration_seconds", 1)
                duration = (
                    float(duration)
                    if isinstance(duration, (int, float))
                    and not isinstance(duration, bool)
                    else 1.0
                )
                action_start = max(actor_offsets.get(actor_id, 0.0), requested_start)
                actor_offsets[actor_id] = action_start + duration
                if action_copy.get("prop_action") is not None:
                    event_time = action_start
                    if (
                        action_copy.get("prop_action") != "pickup"
                        or action_copy.get("reach_target") is not None
                    ):
                        event_time += duration
                    ownership_times[index] = event_time
            ownership_events = [
                (index, action_copy)
                for index, action_copy in enumerate(normalized_actions)
                if index in ownership_times and isinstance(action_copy, dict)
            ]
            # The compiler orders pickup before other prop events at equal times;
            # preserve authored order for all remaining ties.
            ownership_events.sort(
                key=lambda item: (
                    ownership_times[item[0]],
                    0 if item[1].get("prop_action") == "pickup" else 1,
                    item[0],
                )
            )
            for _, action_copy in ownership_events:
                prop_id = action_copy.get("prop_id")
                prop_action = action_copy.get("prop_action")
                actor_id = action_copy.get("actor_id")
                if not isinstance(prop_id, str) or not isinstance(actor_id, str):
                    continue
                if prop_action == "pickup":
                    action_copy["prop_actor_id"] = actor_id
                    action_prop_holders[prop_id] = actor_id
                elif prop_action == "handover":
                    holder_id = action_prop_holders.get(prop_id)
                    if holder_id is not None:
                        action_copy["prop_actor_id"] = holder_id
                        target_actor_id = action_copy.get("target_actor_id")
                        if isinstance(target_actor_id, str):
                            action_prop_holders[prop_id] = target_actor_id
                        else:
                            action_copy["prop_action"] = None
                            action_prop_holders.pop(prop_id, None)
                    else:
                        action_copy["prop_action"] = None
                elif prop_action in {"release", "throw"}:
                    holder_id = action_prop_holders.get(prop_id)
                    if holder_id is None:
                        # Ignore impossible release attempts; preserve the
                        # character's movement/performance action.
                        action_copy["prop_action"] = None
                    else:
                        action_copy["prop_actor_id"] = holder_id
                        action_prop_holders.pop(prop_id, None)
            scene_copy["actions"] = normalized_actions

        timelines = scene.get("prop_interactions")
        if isinstance(timelines, list):
            normalized_timelines: list[object] = []
            for timeline in timelines:
                if not isinstance(timeline, dict):
                    normalized_timelines.append(timeline)
                    continue
                timeline_copy = dict(timeline)
                scene_duration = scene_copy.get("duration_seconds")
                if (
                    isinstance(scene_duration, (int, float))
                    and not isinstance(scene_duration, bool)
                    and scene_duration > 0
                ):
                    timeline_duration = timeline_copy.get("duration_seconds")
                    if (
                        isinstance(timeline_duration, (int, float))
                        and not isinstance(timeline_duration, bool)
                        and timeline_duration > scene_duration
                    ):
                        # Providers sometimes plan prop beats against a longer
                        # imagined scene. Keep the authored scene duration as
                        # authoritative and trim the timeline to its boundary.
                        timeline_copy["duration_seconds"] = float(scene_duration)
                events = timeline.get("events")
                if isinstance(events, list):
                    if (
                        isinstance(scene_duration, (int, float))
                        and not isinstance(scene_duration, bool)
                    ):
                        # Events at or beyond the scene cut cannot be rendered.
                        # Remove them before replay validation so an otherwise
                        # usable interaction history does not reject the draft.
                        events = [
                            event
                            for event in events
                            if not (
                                isinstance(event, dict)
                                and isinstance(event.get("time_seconds"), (int, float))
                                and not isinstance(event.get("time_seconds"), bool)
                                and event["time_seconds"] >= scene_duration
                            )
                        ]
                    # Provider event arrays may be authored out of time order.
                    # Replay and store them chronologically so ownership repair and
                    # PropInteractionTimeline validation observe the same sequence.
                    event_priority = {
                        "pickup": 0,
                        "handover": 1,
                        "use": 2,
                        "equip": 2,
                        "attach": 2,
                        "drop": 3,
                    }
                    indexed_events = list(enumerate(events))
                    indexed_events.sort(
                        key=lambda item: (
                            (
                                float(item[1].get("time_seconds", 0))
                                if isinstance(item[1], dict)
                                and isinstance(item[1].get("time_seconds", 0), (int, float))
                                and not isinstance(item[1].get("time_seconds", 0), bool)
                                else 0.0
                            ),
                            event_priority.get(item[1].get("action"), 4)
                            if isinstance(item[1], dict)
                            else 4,
                            item[0],
                        )
                    )
                    holder_id: str | None = None
                    normalized_events: list[object] = []
                    for _, event in indexed_events:
                        if not isinstance(event, dict):
                            normalized_events.append(event)
                            continue
                        event_copy = dict(event)
                        event_action = event_copy.get("action")
                        actor_id = event_copy.get("actor_id")
                        if event_action == "pickup":
                            holder_id = actor_id if isinstance(actor_id, str) else None
                        elif event_action == "handover" and holder_id is not None:
                            # The replayed holder is authoritative. Providers
                            # sometimes assign the handover to the recipient or
                            # another scene actor instead of the current holder.
                            event_copy["actor_id"] = holder_id
                            target_actor_id = event_copy.get("target_actor_id")
                            holder_id = (
                                target_actor_id
                                if isinstance(target_actor_id, str)
                                else None
                            )
                        elif event_action in {"use", "equip", "attach"} and holder_id is not None:
                            # These actions must be performed by the actor who
                            # currently controls the prop, not a guessed actor.
                            event_copy["actor_id"] = holder_id
                        elif event_action == "drop":
                            if holder_id is None:
                                # Dropping an already-grounded prop has no effect.
                                continue
                            event_copy["actor_id"] = holder_id
                            holder_id = None
                        normalized_events.append(event_copy)
                    timeline_copy["events"] = normalized_events
                normalized_timelines.append(timeline_copy)
            scene_copy["prop_interactions"] = normalized_timelines

        normalized_scenes.append(scene_copy)
    normalized["scenes"] = normalized_scenes
    return normalized


def generate_story_draft(brief: StoryBrief, provider: DirectorProvider) -> StoryDraft:
    """Generate and validate a draft, overriding any provider-supplied approval status."""
    raw = provider.generate(brief, output_schema=StoryDraft.model_json_schema())
    draft = StoryDraft.model_validate(_normalize_provider_action_fields(raw))
    errors = validate_story_draft(brief, draft)
    if errors:
        raise ValueError("Invalid story draft: " + " ".join(errors))
    return draft.model_copy(update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL})


def approve_story_draft(draft: StoryDraft, *, approved_by: str, confirmation: bool) -> StoryDraft:
    """Explicit human-triggered transition; generation cannot approve its own output."""
    approver = approved_by.strip()
    if not approver:
        raise ValueError("approved_by must identify the human approver.")
    if confirmation is not True:
        raise ValueError("Explicit approval confirmation is required.")
    if draft.approval_status != DraftApprovalStatus.PENDING_APPROVAL:
        raise ValueError("Only pending story drafts can be approved.")
    return draft.model_copy(update={"approval_status": DraftApprovalStatus.APPROVED})


def compile_approved_scenes(
    draft: StoryDraft, *, require_approval: bool = True
) -> list[ScenePlan]:
    """Compile scene descriptions; production callers may explicitly allow drafts."""
    if require_approval and draft.approval_status != DraftApprovalStatus.APPROVED:
        raise ValueError("Story draft must be approved before scene compilation.")
    return [
        ScenePlan(
            id=scene.scene_id,
            title=scene.title,
            characters=[
                CharacterState(
                    character_id=character_id,
                    position=scene.starting_positions.get(character_id, Vec2()),
                )
                for character_id in scene.character_ids
            ],
            actions=scene.actions,
            approval_status=draft.approval_status,
        )
        for scene in draft.scenes
    ]



class DirectorDraftValidationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    brief: StoryBrief
    draft: StoryDraft


class DirectorDraftApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    brief: StoryBrief
    draft: StoryDraft
    approved_by: str = Field(min_length=1, max_length=120)
    confirmation: bool


class DirectorDraftUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    brief: StoryBrief
    draft: StoryDraft
    expected_version: int = Field(ge=1)
    updated_by: str = Field(min_length=1, max_length=120)


class DirectorStoredApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_version: int = Field(ge=1)
    approved_by: str = Field(min_length=1, max_length=120)
    confirmation: bool


class DirectorDraftRestoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_version: int = Field(ge=1)
    expected_version: int = Field(ge=1)
    restored_by: str = Field(min_length=1, max_length=120)


class DirectorDraftBranchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new_story_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    source_version: int | None = Field(default=None, ge=1)
    branched_by: str = Field(min_length=1, max_length=120)


class DirectorProjectImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    package: dict[str, Any]
    imported_by: str = Field(min_length=1, max_length=120)
    new_story_id: str | None = Field(
        default=None, min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$"
    )


def compile_approved_timeline(
    draft: StoryDraft, *, require_approval: bool = True
) -> AnimationTimeline:
    """Compile approved actions into actor-scoped pose and scene-position clips.

    Actions for one actor are sequential; different actors can act concurrently.
    A target is an absolute scene-space position in the renderer coordinate system.
    Per-actor position tracks interpolate from the previous position to each action
    target and hold the final position for the rest of the scene.
    """
    if require_approval and draft.approval_status != DraftApprovalStatus.APPROVED:
        raise ValueError("Story draft must be approved before timeline compilation.")

    clips: list[TimelineClip] = []
    events: list[TimelineEvent] = []
    actor_positions: dict[str, Vec2] = {}
    actor_facings: dict[str, float] = {}
    held_props: dict[str, tuple[str, str]] = {}
    pending_throws: list[tuple[str, float, Vec2, Vec2]] = []
    cursor = 0.0
    for scene in draft.scenes:
        events.append(
            TimelineEvent(
                id=f"scene_{scene.scene_id}_start",
                time_seconds=cursor,
                name="scene.started",
                payload={"scene_id": scene.scene_id, "title": scene.title},
            )
        )
        actor_offsets: dict[str, float] = {}
        for actor_id, position in scene.starting_positions.items():
            actor_positions[actor_id] = position
        for actor_id, facing in scene.starting_facings.items():
            actor_facings[actor_id] = -1.0 if facing == "left" else 1.0
        position_keys: dict[str, dict[float, Vec2]] = {
            actor_id: {0.0: actor_positions[actor_id]}
            for actor_id in scene.character_ids
            if actor_id in actor_positions
        }
        facing_keys: dict[str, dict[float, float]] = {
            actor_id: {0.0: actor_facings.get(actor_id, 1.0)}
            for actor_id in scene.character_ids
            if actor_id in actor_facings or actor_id in position_keys
        }
        for index, action in enumerate(scene.actions, start=1):
            actor_offset = max(
                actor_offsets.get(action.actor_id, 0.0), action.start_seconds
            )
            if actor_offset + action.duration_seconds > scene.duration_seconds:
                raise ValueError(
                    f"Scene '{scene.scene_id}' actions exceed the available "
                    f"duration for actor '{action.actor_id}'."
                )

            action_start = cursor + actor_offset
            motion_clip = build_motion_clip(
                action.motion,
                duration_seconds=action.duration_seconds,
            )
            scoped_tracks = [
                track.model_copy(
                    update={"channel": f"actor.{action.actor_id}.{track.channel}"}
                )
                for track in motion_clip.tracks
            ]
            motion_clip = motion_clip.model_copy(update={"tracks": scoped_tracks})
            clips.append(
                TimelineClip(
                    id=f"clip_{scene.scene_id}_{index}",
                    clip=motion_clip,
                    start_seconds=action_start,
                )
            )
            events.append(
                TimelineEvent(
                    id=f"action_{scene.scene_id}_{index}",
                    time_seconds=action_start,
                    name="character.action",
                    payload={
                        "scene_id": scene.scene_id,
                        "actor_id": action.actor_id,
                        "motion": action.motion,
                        "duration_seconds": action.duration_seconds,
                        "prop_id": action.prop_id or "",
                        "prop_action": action.prop_action or "",
                        "prop_socket_id": action.prop_socket_id,
                    },
                )
            )

            if action.target_actor_id is not None:
                target_actor_id = action.target_actor_id
                actor_position = actor_positions[action.actor_id]
                target_position = actor_positions[target_actor_id]
                delta_x = target_position.x - actor_position.x
                direction = 1.0 if delta_x >= 0 else -1.0
                approach_x = (
                    target_position.x - direction * action.approach_distance
                    if abs(delta_x) > action.approach_distance
                    else actor_position.x
                )
                approach_position = Vec2(x=approach_x, y=target_position.y)
                end_offset = actor_offset + action.duration_seconds
                actor_keys = position_keys.setdefault(
                    action.actor_id, {0.0: actor_position}
                )
                actor_keys[actor_offset] = actor_position
                actor_keys[end_offset] = approach_position
                actor_positions[action.actor_id] = approach_position

                previous_actor_facing = actor_facings.get(
                    action.actor_id, 1.0
                )
                previous_target_facing = actor_facings.get(target_actor_id, 1.0)
                actor_direction_keys = facing_keys.setdefault(
                    action.actor_id, {0.0: previous_actor_facing}
                )
                target_direction_keys = facing_keys.setdefault(
                    target_actor_id, {0.0: previous_target_facing}
                )
                if actor_offset > 0:
                    turn_time = actor_offset - min(1e-6, actor_offset / 2)
                    actor_direction_keys[turn_time] = previous_actor_facing
                    target_direction_keys[turn_time] = previous_target_facing
                actor_direction_keys[actor_offset] = direction
                actor_direction_keys[end_offset] = direction
                target_direction_keys[actor_offset] = -direction
                target_direction_keys[end_offset] = -direction
                actor_facings[action.actor_id] = direction
                actor_facings[target_actor_id] = -direction

                events.append(
                    TimelineEvent(
                        id=f"interaction_{scene.scene_id}_{index}",
                        time_seconds=action_start,
                        name="character.interaction",
                        payload={
                            "scene_id": scene.scene_id,
                            "actor_id": action.actor_id,
                            "target_actor_id": target_actor_id,
                            "approach_distance": action.approach_distance,
                            "approach_x": approach_position.x,
                            "approach_y": approach_position.y,
                            "reaction_motion": action.target_reaction or "",
                        },
                    )
                )
                if action.target_reaction is not None:
                    reaction_clip = build_motion_clip(
                        action.target_reaction,
                        duration_seconds=action.duration_seconds,
                    )
                    reaction_tracks = [
                        track.model_copy(
                            update={
                                "channel": (
                                    f"actor.{target_actor_id}.{track.channel}"
                                )
                            }
                        )
                        for track in reaction_clip.tracks
                    ]
                    clips.append(
                        TimelineClip(
                            id=f"reaction_{scene.scene_id}_{index}",
                            clip=reaction_clip.model_copy(
                                update={"tracks": reaction_tracks}
                            ),
                            start_seconds=action_start,
                        )
                    )
                    events.append(
                        TimelineEvent(
                            id=f"reaction_{scene.scene_id}_{index}",
                            time_seconds=action_start,
                            name="character.reaction",
                            payload={
                                "scene_id": scene.scene_id,
                                "actor_id": target_actor_id,
                                "initiator_id": action.actor_id,
                                "motion": action.target_reaction,
                            },
                        )
                    )

            if action.reach_target is not None:
                reach_id = f"director_{action.prop_socket_id}"
                clips.append(
                    TimelineClip(
                        id=f"reach_{scene.scene_id}_{index}",
                        clip=MotionClip(
                            id=f"reach_{scene.scene_id}_{index}",
                            duration_seconds=action.duration_seconds,
                            tracks=[
                                AnimationTrack(
                                    channel=f"actor.{action.actor_id}.ik.{reach_id}.{axis}",
                                    keyframes=[
                                        MotionKeyframe(time_seconds=0, value=0.0),
                                        MotionKeyframe(
                                            time_seconds=action.duration_seconds,
                                            value=getattr(action.reach_target, axis),
                                        ),
                                    ],
                                )
                                for axis in ("x", "y")
                            ],
                        ),
                        start_seconds=action_start,
                    )
                )

            if action.handover_reach_target is not None:
                assert action.target_actor_id is not None
                reach_id = f"director_{action.handover_socket_id}"
                clips.append(
                    TimelineClip(
                        id=f"handover_reach_{scene.scene_id}_{index}",
                        clip=MotionClip(
                            id=f"handover_reach_{scene.scene_id}_{index}",
                            duration_seconds=action.duration_seconds,
                            tracks=[
                                AnimationTrack(
                                    channel=(
                                        f"actor.{action.target_actor_id}.ik."
                                        f"{reach_id}.{axis}"
                                    ),
                                    keyframes=[
                                        MotionKeyframe(time_seconds=0, value=0.0),
                                        MotionKeyframe(
                                            time_seconds=action.duration_seconds,
                                            value=getattr(
                                                action.handover_reach_target, axis
                                            ),
                                        ),
                                    ],
                                )
                                for axis in ("x", "y")
                            ],
                        ),
                        start_seconds=action_start,
                    )
                )

            if action.prop_action is not None:
                assert action.prop_id is not None
                prop_event_name = (
                    "prop.picked_up"
                    if action.prop_action == "pickup"
                    else "prop.released"
                    if action.prop_action == "release"
                    else "prop.thrown"
                    if action.prop_action == "throw"
                    else "prop.handed_over"
                )
                prop_event_time = (
                    action_start + action.duration_seconds
                    if action.prop_action == "pickup" and action.reach_target is not None
                    else action_start
                    if action.prop_action == "pickup"
                    else action_start + action.duration_seconds
                )
                events.append(
                    TimelineEvent(
                        id=f"prop_{scene.scene_id}_{index}",
                        time_seconds=prop_event_time,
                        name=prop_event_name,
                        payload={
                            "scene_id": scene.scene_id,
                            "actor_id": action.prop_actor_id or action.actor_id,
                            "prop_id": action.prop_id,
                            "socket_id": action.prop_socket_id,
                            "to_actor_id": action.target_actor_id or "",
                            "to_socket_id": action.handover_socket_id,
                            "to_grip_pose_id": action.handover_grip_pose_id or "",
                            "grip_pose_id": action.prop_grip_pose_id or "",
                            "pickup_start_time": (
                                action_start
                                if action.prop_action == "pickup"
                                and action.reach_target is not None
                                else 0.0
                            ),
                            "pickup_duration": (
                                action.duration_seconds
                                if action.prop_action == "pickup"
                                and action.reach_target is not None
                                else 0.0
                            ),
                            "socket_origin": action.target is None,
                            "velocity_x": action.throw_velocity.x,
                            "velocity_y": action.throw_velocity.y,
                        },
                    )
                )

            if action.prop_action == "throw":
                start_position = action.target or actor_positions.get(
                    action.actor_id, Vec2()
                )
                pending_throws.append(
                    (
                        action.prop_id,
                        action_start + action.duration_seconds,
                        start_position,
                        action.throw_velocity,
                    )
                )
            if action.target is not None:
                current = actor_positions.setdefault(action.actor_id, Vec2())
                keys = position_keys.setdefault(action.actor_id, {0.0: current})
                keys[actor_offset] = current
                end_offset = actor_offset + action.duration_seconds
                keys[end_offset] = action.target
                actor_positions[action.actor_id] = action.target

                previous_facing = actor_facings.setdefault(action.actor_id, 1.0)
                facing = previous_facing
                if action.target.x < current.x:
                    facing = -1.0
                elif action.target.x > current.x:
                    facing = 1.0
                direction_keys = facing_keys.setdefault(
                    action.actor_id, {0.0: facing}
                )
                if actor_offset > 0:
                    turn_time = actor_offset - min(1e-6, actor_offset / 2)
                    direction_keys[turn_time] = previous_facing
                direction_keys[actor_offset] = facing
                direction_keys[end_offset] = facing
                actor_facings[action.actor_id] = facing
            actor_offsets[action.actor_id] = actor_offset + action.duration_seconds

        path_actor_ids = set(position_keys) | set(facing_keys)
        for actor_id in sorted(path_actor_ids):
            position_tracks = []
            keys = position_keys.get(actor_id)
            if keys is not None:
                keys[float(scene.duration_seconds)] = actor_positions[actor_id]
                position_tracks.extend(
                    AnimationTrack(
                        channel=f"actor.{actor_id}.position.{axis}",
                        keyframes=[
                            MotionKeyframe(
                                time_seconds=time, value=getattr(point, axis)
                            )
                            for time, point in sorted(keys.items())
                        ],
                    )
                    for axis in ("x", "y")
                )
            direction_keys = facing_keys.get(actor_id)
            if direction_keys is not None:
                direction_keys[float(scene.duration_seconds)] = actor_facings.get(
                    actor_id, 1.0
                )
                position_tracks.append(
                    AnimationTrack(
                        channel=f"actor.{actor_id}.facing",
                        keyframes=[
                            MotionKeyframe(time_seconds=time, value=value)
                            for time, value in sorted(direction_keys.items())
                        ],
                    )
                )
            if position_tracks:
                position_clip = MotionClip(
                    id=f"path_{scene.scene_id}_{actor_id}",
                    duration_seconds=scene.duration_seconds,
                    tracks=position_tracks,
                )
                clips.append(
                    TimelineClip(
                        id=f"path_{scene.scene_id}_{actor_id}",
                        clip=position_clip,
                        start_seconds=cursor,
                    )
                )
        cursor += scene.duration_seconds

    for event in sorted(
        (item for item in events if item.name.startswith("prop.")),
        key=lambda item: (
            item.time_seconds,
            0 if item.name == "prop.picked_up" else 1,
        ),
    ):
        actor_id = str(event.payload["actor_id"])
        prop_id = str(event.payload["prop_id"])
        socket_id = str(event.payload["socket_id"])
        held_by = held_props.get(prop_id)
        if event.name == "prop.picked_up":
            if held_by is not None:
                raise ValueError(
                    f"Prop '{prop_id}' is already held by actor '{held_by[0]}'."
                )
            held_props[prop_id] = (actor_id, socket_id)
        elif event.name == "prop.released" and held_by is not None:
            # Provider-authored actions can name the wrong actor for a release.
            # The replayed holder and pickup socket are authoritative.
            actor_id = held_by[0]
            socket_id = held_by[1]
            event.payload["actor_id"] = actor_id
            event.payload["socket_id"] = socket_id
        elif held_by is None or held_by[0] != actor_id:
            raise ValueError(
                f"Actor '{actor_id}' cannot {event.name.removeprefix('prop.')} "
                f"prop '{prop_id}' because they do not hold it."
            )
        elif held_by[1] != socket_id:
            raise ValueError(
                f"Prop '{prop_id}' must be released from its pickup socket "
                f"'{held_by[1]}'."
            )
        elif event.name == "prop.handed_over":
            recipient_id = str(event.payload["to_actor_id"])
            recipient_socket = str(event.payload["to_socket_id"])
            if not recipient_id or recipient_id == actor_id:
                raise ValueError("Prop handover requires a different recipient actor.")
            held_props[prop_id] = (recipient_id, recipient_socket)
        else:
            held_props.pop(prop_id)

    for prop_id, release_time, start_position, velocity in pending_throws:
        flight_duration = min(1.2, cursor - release_time)
        if flight_duration <= 0:
            continue
        gravity = 520.0
        flight_clip = MotionClip(
            id=f"throw_{prop_id}_{len(clips)}",
            duration_seconds=cursor - release_time,
            tracks=[
                AnimationTrack(
                    channel=f"prop.{prop_id}.position.x",
                    keyframes=[
                        MotionKeyframe(time_seconds=0, value=start_position.x),
                        MotionKeyframe(
                            time_seconds=flight_duration,
                            value=start_position.x + velocity.x * flight_duration,
                        ),
                    ],
                ),
                AnimationTrack(
                    channel=f"prop.{prop_id}.position.y",
                    keyframes=[
                        MotionKeyframe(time_seconds=0, value=start_position.y),
                        MotionKeyframe(
                            time_seconds=flight_duration,
                            value=(
                                start_position.y
                                + velocity.y * flight_duration
                                + 0.5 * gravity * flight_duration**2
                            ),
                        ),
                    ],
                ),
                AnimationTrack(
                    channel=f"prop.{prop_id}.angle",
                    keyframes=[
                        MotionKeyframe(time_seconds=0, value=0),
                        MotionKeyframe(
                            time_seconds=flight_duration,
                            value=velocity.x * flight_duration * 0.8,
                        ),
                    ],
                ),
            ],
        )
        clips.append(TimelineClip(id=flight_clip.id, clip=flight_clip, start_seconds=release_time))
    return AnimationTimeline(
        id=f"{draft.story_id}_timeline",
        duration_seconds=cursor,
        clips=clips,
        events=events,
    )
