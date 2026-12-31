import json
import sys
from types import ModuleType, SimpleNamespace

import pytest

from storyrig.core.director import StoryBrief, StoryDraft
from storyrig.core.director_provider import (
    ChatGPTWebDirectorProvider,
    OpenAICompatibleDirectorProvider,
    create_director_provider_from_env,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, limit=-1):
        return self.payload[:limit]


def install_fake_chatgpt_adapter(monkeypatch, client_class):
    package = ModuleType("chatgpt_web_adapter")
    package.__path__ = []
    browserless = ModuleType("chatgpt_web_adapter.browserless_http")
    browserless.BrowserlessHTTPClient = client_class
    monkeypatch.setitem(sys.modules, "chatgpt_web_adapter", package)
    monkeypatch.setitem(sys.modules, "chatgpt_web_adapter.browserless_http", browserless)


def make_brief():
    return StoryBrief(
        story_id="demo",
        title="Demo",
        premise="A courier crosses a dangerous valley to deliver a vital message.",
        genre="adventure",
        tone="hopeful",
        cast_ids=["courier"],
    )


def response_payload(content, *, finish_reason="stop"):
    return json.dumps(
        {
            "choices": [
                {
                    "finish_reason": finish_reason,
                    "message": {"content": content},
                }
            ]
        }
    ).encode()

def test_provider_sends_json_schema_and_parses_structured_content(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = request.headers
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data)
        return FakeResponse(response_payload('{"story_id":"demo","scenes":[]}'))

    monkeypatch.setattr("storyrig.core.director_provider.urlopen", fake_urlopen)
    provider = OpenAICompatibleDirectorProvider(
        base_url="http://localhost:11434/v1/",
        model="local-story-model",
        api_key="local-key",
        timeout_seconds=12,
        max_output_tokens=900,
    )
    result = provider.generate(make_brief(), output_schema={"type": "object"})

    assert result == {"story_id": "demo", "scenes": []}
    assert captured["url"] == "http://localhost:11434/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer local-key"
    assert captured["timeout"] == 12
    assert captured["payload"]["max_tokens"] == 900
    assert captured["payload"]["response_format"]["type"] == "json_schema"
    assert captured["payload"]["response_format"]["json_schema"]["strict"] is True
    system_prompt = captured["payload"]["messages"][0]["content"]
    assert "charai_action" in system_prompt
    assert "bow(deep=1.4)" in system_prompt
    assert "punchblock" in system_prompt
    assert "Physical prop direction" in system_prompt
    assert "prop_action='pickup'" in system_prompt
    assert "A catch is a pickup" in system_prompt
    assert "stable, descriptive prop_id" in system_prompt

def test_provider_accepts_json_object_content_from_compatible_gateway(monkeypatch):
    payload = {"story_id": "demo", "scenes": []}
    envelope = {"choices": [{"finish_reason": "stop", "message": {"content": payload}}]}
    monkeypatch.setattr(
        "storyrig.core.director_provider.urlopen",
        lambda *_args, **_kwargs: FakeResponse(json.dumps(envelope).encode()),
    )
    provider = OpenAICompatibleDirectorProvider(
        base_url="https://api.example.test/v1", model="model"
    )
    assert provider.generate(make_brief(), output_schema={}) == payload

def test_provider_rejects_truncated_generation(monkeypatch):
    monkeypatch.setattr(
        "storyrig.core.director_provider.urlopen",
        lambda *_args, **_kwargs: FakeResponse(
            response_payload('{"partial":', finish_reason="length")
        ),
    )
    provider = OpenAICompatibleDirectorProvider(
        base_url="https://api.example.test/v1", model="model"
    )
    with pytest.raises(RuntimeError, match="truncated"):
        provider.generate(make_brief(), output_schema={})

