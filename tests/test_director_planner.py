from __future__ import annotations

import json

import pytest

from storyrig.core.director_planner import ModelBackedDirectorPlanner


class FakeStructuredProvider:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def generate_structured(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


def test_model_backed_planner_requests_a_schema_constrained_dynamic_plan():
    provider = FakeStructuredProvider(
        {
            "title": "The Ember Fox",
            "source_prompt": "A fox follows a trail of lanterns through a winter forest.",
            "asset_policies": {
                "scenes": "mixed",
                "characters": "mixed",
                "props": "generate_new",
                "objects": "mixed",
            },
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.plan",
                    "input": {
                        "prompt": "A fox follows a trail of lanterns through a winter forest."
                    },
                },
                {
                    "id": "scene",
                    "kind": "scene.compose",
                    "input": {"scene_brief": "A moonlit winter forest with warm lanterns."},
                    "dependencies": ["story"],
                },
            ],
        }
    )
    planner = ModelBackedDirectorPlanner(
        provider,
        specialist_kinds=("story.plan", "scene.compose", "render.export"),
    )

    result = planner("A fox follows a trail of lanterns through a winter forest.")

    assert result.title == "The Ember Fox"
    assert result.asset_policies.props == "generate_new"
    assert [task.kind for task in result.tasks] == ["story.plan", "scene.compose"]
    call = provider.calls[0]
    assert call["schema_name"] == "director_production_plan"
    assert call["output_schema"]["properties"]["tasks"]["type"] == "array"
    payload = json.loads(call["user_prompt"])
    assert payload["available_specialists"] == [
        "render.export",
        "scene.compose",
        "story.plan",
    ]
    assert "not a fixed pipeline" in call["system_prompt"]
    assert "Do not request human approval" in call["system_prompt"]
    assert "scene_ids array of unique stable IDs" in call["system_prompt"]
    assert "asset.resolve tasks" in call["system_prompt"]
    assert "world.build task after story.generate" in call["system_prompt"]
    assert "pass the world_definition output" in call["system_prompt"]
    assert (
        "scene.compose depend on world.build plus every asset.resolve task"
        in call["system_prompt"]
    )
    assert "one scene-independent asset.resolve task" in call["system_prompt"]
    assert "scene_id omitted" in call["system_prompt"]
    assert "canonical interactable ID from world.build" in call["system_prompt"]


def test_model_backed_planner_rejects_empty_prompt_before_calling_provider():
    provider = FakeStructuredProvider({})
    planner = ModelBackedDirectorPlanner(provider, specialist_kinds=("story.plan",))

    with pytest.raises(ValueError, match="1 to 10000"):
        planner("   ")

    assert provider.calls == []


def test_model_backed_planner_requires_at_least_one_capability():
    with pytest.raises(ValueError, match="At least one"):
        ModelBackedDirectorPlanner(FakeStructuredProvider({}), specialist_kinds=())


def test_model_backed_planner_rejects_invalid_model_plan():
    provider = FakeStructuredProvider(
        {
            "title": "Broken",
            "source_prompt": "A prompt",
            "tasks": [
                {
                    "id": "duplicate",
                    "kind": "story.plan",
                    "input": {},
                },
                {
                    "id": "duplicate",
                    "kind": "story.plan",
                    "input": {},
                },
            ],
        }
    )
    planner = ModelBackedDirectorPlanner(provider, specialist_kinds=("story.plan",))

    with pytest.raises(ValueError):
        planner("A prompt")


def test_planner_factory_uses_existing_configured_provider(monkeypatch):
    from storyrig.core.director_planner import (
        create_model_backed_director_planner_from_env,
    )

    provider = FakeStructuredProvider({})
    monkeypatch.setattr(
        "storyrig.core.director_planner.create_director_provider_from_env",
        lambda: provider,
    )

    planner = create_model_backed_director_planner_from_env(
        specialist_kinds=("story.plan",)
    )

    assert planner.provider is provider
    assert planner.specialist_kinds == ("story.plan",)


def test_planner_factory_requires_existing_provider_configuration(monkeypatch):
    from storyrig.core.director_planner import (
        create_model_backed_director_planner_from_env,
    )

    monkeypatch.setattr(
        "storyrig.core.director_planner.create_director_provider_from_env",
        lambda: None,
    )

    with pytest.raises(RuntimeError, match="STORYRIG_LLM_MODEL"):
        create_model_backed_director_planner_from_env(
            specialist_kinds=("story.plan",)
        )
