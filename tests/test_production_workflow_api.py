from __future__ import annotations

import time

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore


def _create_pending_project(database):
    brief = StoryBrief(
        story_id="workflow-forest",
        title="The Forest Gate",
        premise="Two travelers cross a forest and discover an ancient stone gate.",
        genre="fantasy",
        tone="hopeful",
        target_duration_seconds=12,
        desired_scene_count=2,
        cast_ids=["hero", "guide"],
        location_ids=["forest", "castle"],
    )
    draft = StoryDraft(
        story_id="workflow-forest",
        title="The Forest Gate",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Forest path",
                summary="The travelers enter a quiet forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=6,
                character_ids=["hero", "guide"],
                location_id="forest",
            ),
            DirectorSceneDraft(
                scene_id="arrival",
                title="Castle gate",
                summary="The travelers reach an ancient stone gate.",
                dramatic_purpose="Reveal the destination.",
                duration_seconds=6,
                character_ids=["hero"],
                location_id="castle",
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")


def test_production_workflow_prepares_scenes_and_waits_for_approval(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]

        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            assert current.status_code == 200
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    assert payload["progress"] == 0.8
    assert payload["stages"][0]["status"] == "completed"
    assert payload["stages"][1]["status"] == "completed"
    assert payload["stages"][2]["status"] == "completed"
    assert payload["stages"][3]["status"] == "waiting"
    assert payload["stages"][4]["status"] == "blocked"
    assert payload["render_job_id"] is None