def test_provider_rejects_oversized_response(monkeypatch):
    monkeypatch.setattr(
        "storyrig.core.director_provider.urlopen",
        lambda *_args, **_kwargs: FakeResponse(b"x" * 40),
    )
    provider = OpenAICompatibleDirectorProvider(
        base_url="https://api.example.test/v1",
        model="model",
        max_response_bytes=20,
    )
    with pytest.raises(RuntimeError, match="size limit"):
        provider.generate(make_brief(), output_schema={})


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "https://user:password@example.test/v1",
        "https://example.test/v1?token=secret",
        "https://example.test/v1#fragment",
    ],
)
def test_provider_rejects_unsafe_or_invalid_base_urls(url):
    with pytest.raises(ValueError, match="HTTP"):
        OpenAICompatibleDirectorProvider(base_url=url, model="model")

def test_provider_requires_positive_resource_limits():
    with pytest.raises(ValueError, match="limits must be positive"):
        OpenAICompatibleDirectorProvider(
            base_url="http://localhost:11434/v1",
            model="model",
            timeout_seconds=0,
        )

def test_provider_factory_requires_model_and_uses_local_defaults(monkeypatch):
    monkeypatch.delenv("STORYRIG_LLM_MODEL", raising=False)
    assert create_director_provider_from_env() is None

    monkeypatch.setenv("STORYRIG_LLM_MODEL", "qwen2.5")
    monkeypatch.delenv("STORYRIG_LLM_BASE_URL", raising=False)
    provider = create_director_provider_from_env()
    assert isinstance(provider, OpenAICompatibleDirectorProvider)
    assert provider.endpoint == "http://127.0.0.1:11434/v1/chat/completions"

def test_provider_factory_rejects_non_integer_limits(monkeypatch):
    monkeypatch.setenv("STORYRIG_LLM_MODEL", "qwen2.5")
    monkeypatch.setenv("STORYRIG_LLM_TIMEOUT_SECONDS", "not-a-number")
    with pytest.raises(RuntimeError, match="must be integers"):
        create_director_provider_from_env()

def test_provider_schema_normalization_marks_all_fields_required():
    from storyrig.core.director_provider import _strict_json_schema

    schema = _strict_json_schema(StoryDraft.model_json_schema())
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["additionalProperties"] is False

    definitions = schema["$defs"]
    for definition in definitions.values():
        if "properties" in definition:
            assert set(definition["required"]) == set(definition["properties"])
            assert definition["additionalProperties"] is False

def test_chatgpt_web_provider_uses_authenticated_client_and_parses_json(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, auth_file):
            captured["auth_file"] = str(auth_file)

        def send(self, prompt, *, model, reasoning_effort):
            captured["prompt"] = prompt
            captured["model"] = model
            captured["reasoning_effort"] = reasoning_effort
            return SimpleNamespace(text='{"story_id":"demo","scenes":[]}')

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    provider = ChatGPTWebDirectorProvider(
        auth_file=".storyrig/chatgpt_auth.json",
        model="gpt-6",
        reasoning_effort="high",
    )
    result = provider.generate(
        make_brief(),
        output_schema={
            "type": "object",
            "properties": {"story_id": {"type": "string"}},
        },
    )

    assert result == {"story_id": "demo", "scenes": []}
    assert captured["auth_file"] == ".storyrig/chatgpt_auth.json"
    assert captured["model"] == "gpt-6"
    assert captured["reasoning_effort"] == "high"
    assert "JSON Schema:" in captured["prompt"]
    assert "Story brief:" in captured["prompt"]
    assert "charai_action" in captured["prompt"]
    assert "bow(deep=1.4)" in captured["prompt"]

def test_chatgpt_web_provider_does_not_retry_uncertain_sends(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, auth_file):
            pass

        def send(self, *_args, **_kwargs):
            calls.append("send")
            raise TimeoutError("uncertain remote outcome")

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    provider = ChatGPTWebDirectorProvider(auth_file="auth.json")

    with pytest.raises(RuntimeError, match="inspect the ChatGPT conversation"):
        provider.generate(make_brief(), output_schema={})

    assert calls == ["send"]

