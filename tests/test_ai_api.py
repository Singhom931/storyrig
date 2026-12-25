from io import BytesIO
from types import SimpleNamespace

from fastapi.testclient import TestClient
from PIL import Image

from storyrig.api.app import app
from storyrig.core.director_provider import ChatGPTWebDirectorProvider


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
        FakeClient('Here is the result:\\n```json\\n{"title":"A small adventure"}\\n```'),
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
