from io import BytesIO
from types import SimpleNamespace

from fastapi.testclient import TestClient
from PIL import Image

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_provider import ChatGPTWebDirectorProvider
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.scene_compositions import SceneCompositionStore


class FakeClient:
    def __init__(self, response_text):
        self.response_text = response_text
        self.calls = []

    def send(self, prompt, *, model, reasoning_effort):
        self.calls.append(
            {
                "prompt": prompt,
                "model": model,
                "reasoning_effort": reasoning_effort,
            }
        )
        return SimpleNamespace(text=self.response_text)


def install_provider(monkeypatch, client):
    provider = ChatGPTWebDirectorProvider.__new__(ChatGPTWebDirectorProvider)
    provider.client = client
    provider.model = "gpt-6"
    provider.reasoning_effort = "high"
    monkeypatch.setattr(
        "storyrig.api.ai.create_director_provider_from_env",
        lambda: provider,
    )

def test_ai_generate_returns_text_from_configured_chatgpt_session(monkeypatch):
    client = FakeClient("A story idea.")
    install_provider(monkeypatch, client)
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={"prompt": "Suggest a story idea."},
    )

    assert response.status_code == 200
    assert response.json()["text"] == "A story idea."
    assert response.json()["provider"] == "chatgpt-web"
    assert client.calls[0]["model"] == "gpt-6"
    assert "Suggest a story idea." in client.calls[0]["prompt"]

def test_ai_generate_supports_schema_guided_json(monkeypatch):
    client = FakeClient('{"title":"A small adventure"}')
    install_provider(monkeypatch, client)
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Create a short title.",
            "response_format": "json",
            "output_schema": {
                "type": "object",
                "properties": {"title": {"type": "string"}},
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["output"] == {"title": "A small adventure"}
    assert "JSON Schema:" in client.calls[0]["prompt"]



def test_ai_generate_preserves_open_nested_schema_for_extensible_character_data(monkeypatch):
    import json

    client = FakeClient('{"face":{"eyes":{"shape":"almond","color":"amber"}}}')
    install_provider(monkeypatch, client)
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Create a distinctive character face.",
            "response_format": "json",
            "output_schema": {
                "type": "object",
                "properties": {
                    "face": {
                        "type": "object",
                        "properties": {
                            "eyes": {
                                "type": "object",
                                "properties": {"shape": {"type": "string"}},
                                "additionalProperties": True,
                            }
                        },
                        "additionalProperties": True,
                    }
                },
                "additionalProperties": True,
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["output"]["face"]["eyes"]["shape"] == "almond"
    schema_text = client.calls[0]["prompt"].split("JSON Schema:\\n", 1)[1].split(
        "\\n\\nUser request:", 1
    )[0]
    schema = json.loads(schema_text)
    assert schema["additionalProperties"] is True
    assert schema["properties"]["face"]["additionalProperties"] is True
    assert schema["properties"]["face"]["properties"]["eyes"]["additionalProperties"] is True

def test_ai_generate_requires_schema_for_json_mode():
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={"prompt": "Generate JSON.", "response_format": "json"},
    )
    assert response.status_code == 422

def test_ai_generate_rejects_schema_in_text_mode():
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Generate text.",
            "output_schema": {"type": "object"},
        },
    )
    assert response.status_code == 422

def test_ai_generate_returns_service_unavailable_without_chatgpt(monkeypatch):
    monkeypatch.setattr(
        "storyrig.api.ai.create_director_provider_from_env",
        lambda: None,
    )
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={"prompt": "Hello"},
    )
    assert response.status_code == 503

def test_ai_generate_rejects_invalid_json_from_provider(monkeypatch):
    install_provider(monkeypatch, FakeClient("not json"))
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Return JSON.",
            "response_format": "json",
            "output_schema": {"type": "object"},
        },
    )
    assert response.status_code == 502

