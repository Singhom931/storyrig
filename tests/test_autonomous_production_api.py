from __future__ import annotations

import json

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.scene_compositions import SceneCompositionStore


class FakeDirectorProvider:
    def generate_structured(
        self, *, system_prompt, user_prompt, output_schema, schema_name
    ):
        if schema_name == "director_production_plan":
            prompt = json.loads(user_prompt)["creative_prompt"]
            return {
                "title": "The Lantern Fox",
                "source_prompt": prompt,
                "asset_policies": {
                    "scenes": "mixed",
                    "characters": "mixed",
                    "props": "mixed",
                    "objects": "mixed",
                },
                "tasks": [
                    {
                        "id": "story",
                        "kind": "story.generate",
                        "input": {
                            "prompt": prompt,
                            "story_id": "lantern-fox",
                        },
                    },
                    {
                        "id": "scenes",
                        "kind": "scene.compose",
                        "input": {
                            "story_id": {
                                "$task_output": {
                                    "task_id": "story",
                                    "path": "story_id",
                                }
                            }
                        },
                        "dependencies": ["story"],
                    },
                ],
            }
        story_id = next(
            line.split(":", 1)[1].strip()
            for line in user_prompt.splitlines()
            if line.startswith("story_id:")
        )
        return {
            "story_id": story_id,
            "title": "The Lantern Fox",
            "premise": "A fox follows lanterns through a snowy forest.",
            "genre": "fantasy",
            "tone": "hopeful",
            "target_duration_seconds": 8,
            "desired_scene_count": 1,
            "cast_ids": ["fox"],
            "location_ids": ["forest"],
        }

    def generate(self, brief: StoryBrief, *, output_schema):
        return StoryDraft(
            story_id=brief.story_id,
            title=brief.title,
            scenes=[
                DirectorSceneDraft(
                    scene_id="opening",
                    title="The lantern path",
                    summary="A fox discovers lanterns in a snowy forest.",
                    dramatic_purpose="Introduce the fox and its goal.",
                    duration_seconds=8,
                    character_ids=["fox"],
                    location_id="forest",
                )
            ],
        )


def test_autonomous_production_endpoint_runs_story_and_scene_specialists(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/production/director",
            json={
                "prompt": "A fox follows a trail of lanterns through a snowy forest.",
                "workflow_id": "lantern-fox-run",
            },
        )

        assert response.status_code == 201
        payload = response.json()
        assert payload["title"] == "The Lantern Fox"
        assert payload["status"] == "completed"
        assert payload["progress"]["succeeded"] == 2
        assert [task["status"] for task in payload["tasks"]] == [
            "succeeded",
            "succeeded",
        ]

        status = client.get("/api/v1/production/director/lantern-fox-run")
        assert status.status_code == 200
        assert status.json()["status"] == "completed"

    project = DirectorDraftStore(database).get("lantern-fox")
    assert project.status == "pending_approval"
    assert project.draft["title"] == "The Lantern Fox"
    composition = SceneCompositionStore(database).get("lantern-fox")
    assert composition["version"] == 1
    assert list(composition["scene_requests"]) == ["opening"]


def test_autonomous_production_status_returns_404_for_unknown_workflow(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/production/director/missing-workflow")

    assert response.status_code == 404