def test_chatgpt_web_provider_factory_uses_local_auth_file(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, auth_file):
            captured["auth_file"] = str(auth_file)

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    monkeypatch.setenv("STORYRIG_LLM_PROVIDER", "chatgpt-web")
    monkeypatch.delenv("STORYRIG_LLM_MODEL", raising=False)
    monkeypatch.delenv("STORYRIG_CHATGPT_AUTH_FILE", raising=False)
    monkeypatch.delenv("STORYRIG_CHATGPT_REASONING_EFFORT", raising=False)

    provider = create_director_provider_from_env()

    assert isinstance(provider, ChatGPTWebDirectorProvider)
    assert provider.model == "gpt-6"
    assert provider.reasoning_effort == "high"
    assert captured["auth_file"] == ".storyrig/chatgpt_auth.json"

def test_chatgpt_web_provider_rejects_invalid_reasoning_effort(monkeypatch):
    with pytest.raises(ValueError, match="reasoning effort"):
        ChatGPTWebDirectorProvider(
            auth_file="auth.json",
            reasoning_effort="maximum",
        )

def test_provider_factory_reads_guided_local_chatgpt_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".storyrig").mkdir()
    (tmp_path / ".storyrig" / "config.json").write_text(
        json.dumps(
            {
                "provider": "chatgpt-web",
                "model": "gpt-6",
                "reasoning_effort": "medium",
                "auth_file": ".storyrig/chatgpt_auth.json",
            }
        ),
        encoding="utf-8",
    )
    for name in (
        "STORYRIG_LLM_PROVIDER",
        "STORYRIG_LLM_MODEL",
        "STORYRIG_CHATGPT_REASONING_EFFORT",
        "STORYRIG_CHATGPT_AUTH_FILE",
    ):
        monkeypatch.delenv(name, raising=False)

    captured = {}

    class FakeClient:
        def __init__(self, auth_file):
            captured["auth_file"] = auth_file

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    provider = create_director_provider_from_env()

    assert isinstance(provider, ChatGPTWebDirectorProvider)
    assert provider.model == "gpt-6"
    assert provider.reasoning_effort == "medium"
    assert captured["auth_file"] == ".storyrig/chatgpt_auth.json"

def test_chatgpt_web_provider_accepts_fenced_json_with_preamble(monkeypatch):
    class FakeClient:
        def __init__(self, auth_file):
            pass

        def send(self, *_args, **_kwargs):
            return SimpleNamespace(
                text='Here is the JSON:\n```json\n{"story_id":"demo","scenes":[]}\n```'
            )

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    provider = ChatGPTWebDirectorProvider(auth_file="auth.json")

    assert provider.generate(make_brief(), output_schema={}) == {
        "story_id": "demo",
        "scenes": [],
    }


def test_both_director_providers_receive_the_registered_motion_vocabulary(monkeypatch):
    from storyrig.core.catalog import MOTIONS

    captured = {}

    def fake_urlopen(request, timeout):
        captured["system"] = json.loads(request.data)["messages"][0]["content"]
        return FakeResponse(response_payload('{"story_id":"demo","scenes":[]}'))

    monkeypatch.setattr("storyrig.core.director_provider.urlopen", fake_urlopen)
    OpenAICompatibleDirectorProvider(
        base_url="http://localhost:11434/v1", model="local"
    ).generate(make_brief(), output_schema=StoryDraft.model_json_schema())
    assert "registered motion ID" in captured["system"]
    assert all(motion in captured["system"] for motion in MOTIONS)
    assert "description" in captured["system"]
    assert "starting_positions" in captured["system"]
    assert "1280x720 scene coordinate space" in captured["system"]
    assert "starting_facings" in captured["system"]
    assert "distinct, readable positions" in captured["system"]

    chatgpt_capture = {}

    class FakeClient:
        def __init__(self, auth_file):
            pass

        def send(self, prompt, **_kwargs):
            chatgpt_capture["prompt"] = prompt
            return SimpleNamespace(text='{"story_id":"demo","scenes":[]}')

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    ChatGPTWebDirectorProvider(auth_file="auth.json").generate(
        make_brief(), output_schema=StoryDraft.model_json_schema()
    )
    assert "registered motion ID" in chatgpt_capture["prompt"]
    assert all(motion in chatgpt_capture["prompt"] for motion in MOTIONS)
    assert "description" in chatgpt_capture["prompt"]
    assert "starting_positions" in chatgpt_capture["prompt"]
    assert "1280x720 scene coordinate space" in chatgpt_capture["prompt"]
    assert "starting_facings" in chatgpt_capture["prompt"]
    assert "distinct, readable positions" in chatgpt_capture["prompt"]


