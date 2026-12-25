from __future__ import annotations

import pytest

from storyrig.core.director import (
    DirectorSceneDraft,
    StoryDraft,
    approve_story_draft,
)
from storyrig.core.production import compile_production_manifest


def approved_draft() -> StoryDraft:
    draft = StoryDraft(
        story_id="short_demo",
        title="The Long Walk",
        scenes=[
            DirectorSceneDraft(
                scene_id="departure",
                title="Departure",
                summary="The hero leaves home.",
                dramatic_purpose="Establish the journey.",
                duration_seconds=10,
                character_ids=["hero"],
                location_id="village",
            ),
            DirectorSceneDraft(
                scene_id="arrival",
                title="Arrival",
                summary="The hero reaches the destination.",
                dramatic_purpose="Resolve the journey.",
                duration_seconds=15,
                character_ids=["hero", "guide"],
                location_id="ridge",
            ),
        ],
    )
    return approve_story_draft(
        draft, approved_by="test-editor", confirmation=True
    )


def test_production_manifest_uses_cumulative_scene_offsets():
    manifest = compile_production_manifest(approved_draft())

    assert manifest.story_id == "short_demo"
    assert manifest.duration_seconds == 25
    assert manifest.timeline.duration_seconds == 25
    assert [scene.scene_id for scene in manifest.scenes] == [
        "departure",
        "arrival",
    ]
    assert [scene.start_seconds for scene in manifest.scenes] == [0, 10]
    assert [scene.sequence_index for scene in manifest.scenes] == [0, 1]
    assert manifest.scenes[0].character_ids == ("hero",)
    assert manifest.scenes[1].character_ids == ("hero", "guide")
    assert [scene.location_id for scene in manifest.scenes] == [
        "village",
        "ridge",
    ]


def test_production_manifest_rejects_unapproved_draft():
    draft = approved_draft().model_copy(
        update={"approval_status": "pending_approval"}
    )

    with pytest.raises(ValueError, match="must be approved"):
        compile_production_manifest(draft)
