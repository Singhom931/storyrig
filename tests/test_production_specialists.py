from __future__ import annotations

from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.dialogue import DialogueTrack
from storyrig.core.models import CharacterDefinition
from storyrig.core.production_runtime import create_production_runtime_from_env
from storyrig.core.production_specialists import create_core_specialist_registry
from storyrig.core.production_tasks import ProductionTaskGraphStore, ProductionTaskSpec
from storyrig.core.specialist_dispatcher import ProductionTaskDispatcher


class FakeDirectorProvider:
    def __init__(self):
        self.brief_calls = 0
        self.draft_calls = 0
        self.dialogue_calls = 0
        self.dialogue_result = None

    def generate_structured(self, *, user_prompt, schema_name="story_brief", **_kwargs):
        if schema_name == "storyrig_dialogue_track":
            self.dialogue_calls += 1
            return self.dialogue_result or {
                "id": "lantern-fox",
                "duration_seconds": 8,
                "speakers": [{"id": "fox", "name": "Fox"}],
                "cues": [{
                    "id": "fox-line-1",
                    "speaker_id": "fox",
                    "text": "The lanterns are still warm.",
                    "start_seconds": 1,
                    "end_seconds": 3,
                }],
            }
        self.brief_calls += 1
        story_id = next(
            line.split(":", 1)[1].strip()
            for line in user_prompt.splitlines()
            if line.startswith("story_id:")
        )
        return {
            "story_id": story_id,
            "title": "The Lantern Fox",
            "premise": "A fox follows a trail of lanterns through a winter forest.",
            "genre": "fantasy",
            "tone": "hopeful",
            "target_duration_seconds": 8,
            "desired_scene_count": 1,
            "cast_ids": ["fox"],
            "location_ids": ["forest"],
        }

    def generate(self, brief: StoryBrief, *, output_schema):
        self.draft_calls += 1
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


def test_builtin_story_and_scene_specialists_run_as_a_dependency_chain(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    task_store = ProductionTaskGraphStore(database)
    task_store.create_graph(
        "fox-workflow",
        [
            ProductionTaskSpec(
                "story",
                "story.generate",
                {
                    "prompt": "A fox follows lanterns through a winter forest.",
                    "story_id": "lantern-fox",
                },
            ),
            ProductionTaskSpec(
                "scenes",
                "scene.compose",
                {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    }
                },
                dependencies=("story",),
            ),
        ],
    )
    dispatcher = ProductionTaskDispatcher(task_store, registry)

    story_result = dispatcher.dispatch_ready("fox-workflow")[0]
    scene_result = dispatcher.dispatch_ready("fox-workflow")[0]

    assert story_result.status == "succeeded"
    assert story_result.output == {
        "story_id": "lantern-fox",
        "title": "The Lantern Fox",
        "scene_ids": ["opening"],
    }
    assert scene_result.status == "succeeded"
    assert scene_result.output == {
        "story_id": "lantern-fox",
        "scene_ids": ["opening"],
        "composition_version": 1,
    }
    assert provider.brief_calls == 1
    assert provider.draft_calls == 1


def test_builtin_specialists_are_idempotent_after_side_effect_before_task_ack(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    assert story_capability is not None
    request = story_capability.input_model.model_validate(
        {
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        }
    )

    first = story_capability.handler(request)
    second = story_capability.handler(request)

    assert first == second
    assert provider.brief_calls == 1
    assert provider.draft_calls == 1

    scene_capability = registry.get("scene.compose")
    assert scene_capability is not None
    scene_request = scene_capability.input_model.model_validate(
        {"story_id": "lantern-fox"}
    )
    first_scene = scene_capability.handler(scene_request)
    second_scene = scene_capability.handler(scene_request)

    assert first_scene == second_scene
    assert first_scene["composition_version"] == 1


def test_runtime_factory_exposes_registered_contracts_to_model_planner(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    provider = FakeDirectorProvider()
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: provider,
    )

    runtime = create_production_runtime_from_env(
        database_path=tmp_path / "runtime.sqlite3"
    )

    assert runtime.specialists.kinds() == (
        "asset.resolve",
        "dialogue.generate",
        "scene.compose",
        "story.generate",
    )
    assert set(runtime.planner.specialist_contracts) == {
        "asset.resolve",
        "dialogue.generate",
        "scene.compose",
        "story.generate",
    }
    assert "story_id" in runtime.planner.specialist_contracts["scene.compose"]["input"][
        "properties"
    ]



def test_asset_resolver_specialist_reuses_saved_character_without_generation(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    CharacterLibraryStore(database).save(
        CharacterDefinition(id="fox", name="Fox", hair_style="curly")
    )
    capability = registry.get("asset.resolve")
    assert capability is not None
    request = capability.input_model.model_validate(
        {
            "kind": "character",
            "policy": "saved_only",
            "name": "Fox",
            "stable_id": "fox",
        }
    )

    result = capability.handler(request)

    assert result["asset_id"] == "character:fox"
    assert result["reused"] is True
    assert result["version"] == 1
    assert provider.brief_calls == 0



def test_dialogue_specialist_generates_and_persists_track_idempotently(tmp_path):
    from storyrig.core.dialogue_store import DialogueTrackStore

    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    dialogue_capability = registry.get("dialogue.generate")
    assert story_capability is not None
    assert dialogue_capability is not None

    story_capability.handler(
        story_capability.input_model.model_validate({
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    request = dialogue_capability.input_model.model_validate(
        {"story_id": "lantern-fox"}
    )

    first = dialogue_capability.handler(request)
    second = dialogue_capability.handler(request)
    saved = DialogueTrackStore(database).get("lantern-fox")

    assert first == second
    assert first == {
        "story_id": "lantern-fox",
        "dialogue_version": 1,
        "cue_count": 1,
        "speaker_count": 1,
    }
    assert saved["version"] == 1
    assert DialogueTrack.model_validate(saved["track"]).cues[0].text == (
        "The lanterns are still warm."
    )
    assert provider.dialogue_calls == 1


def test_dialogue_specialist_rejects_speakers_outside_story_cast(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    provider.dialogue_result = {
        "id": "lantern-fox",
        "duration_seconds": 8,
        "speakers": [{"id": "stranger", "name": "Stranger"}],
        "cues": [{
            "id": "stranger-line",
            "speaker_id": "stranger",
            "text": "Who goes there?",
            "start_seconds": 1,
            "end_seconds": 3,
        }],
    }
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    dialogue_capability = registry.get("dialogue.generate")
    assert story_capability is not None
    assert dialogue_capability is not None
    story_capability.handler(
        story_capability.input_model.model_validate({
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        })
    )

    import pytest

    with pytest.raises(ValueError, match="not in the story cast"):
        dialogue_capability.handler(
            dialogue_capability.input_model.model_validate(
                {"story_id": "lantern-fox"}
            )
        )