def test_openai_compatible_provider_generates_non_story_structured_output(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["payload"] = json.loads(request.data)
        captured["timeout"] = timeout
        return FakeResponse(response_payload('{"title":"Production plan","tasks":[]}'))

    monkeypatch.setattr("storyrig.core.director_provider.urlopen", fake_urlopen)
    provider = OpenAICompatibleDirectorProvider(
        base_url="http://localhost:11434/v1",
        model="local-director",
        timeout_seconds=17,
    )

    result = provider.generate_structured(
        system_prompt="You are a production planner.",
        user_prompt='{"creative_prompt":"A fox story"}',
        output_schema={"type": "object", "properties": {"title": {"type": "string"}}},
        schema_name="director_production_plan",
    )

    assert result == {"title": "Production plan", "tasks": []}
    assert captured["timeout"] == 17
    request = captured["payload"]
    assert request["response_format"]["json_schema"]["name"] == "director_production_plan"
    assert request["messages"] == [
        {"role": "system", "content": "You are a production planner."},
        {"role": "user", "content": '{"creative_prompt":"A fox story"}'},
    ]


def test_chatgpt_web_provider_generates_non_story_structured_output(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, auth_file):
            captured["auth_file"] = auth_file

        def send(self, prompt, *, model, reasoning_effort):
            captured["prompt"] = prompt
            captured["model"] = model
            captured["reasoning_effort"] = reasoning_effort
            return SimpleNamespace(text='{"title":"Production plan","tasks":[]}')

    install_fake_chatgpt_adapter(monkeypatch, FakeClient)
    provider = ChatGPTWebDirectorProvider(auth_file="auth.json", model="gpt-6")

    result = provider.generate_structured(
        system_prompt="You are a production planner.",
        user_prompt='{"creative_prompt":"A fox story"}',
        output_schema={"type": "object", "properties": {"title": {"type": "string"}}},
        schema_name="director_production_plan",
    )

    assert result == {"title": "Production plan", "tasks": []}
    assert captured["model"] == "gpt-6"
    assert captured["reasoning_effort"] == "high"
    assert "You are a production planner." in captured["prompt"]
    assert "JSON Schema:" in captured["prompt"]
    assert '{"creative_prompt":"A fox story"}' in captured["prompt"]


def test_director_prompt_preserves_saved_cast_roles_and_visual_profiles(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["payload"] = json.loads(request.data)
        return FakeResponse(response_payload('{"story_id":"demo","scenes":[]}'))

    monkeypatch.setattr("storyrig.core.director_provider.urlopen", fake_urlopen)
    brief = make_brief().model_copy(
        update={
            "cast_roles": {"courier": "protagonist"},
            "cast_profiles": {
                "courier": "A compact courier with a copper braid, amber eyes, and a blue coat."
            },
        }
    )
    provider = OpenAICompatibleDirectorProvider(
        base_url="http://localhost:11434/v1", model="local-story-model"
    )
    provider.generate(brief, output_schema={"type": "object"})

    system_prompt = captured["payload"]["messages"][0]["content"]
    user_prompt = captured["payload"]["messages"][1]["content"]
    assert "Saved cast continuity" in system_prompt
    assert "canonical" in system_prompt
    assert "protagonist" in user_prompt
    assert "copper braid" in user_prompt
