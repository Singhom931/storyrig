from __future__ import annotations

from pydantic import BaseModel, Field

from storyrig.core.production_tasks import ProductionTaskGraphStore, ProductionTaskSpec
from storyrig.core.specialist_dispatcher import (
    ProductionTaskDispatcher,
    SpecialistCapability,
    SpecialistError,
    SpecialistRegistry,
)


class SceneInput(BaseModel):
    prompt: str = Field(min_length=1)


class SceneOutput(BaseModel):
    scene_id: str
    title: str


def test_dispatcher_validates_specialist_contract_and_completes_task(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [ProductionTaskSpec("scene", "scene.compose", {"prompt": "A rainy street"})],
    )
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda value: {
                "scene_id": "street",
                "title": value.prompt,
            },
        )
    )

    result = ProductionTaskDispatcher(store, registry).dispatch_ready("story-1")[0]

    assert result.status == "succeeded"
    assert result.output == {"scene_id": "street", "title": "A rainy street"}
    assert store.get("story-1", "scene").attempts == 1


def test_dispatcher_fails_unknown_specialist_without_retry(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [ProductionTaskSpec("scene", "scene.missing", {})],
    )

    result = ProductionTaskDispatcher(store, SpecialistRegistry()).dispatch_ready(
        "story-1"
    )[0]

    assert result.status == "failed"
    assert result.attempts == 1
    assert "No specialist is registered" in result.error


def test_dispatcher_retries_transient_handler_errors(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [ProductionTaskSpec("scene", "scene.compose", {"prompt": "A forest"}, max_attempts=2)],
    )
    registry = SpecialistRegistry()

    def transient(_value):
        raise RuntimeError("provider temporarily unavailable")

    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=transient,
        )
    )
    dispatcher = ProductionTaskDispatcher(store, registry)

    first = dispatcher.dispatch_ready("story-1")[0]
    second = dispatcher.dispatch_ready("story-1")[0]

    assert first.status == "queued"
    assert first.attempts == 1
    assert second.status == "failed"
    assert second.attempts == 2


def test_dispatcher_rejects_invalid_inputs_and_outputs(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [ProductionTaskSpec("bad-input", "scene.input", {"prompt": ""})],
    )
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="scene.input",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda _value: {"scene_id": "x", "title": "x"},
        )
    )
    result = ProductionTaskDispatcher(store, registry).dispatch_ready("story-1")[0]
    assert result.status == "failed"
    assert "input validation failed" in result.error


def test_dispatcher_rejects_invalid_specialist_output(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [ProductionTaskSpec("bad-output", "scene.output", {"prompt": "A forest"})],
    )
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="scene.output",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda _value: {"scene_id": "x"},
        )
    )
    result = ProductionTaskDispatcher(store, registry).dispatch_ready("story-1")[0]
    assert result.status == "failed"
    assert "output validation failed" in result.error


def test_specialist_registry_rejects_duplicate_capability_names():
    registry = SpecialistRegistry()
    capability = SpecialistCapability(
        kind="scene.compose",
        input_model=SceneInput,
        output_model=SceneOutput,
        handler=lambda _value: {"scene_id": "x", "title": "y"},
    )
    registry.register(capability)
    assert registry.kinds() == ("scene.compose",)
    try:
        registry.register(capability)
    except SpecialistError as exc:
        assert "already registered" in str(exc)
    else:
        raise AssertionError("duplicate specialist registration should fail")


def test_specialist_registry_rejects_surrounding_whitespace_in_kind():
    registry = SpecialistRegistry()
    capability = SpecialistCapability(
        kind=" scene.compose ",
        input_model=SceneInput,
        output_model=SceneOutput,
        handler=lambda _value: {"scene_id": "x", "title": "y"},
    )
    try:
        registry.register(capability)
    except SpecialistError as exc:
        assert "surrounding whitespace" in str(exc)
    else:
        raise AssertionError("whitespace task kind should fail")


def test_dispatcher_resolves_direct_dependency_outputs_before_input_validation(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [
            ProductionTaskSpec("story", "story.generate", {"prompt": "A fox story"}),
            ProductionTaskSpec(
                "scene",
                "scene.compose",
                {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    },
                    "scene_ids": [
                        {
                            "$task_output": {
                                "task_id": "story",
                                "path": "scene_ids",
                            }
                        }
                    ],
                },
                dependencies=("story",),
            ),
        ],
    )
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="story.generate",
            input_model=SceneInput,
            output_model=BaseModel.model_construct().__class__,
            handler=lambda _value: {"story_id": "fox-story", "scene_ids": ["forest"]},
        )
    )
    # Use an explicit output model for the upstream task's structured result.
    class StoryOutput(BaseModel):
        story_id: str
        scene_ids: list[str]

    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="story.generate",
            input_model=SceneInput,
            output_model=StoryOutput,
            handler=lambda _value: {"story_id": "fox-story", "scene_ids": ["forest"]},
        )
    )
    received = {}

    class SceneTaskInput(BaseModel):
        story_id: str
        scene_ids: list[str]

    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneTaskInput,
            output_model=SceneOutput,
            handler=lambda value: received.update(
                {"story_id": value.story_id, "scene_ids": value.scene_ids}
            ) or {"scene_id": value.scene_ids[0], "title": value.story_id},
        )
    )
    dispatcher = ProductionTaskDispatcher(store, registry)

    first = dispatcher.dispatch_ready("story-1")[0]
    second = dispatcher.dispatch_ready("story-1")[0]

    assert first.status == "succeeded"
    assert second.status == "succeeded"
    assert received == {"story_id": "fox-story", "scene_ids": ["forest"]}


def test_dispatcher_rejects_dependency_output_reference_to_non_dependency(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [
            ProductionTaskSpec("story", "story.generate", {"prompt": "A fox"}),
            ProductionTaskSpec(
                "scene",
                "scene.compose",
                {
                    "prompt": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    }
                },
            ),
        ],
    )
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda value: {"scene_id": "forest", "title": value.prompt},
        )
    )

    result = ProductionTaskDispatcher(store, registry).dispatch_ready("story-1")[0]

    assert result.status == "failed"
    assert "direct dependency" in result.error
