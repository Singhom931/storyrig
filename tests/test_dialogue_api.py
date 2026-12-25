from fastapi.testclient import TestClient

from storyrig.api.app import app


def project_payload():
    return {
        "brief": {
            "story_id": "dialogue-api-story",
            "title": "The Dialogue API Story",
            "premise": "A courier carries a fading lantern through a storm.",
            "genre": "fantasy",
            "tone": "hopeful",
            "desired_scene_count": 1,
            "cast_ids": ["courier"],
            "location_ids": ["village"],
        },
        "draft": {
            "story_id": "dialogue-api-story",
            "title": "The Dialogue API Story",
            "scenes": [
                {
                    "scene_id": "opening",
                    "title": "Opening",
                    "summary": "A courier receives a lantern.",
                    "dramatic_purpose": "Introduce the mission.",
                    "duration_seconds": 20,
                    "character_ids": ["courier"],
                    "location_id": "village",
                }
            ],
        },
    }


def track_payload(text="The lantern is fading."):
    return {
        "track": {
            "id": "main-dialogue",
            "duration_seconds": 20,
            "cues": [
                {
                    "id": "line-1",
                    "speaker_id": "courier",
                    "text": text,
                    "start_seconds": 1,
                    "end_seconds": 3,
                    "voice_id": "courier-neutral",
                }
            ],
        }
    }


def test_dialogue_api_saves_reads_lists_and_restores_revisions(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    with TestClient(app) as client:
        created = client.post("/api/v1/director/projects", json=project_payload())
        assert created.status_code == 201

        empty = client.get("/api/v1/director/projects/dialogue-api-story/dialogue")
        assert empty.status_code == 200
        assert empty.json()["version"] == 0
        assert empty.json()["track"] is None

        first = client.put(
            "/api/v1/director/projects/dialogue-api-story/dialogue",
            json={**track_payload(), "expected_version": 0, "updated_by": "writer"},
        )
        assert first.status_code == 200
        assert first.json()["version"] == 1

        second = client.put(
            "/api/v1/director/projects/dialogue-api-story/dialogue",
            json={
                **track_payload("We must hurry."),
                "expected_version": 1,
                "updated_by": "writer",
            },
        )
        assert second.status_code == 200
        assert second.json()["version"] == 2

        stale = client.put(
            "/api/v1/director/projects/dialogue-api-story/dialogue",
            json={**track_payload(), "expected_version": 1, "updated_by": "writer"},
        )
        assert stale.status_code == 409

        revisions = client.get(
            "/api/v1/director/projects/dialogue-api-story/dialogue/revisions"
        )
        assert [item["version"] for item in revisions.json()["revisions"]] == [2, 1]

        restored = client.post(
            "/api/v1/director/projects/dialogue-api-story/dialogue/restore",
            json={
                "source_version": 1,
                "expected_version": 2,
                "restored_by": "editor",
            },
        )
        assert restored.status_code == 200
        assert restored.json()["version"] == 3
        assert restored.json()["track"]["cues"][0]["text"] == "The lantern is fading."


def test_dialogue_api_rejects_missing_projects_and_invalid_tracks(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    with TestClient(app) as client:
        missing = client.get("/api/v1/director/projects/missing/dialogue")
        assert missing.status_code == 404

        created = client.post("/api/v1/director/projects", json=project_payload())
        assert created.status_code == 201
        invalid = client.put(
            "/api/v1/director/projects/dialogue-api-story/dialogue",
            json={
                **track_payload(),
                "expected_version": 0,
                "updated_by": "writer",
                "track": {
                    "id": "main-dialogue",
                    "duration_seconds": 2,
                    "cues": [
                        {
                            "id": "line-1",
                            "speaker_id": "courier",
                            "text": "Too long.",
                            "start_seconds": 1,
                            "end_seconds": 3,
                        }
                    ],
                },
            },
        )
        assert invalid.status_code == 422
