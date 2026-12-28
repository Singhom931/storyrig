from __future__ import annotations

import pytest
from pydantic import ValidationError

from storyrig.core.director import (
    DirectorSceneDraft,
    StoryDraft,
    approve_story_draft,
)
from storyrig.core.production import (
    ProductionManifest,
    compile_production_manifest,
    extract_production_scene_timeline,
)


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


def test_production_manifest_can_compile_pending_draft_for_automatic_render():
    draft = approved_draft().model_copy(
        update={"approval_status": "pending_approval"}
    )

    manifest = compile_production_manifest(draft, require_approval=False)

    assert manifest.story_id == draft.story_id
    assert manifest.scenes
    assert manifest.timeline.duration_seconds == manifest.duration_seconds


def test_production_manifest_rejects_gaps_between_scenes():
    manifest = compile_production_manifest(approved_draft())
    payload = manifest.model_dump(mode="json")
    payload["scenes"][1]["start_seconds"] = 12

    with pytest.raises(ValidationError, match="start times must be contiguous"):
        ProductionManifest.model_validate(payload)


def test_production_manifest_rejects_inconsistent_total_duration():
    manifest = compile_production_manifest(approved_draft())
    payload = manifest.model_dump(mode="json")
    payload["duration_seconds"] = 26

    with pytest.raises(ValidationError, match="sum of scene durations"):
        ProductionManifest.model_validate(payload)


def test_production_manifest_rejects_duplicate_scene_ids():
    manifest = compile_production_manifest(approved_draft())
    payload = manifest.model_dump(mode="json")
    payload["scenes"][1]["scene_id"] = payload["scenes"][0]["scene_id"]

    with pytest.raises(ValidationError, match="scene IDs must be unique"):
        ProductionManifest.model_validate(payload)



def test_scene_timeline_is_rebased_and_contains_only_scene_events():
    manifest = compile_production_manifest(approved_draft())
    timeline_payload = manifest.timeline.model_dump(mode="json")
    timeline_payload["events"].append(
        {
            "id": "arrival_marker",
            "time_seconds": 10,
            "name": "scene.arrival",
            "payload": {"scene_id": "arrival"},
        }
    )
    manifest = manifest.model_copy(
        update={
            "timeline": type(manifest.timeline).model_validate(timeline_payload)
        }
    )

    departure = extract_production_scene_timeline(manifest, "departure")
    arrival = extract_production_scene_timeline(manifest, "arrival")

    assert departure.duration_seconds == 10
    assert arrival.duration_seconds == 15
    assert all(event.id != "arrival_marker" for event in departure.events)
    assert any(
        event.id == "arrival_marker" and event.time_seconds == 0
        for event in arrival.events
    )
    assert all(
        clip.start_seconds >= 0 and clip.end_seconds <= departure.duration_seconds
        for clip in departure.clips
    )
    assert all(
        clip.start_seconds >= 0 and clip.end_seconds <= arrival.duration_seconds
        for clip in arrival.clips
    )


def test_scene_timeline_rejects_unknown_scene():
    manifest = compile_production_manifest(approved_draft())

    with pytest.raises(ValueError, match="Unknown production scene"):
        extract_production_scene_timeline(manifest, "missing")