def test_ai_image_generation_registers_a_validated_asset(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    image = BytesIO()
    Image.new("RGB", (32, 24), "purple").save(image, format="PNG")

    class FakeImageProvider:
        def generate(self, prompt):
            assert prompt == "A purple mountain"
            return image.getvalue()

    monkeypatch.setattr(
        "storyrig.api.ai.create_image_provider_from_env",
        lambda: FakeImageProvider(),
    )
    response = TestClient(app).post(
        "/api/v1/ai/images/generate",
        json={
            "prompt": "A purple mountain",
            "name": "Purple Mountain",
            "tags": ["background", "landscape"],
        },
    )

    assert response.status_code == 201
    asset = response.json()
    assert asset["name"] == "Purple Mountain"
    assert asset["provenance"]["source_kind"] == "ai_generated"
    assert "ai-generated" in asset["tags"]
    assert asset["width"] == 32
    assert (tmp_path / "assets" / asset["id"] / "original.png").is_file()

def test_ai_image_generation_requires_provider_configuration(monkeypatch):
    def unavailable():
        raise RuntimeError("Image generation is not configured.")

    monkeypatch.setattr("storyrig.api.ai.create_image_provider_from_env", unavailable)
    response = TestClient(app).post(
        "/api/v1/ai/images/generate",
        json={"prompt": "A character portrait"},
    )
    assert response.status_code == 503

def test_ai_generate_accepts_markdown_fenced_json(monkeypatch):
    install_provider(
        monkeypatch,
        FakeClient('Here is the result:\n```json\n{"title":"A small adventure"}\n```'),
    )
    response = TestClient(app).post(
        "/api/v1/ai/generate",
        json={
            "prompt": "Create a short title.",
            "response_format": "json",
            "output_schema": {
                "type": "object",
                "properties": {"title": {"type": "string"}},
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["output"] == {"title": "A small adventure"}



def _create_scene_image_project(database):
    brief = StoryBrief(
        story_id="image-story",
        title="The Forest Gate",
        premise="A traveler discovers a gate in a forest.",
        genre="fantasy",
        tone="wonder",
        target_duration_seconds=8,
        desired_scene_count=1,
        cast_ids=["hero"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="image-story",
        title="The Forest Gate",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Forest discovery",
                summary="A traveler discovers a hidden gate in a forest.",
                dramatic_purpose="Reveal a magical discovery.",
                duration_seconds=8,
                character_ids=["hero"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")


def test_ai_scene_image_generation_attaches_background_and_preserves_characters(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    _create_scene_image_project(database)
    image = BytesIO()
    Image.new("RGB", (64, 36), "green").save(image, format="PNG")
    provider_calls = []

    class FakeImageProvider:
        def generate(self, prompt):
            provider_calls.append(prompt)
            assert "2D geometric side-view" in prompt
            return image.getvalue()

    monkeypatch.setattr(
        "storyrig.api.ai.create_image_provider_from_env",
        lambda: FakeImageProvider(),
    )
    response = TestClient(app).post(
        "/api/v1/ai/images/generate-for-scene",
        json={
            "story_id": "image-story",
            "scene_id": "opening",
            "expected_version": 0,
        },
    )

    assert response.status_code == 201, response.text
    payload = response.json()
    assert payload["asset"]["provenance"]["source_kind"] == "ai_generated"
    assert payload["composition_version"] == 1
    assert len(provider_calls) == 1
    saved = SceneCompositionStore(database).get("image-story")
    scene = saved["scene_requests"]["opening"]
    assert scene["characters"][0]["definition"]["id"] == "hero"
    image_shapes = [
        shape
        for layer in scene["environment_layers"]
        for shape in layer["shapes"]
        if shape["kind"] == "image"
    ]
    assert image_shapes[0]["asset_id"] == payload["asset"]["id"]


def test_ai_scene_image_generation_rejects_stale_version_before_provider(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _create_scene_image_project(database)
    calls = []
    monkeypatch.setattr(
        "storyrig.api.ai.create_image_provider_from_env",
        lambda: calls.append("provider") or None,
    )
    response = TestClient(app).post(
        "/api/v1/ai/images/generate-for-scene",
        json={
            "story_id": "image-story",
            "scene_id": "opening",
            "expected_version": 1,
        },
    )

    assert response.status_code == 409
    assert calls == []



def test_ai_scene_image_generation_cleans_asset_when_composition_changes_during_generation(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    _create_scene_image_project(database)
    image = BytesIO()
    Image.new("RGB", (64, 36), "green").save(image, format="PNG")

    class FakeImageProvider:
        def generate(self, prompt):
            return image.getvalue()

    original_save = SceneCompositionStore.save

    def concurrent_edit_then_save(store, story_id, scene_requests, *, expected_version, actor):
        original_save(
            store,
            story_id,
            {"opening": {"id": "opening", "concurrent_edit": True}},
            expected_version=expected_version,
            actor="concurrent-editor",
        )
        return original_save(
            store,
            story_id,
            scene_requests,
            expected_version=expected_version,
            actor=actor,
        )

    monkeypatch.setattr(
        "storyrig.api.ai.create_image_provider_from_env",
        lambda: FakeImageProvider(),
    )
    monkeypatch.setattr(SceneCompositionStore, "save", concurrent_edit_then_save)
    response = TestClient(app).post(
        "/api/v1/ai/images/generate-for-scene",
        json={
            "story_id": "image-story",
            "scene_id": "opening",
            "expected_version": 0,
        },
    )

    assert response.status_code == 409
    assert list(asset_root.iterdir()) == []
    assert SceneCompositionStore(database).get("image-story")["version"] == 1
