from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.animation.timeline import AnimationTimeline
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


def compile_production_manifest(draft: StoryDraft) -> ProductionManifest:
    """Compile an approved draft into ordered scene metadata and one global timeline.

    Scene start times are cumulative, so the manifest can drive a future multi-scene
    renderer without re-deriving offsets or trusting client-provided timing.
    """
    if draft.approval_status != DraftApprovalStatus.APPROVED:
        raise ValueError("Story draft must be approved before production compilation.")

    plans = compile_approved_scenes(draft)
    timeline = compile_approved_timeline(draft)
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
