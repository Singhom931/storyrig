from __future__ import annotations

import re
from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.core.director import DirectorSceneDraft, DraftApprovalStatus, StoryBrief, StoryDraft
from storyrig.core.models import SceneAction


class StoryTextParseRequest(BaseModel):
    """Bounded raw-story input for the deterministic first-pass director."""

    model_config = ConfigDict(extra="forbid")

    story_text: str = Field(min_length=20, max_length=12000)
    story_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    genre: str = Field(min_length=1, max_length=60)
    tone: str = Field(min_length=1, max_length=60)
    target_duration_seconds: int = Field(ge=5, le=3600, default=120)
    desired_scene_count: int = Field(ge=1, le=12, default=3)
    cast_ids: list[str] = Field(min_length=1, max_length=20)
    location_ids: list[str] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def validate_input(self) -> StoryTextParseRequest:
        if len(self.cast_ids) != len(set(self.cast_ids)):
            raise ValueError("Cast IDs must be unique.")
        if len(self.location_ids) != len(set(self.location_ids)):
            raise ValueError("Location IDs must be unique.")
        if self.target_duration_seconds < self.desired_scene_count:
            raise ValueError("Target duration must allow at least one second per scene.")
        if len(self.story_text.split()) < self.desired_scene_count:
            raise ValueError("Story text needs at least one word per requested scene.")
        return self


def _split_story(text: str, count: int) -> list[str]:
    """Split into contiguous beats, preferring sentence boundaries."""
    sentences = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
        if part.strip()
    ]
    if len(sentences) >= count:
        return [
            " ".join(
                sentences[
                    round(index * len(sentences) / count):
                    round((index + 1) * len(sentences) / count)
                ]
            )
            for index in range(count)
        ]

    words = text.split()
    return [
        " ".join(words[round(index * len(words) / count):round((index + 1) * len(words) / count)])
        for index in range(count)
    ]


def _mentioned_ids(text: str, candidates: Sequence[str]) -> list[str]:
    normalized = f" {re.sub(r'[^a-z0-9]+', ' ', text.lower())} "
    return [
        item for item in candidates
        if f" {re.sub(r'[^a-z0-9]+', ' ', item.lower()).strip()} " in normalized
    ]


def _infer_motion(text: str) -> str:
    """Map explicit action words to the small, supported motion vocabulary."""
    lower = text.lower()
    patterns = (
        ("jump", r"\\b(jump|jumps|jumped|leap|leaps|leapt)\\b"),
        ("run", r"\\b(run|runs|ran|running|sprint|sprints|sprinted)\\b"),
        ("walk", r"\\b(walk|walks|walked|walking|approach|approaches)\\b"),
        ("wave", r"\\b(wave|waves|waved|waving|greet|greets)\\b"),
        ("point", r"\\b(point|points|pointed|pointing)\\b"),
        ("punch", r"\\b(punch|punches|punched|strike|strikes|struck)\\b"),
        ("kick", r"\\b(kick|kicks|kicked)\\b"),
        ("fall", r"\\b(fall|falls|fell|fallen|collapse|collapses)\\b"),
        ("talk", r"\\b(say|says|said|speak|speaks|spoke|talk|talks|asked|asks)\\b"),
    )
    for motion, pattern in patterns:
        if re.search(pattern, lower):
            return motion
    return "idle"


def _dramatic_purpose(text: str, index: int, count: int) -> str:
    lower = text.lower()
    if any(word in lower for word in ("but ", "however", "suddenly", "until ", "despite")):
        return "Introduce a complication that changes the characters' immediate plan."
    if any(word in lower for word in ("decide", "chooses", "promises", "must ", "sets out")):
        return "Establish a decision, goal, or commitment that drives the story forward."
    if any(word in lower for word in ("discover", "reveals", "learns", "realizes", "finds")):
        return "Reveal information that changes the audience's understanding of the situation."
    if index == 0:
        return "Establish the situation, characters, and story direction."
    if index == count - 1:
        return "Deliver the closing beat and show the immediate result of the journey."
    return "Advance the central action and connect this beat to the next scene."


def parse_story_text(
    request: StoryTextParseRequest,
) -> tuple[StoryBrief, StoryDraft, list[str]]:
    """Create a deterministic first-pass outline; no model or external service is called."""
    text = " ".join(request.story_text.split())
    segments = _split_story(text, request.desired_scene_count)
    brief = StoryBrief(
        story_id=request.story_id,
        title=request.title,
        premise=text[:4000],
        genre=request.genre,
        tone=request.tone,
        target_duration_seconds=request.target_duration_seconds,
        desired_scene_count=request.desired_scene_count,
        cast_ids=request.cast_ids,
        location_ids=request.location_ids,
    )
    base_duration, remainder = divmod(
        request.target_duration_seconds, request.desired_scene_count
    )
    scenes: list[DirectorSceneDraft] = []
    notes = [
        "This is a deterministic first-pass outline, not semantic AI story understanding.",
        (
            "Review scene boundaries, character presence, locations, and dramatic "
            "purposes before approval."
        ),
    ]
    for index, segment in enumerate(segments):
        scene_characters = _mentioned_ids(segment, request.cast_ids)
        if not scene_characters:
            scene_characters = [request.cast_ids[0]]
        scene_locations = _mentioned_ids(segment, request.location_ids)
        location_id = (
            scene_locations[0]
            if scene_locations
            else request.location_ids[index % len(request.location_ids)]
            if request.location_ids
            else None
        )
        title_words = segment.split()[:8]
        scene_title = " ".join(title_words).rstrip(".,:;!?")
        scenes.append(
            DirectorSceneDraft(
                scene_id=f"scene_{index + 1:02d}",
                title=scene_title[:160] or f"Scene {index + 1}",
                summary=segment[:1200],
                dramatic_purpose=_dramatic_purpose(segment, index, len(segments)),
                duration_seconds=base_duration + (1 if index < remainder else 0),
                character_ids=scene_characters,
                location_id=location_id,
                actions=[
                    SceneAction(
                        actor_id=character_id,
                        motion=_infer_motion(segment),
                        duration_seconds=min(2.0, base_duration + (1 if index < remainder else 0)),
                    )
                    for character_id in scene_characters
                ],
            )
        )
    draft = StoryDraft(
        story_id=request.story_id,
        title=request.title,
        scenes=scenes,
        approval_status=DraftApprovalStatus.PENDING_APPROVAL,
    )
    if any(_mentioned_ids(segment, request.cast_ids) == [] for segment in segments):
        notes.append(
            "Some scenes had no explicit cast-ID mention; the first cast member "
            "was used as a placeholder."
        )
    if request.location_ids and any(
        not _mentioned_ids(segment, request.location_ids) for segment in segments
    ):
        notes.append(
            "Some scene locations were assigned in supplied location order because "
            "no location ID was mentioned."
        )
    return brief, draft, notes
