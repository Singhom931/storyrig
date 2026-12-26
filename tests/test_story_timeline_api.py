from fastapi.testclient import TestClient

from storyrig.api.app import app


def _project_payload():
    return {
        "brief": {
            "story_id": "story-timeline-api",
            "title": "Story Timeline API",
            "premise": "Two scenes share one continuous story clock.",
            "genre": "drama",
            "tone": "warm",
            "desired_scene_count": 2,
            "cast_ids": ["maya"],
            "location_ids": ["town"],
        },
        "draft": {
            "story_id": "story-timeline-api",
            "title": "Story Timeline API",
            "scenes": [
                {
                    "scene_id": "arrival",
                    "title": "Arrival",
                    "summary": "Maya arrives.",
                    "dramatic_purpose": "Introduce the setting.",
                    "duration_seconds": 5,
                    "character_ids": ["maya"],
                    "location_id": "town",
                    "dialogue": [
                        {
                            "speaker_id": "maya",
                            "text": "I am here.",
                            "start_seconds": 2,
                            "end_seconds": 3,
                        }
                    ],
                },
                {
                    "scene_id": "departure",
                    "title": "Departure",
                    "summary": "Maya leaves.",
                    "dramatic_purpose": "Close the story.",
                    "duration_seconds": 7,
                    "character_ids": ["maya"],
                    "location_id": "town",
                    "dialogue": [
                        {
                            "speaker_id": "maya",
                            "text": "Goodbye.",
                            "start_seconds": 1,
                            "end_seconds": 2,
                        }
                    ],
                },
            ],
        },
    }


def test_story_timeline_api_combines_scene_and_project_dialogue(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    with TestClient(app) as client:
        created = client.post("/api/v1/director/projects", json=_project_payload())
        assert created.status_code == 201

        dialogue = client.put(
            "/api/v1/director/projects/story-timeline-api/dialogue",
            json={
                "track": {
                    "id": "global-dialogue",
                    "duration_seconds": 12,
                    "cues": [
                        {
                            "id": "global-line",
                            "speaker_id": "maya",
                            "text": "One more thing.",
                            "start_seconds": 9,
                            "end_seconds": 10,
                        }
                    ],
                },
                "expected_version": 0,
                "updated_by": "test",
            },
        )
        assert dialogue.status_code == 200

        animation = client.put(
            "/api/v1/director/projects/story-timeline-api/timeline",
            json={
                "timeline": {
                    "id": "global-animation",
                    "duration_seconds": 8,
                    "clips": [],
                    "transitions": [],
                    "events": [],
                },
                "expected_version": 0,
                "updated_by": "test",
            },
        )
        assert animation.status_code == 200

        response = client.get(
            "/api/v1/director/projects/story-timeline-api/story-timeline"
        )
        assert response.status_code == 200
        result = response.json()

    assert result["duration_seconds"] == 12
    assert [(scene["scene_id"], scene["start_seconds"]) for scene in result["scenes"]] == [
        ("arrival", 0),
        ("departure", 5),
    ]
    cues = result["tracks"]["dialogue"]
    assert [(cue["id"], cue["start_seconds"]) for cue in cues] == [
        ("arrival-dialogue-1", 2),
        ("departure-dialogue-1", 6),
        ("global-line", 9),
    ]
    assert result["versions"]["dialogue"] == 1
    assert result["versions"]["production_audio"] == 0
    assert result["preview_timeline"]["id"] == "global-animation"
    assert result["preview_timeline"]["duration_seconds"] == 12


def test_story_timeline_api_returns_not_found_for_unknown_project(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/missing/story-timeline"
        )
    assert response.status_code == 404
