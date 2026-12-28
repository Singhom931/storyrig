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
