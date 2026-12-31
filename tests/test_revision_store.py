from __future__ import annotations

import pytest

from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.revision_store import (
    RevisionPlanNotFound,
    RevisionPlanStore,
)


def _project(database):
    brief = StoryBrief(
        story_id="revision-project",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="revision-project",
        title="The Lantern Path",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)


def _plan():
    return {
        "summary": "Adjust the opening scene lighting.",
        "operations": [
            {
                "id": "adjust_lighting",
                "kind": "scene.environment",
                "target_ids": ["opening"],
                "instruction": "Add warm lantern light.",
                "rationale": "Requested atmosphere.",
                "dependencies": [],
            }
        ],
        "preserve": ["Existing cast and dialogue"],
        "questions": [],
        "requires_clarification": False,
    }


def _context_versions():
    return {
        "project": 1,
        "scene_compositions": 0,
        "animation_timeline": 0,
        "dialogue_track": 0,
        "production_audio_mix": 0,
        "world": 0,
    }


def _create_plan(store):
    return store.create(
        "revision-project",
        prompt="Make the forest entrance warmer.",
        project_version=1,
        context_versions=_context_versions(),
        plan=_plan(),
    )


def test_revision_plan_store_persists_and_lists_review_only_plan(tmp_path):
    database = tmp_path / "revision.sqlite3"
    _project(database)
    store = RevisionPlanStore(database)

    created = _create_plan(store)

    assert created["status"] == "pending_review"
    assert created["applied"] is False
    assert store.get("revision-project", created["revision_id"]) == created
    assert store.list("revision-project") == [created]


def test_revision_plan_store_rejects_stale_project_version(tmp_path):
    database = tmp_path / "revision.sqlite3"
    _project(database)
    store = RevisionPlanStore(database)

    with pytest.raises(ValueError, match="Project changed"):
        store.create(
            "revision-project",
            prompt="Make the forest entrance warmer.",
            project_version=2,
            context_versions={"project": 2},
            plan=_plan(),
        )


def test_revision_plan_store_scopes_lookup_to_story(tmp_path):
    database = tmp_path / "revision.sqlite3"
    _project(database)
    store = RevisionPlanStore(database)
    created = _create_plan(store)

    with pytest.raises(RevisionPlanNotFound):
        store.get("another-story", created["revision_id"])


def test_revision_plan_approval_is_durable_and_idempotent(tmp_path):
    database = tmp_path / "revision.sqlite3"
    _project(database)
    store = RevisionPlanStore(database)
    created = _create_plan(store)

    approved = store.approve(
        "revision-project",
        created["revision_id"],
        expected_project_version=1,
        context_versions=_context_versions(),
    )

    assert approved["status"] == "approved"
    assert approved["approved_at"]
    assert approved["approval_context_versions"] == _context_versions()
    assert approved["applied"] is False
    assert store.get("revision-project", created["revision_id"]) == approved
    assert store.approve(
        "revision-project",
        created["revision_id"],
        expected_project_version=1,
        context_versions=_context_versions(),
    ) == approved


def test_revision_plan_approval_rejects_stale_artifact_versions(tmp_path):
    database = tmp_path / "revision.sqlite3"
    _project(database)
    store = RevisionPlanStore(database)
    created = _create_plan(store)
    changed_versions = {**_context_versions(), "world": 1}

    with pytest.raises(ValueError, match="artifacts changed"):
        store.approve(
            "revision-project",
            created["revision_id"],
            expected_project_version=1,
            context_versions=changed_versions,
        )

    assert store.get("revision-project", created["revision_id"])["status"] == "pending_review"
