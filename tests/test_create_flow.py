import json
from types import SimpleNamespace

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director_provider import ChatGPTWebDirectorProvider


class FakeChatGPTClient:
    def __init__(self, response_text):
        self.response_text = response_text
        self.calls = []

    def send(self, prompt, *, model, reasoning_effort):
        self.calls.append(
            {"prompt": prompt, "model": model, "reasoning_effort": reasoning_effort}
        )
        return SimpleNamespace(text=self.response_text)


class FakeDirectorProvider:
    def __init__(self):
        self.received_schema = None

    def generate(self, brief, *, output_schema):
        self.received_schema = output_schema
        return {
            "schema_version": 1,
            "story_id": brief.story_id,
            "title": brief.title,
            "approval_status": "approved",
            "scenes": [
                {
                    "scene_id": "opening",
                    "title": "The First Signal",
                    "summary": "The hero discovers a signal above the old tower.",
                    "dramatic_purpose": "Introduce the mystery and the hero's goal.",
                    "duration_seconds": 30,
                    "character_ids": ["hero"],
                    "location_id": "old_tower",
                    "actions": [
                        {
                            "actor_id": "hero",
                            "motion": "point",
                            "description": "Slowly raise one hand and trace the constellation.",
                            "duration_seconds": 2,
                            "target": None,
                            "prop_id": None,
                            "prop_action": None,
                            "reach_target": None,
                            "prop_grip_pose_id": None,
                            "prop_socket_id": "right_hand",
                            "throw_velocity": {"x": 260, "y": -240},
                        }
                    ],
                }
            ],
        }


def test_create_video_generation_runs_brief_director_and_persistence_flow(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    brief_payload = {
        "story_id": "temporary_story",
        "title": "The First Signal",
        "premise": "A young explorer discovers a constellation that remembers lost worlds.",
        "genre": "fantasy mystery",
        "tone": "hopeful",
        "target_duration_seconds": 60,
        "desired_scene_count": 1,
        "cast_ids": ["hero"],
        "location_ids": ["old_tower"],
    }
    chatgpt = ChatGPTWebDirectorProvider.__new__(ChatGPTWebDirectorProvider)
    chatgpt.client = FakeChatGPTClient(json.dumps(brief_payload))
    chatgpt.model = "gpt-6"
    chatgpt.reasoning_effort = "high"
    director = FakeDirectorProvider()

    monkeypatch.setattr(
        "storyrig.api.ai.create_director_provider_from_env", lambda: chatgpt
    )
    monkeypatch.setattr(
        "storyrig.api.routes.create_director_provider_from_env", lambda: director
    )
    client = TestClient(app)

    workspace = client.get("/create")
    assert workspace.status_code == 200
    assert "/api/v1/ai/generate" in workspace.text
    assert "/api/v1/director/drafts/generate" in workspace.text

    brief_response = client.post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Create a fantasy story about a constellation.",
            "response_format": "json",
            "output_schema": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "story_id": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
                    "title": {"type": "string", "minLength": 1, "maxLength": 160},
                    "premise": {"type": "string", "minLength": 20, "maxLength": 4000},
                    "genre": {"type": "string", "minLength": 1, "maxLength": 60},
                    "tone": {"type": "string", "minLength": 1, "maxLength": 60},
                    "target_duration_seconds": {"type": "integer", "minimum": 5, "maximum": 3600},
                    "desired_scene_count": {"type": "integer", "minimum": 1, "maximum": 12},
                    "cast_ids": {
                        "type": "array",
                        "minItems": 1,
                        "maxItems": 20,
                        "uniqueItems": True,
                        "items": {"type": "string", "minLength": 1, "pattern": "^[a-zA-Z0-9_-]+$"},
                    },
                    "location_ids": {
                        "type": "array",
                        "minItems": 1,
                        "maxItems": 30,
                        "uniqueItems": True,
                        "items": {
                            "type": "string",
                            "minLength": 1,
                            "pattern": "^[a-zA-Z0-9_-]+$",
                        },
                    },
                },
                "required": [
                    "story_id", "title", "premise", "genre", "tone",
                    "target_duration_seconds", "desired_scene_count",
                    "cast_ids", "location_ids",
                ],
            },
        },
    )
    assert brief_response.status_code == 200
    assert brief_response.json()["output"] == brief_payload

    brief = brief_response.json()["output"]
    brief["story_id"] = "story_create_flow_test"
    draft_response = client.post("/api/v1/director/drafts/generate", json=brief)

    assert draft_response.status_code == 200, draft_response.text
    result = draft_response.json()
    assert result["approval_required"] is True
    assert result["draft"]["approval_status"] == "pending_approval"
    assert result["draft"]["scenes"][0]["actions"][0]["motion"] == "point"
    assert (
        result["draft"]["scenes"][0]["actions"][0]["description"]
        == "Slowly raise one hand and trace the constellation."
    )
    assert result["project"]["version"] == 1

    stored = client.get("/api/v1/director/projects/story_create_flow_test")
    assert stored.status_code == 200
    assert stored.json()["project"]["draft"]["approval_status"] == "pending_approval"
    assert director.received_schema is not None


def test_create_director_rejects_natural_language_in_motion_without_saving(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))

    class InvalidMotionProvider:
        def generate(self, brief, *, output_schema):
            return {
                "story_id": brief.story_id,
                "title": brief.title,
                "scenes": [
                    {
                        "scene_id": "opening",
                        "title": "Opening",
                        "summary": "The hero looks at the stars.",
                        "dramatic_purpose": "Introduce the hero.",
                        "duration_seconds": 30,
                        "character_ids": ["hero"],
                        "location_id": "old_tower",
                        "actions": [
                            {
                                "actor_id": "hero",
                                "motion": "Slowly raise one hand and trace the constellation.",
                                "duration_seconds": 2,
                            }
                        ],
                    }
                ],
            }

    monkeypatch.setattr(
        "storyrig.api.routes.create_director_provider_from_env",
        lambda: InvalidMotionProvider(),
    )
    client = TestClient(app)
    response = client.post(
        "/api/v1/director/drafts/generate",
        json={
            "story_id": "invalid_motion_story",
            "title": "Invalid motion",
            "premise": "A long enough premise describing a constellation mystery.",
            "genre": "fantasy",
            "tone": "hopeful",
            "target_duration_seconds": 60,
            "desired_scene_count": 1,
            "cast_ids": ["hero"],
            "location_ids": ["old_tower"],
        },
    )
    assert response.status_code == 502
    assert "motion" in response.text.lower()
    assert (
        client.get("/api/v1/director/projects/invalid_motion_story").status_code
        == 404
    )
