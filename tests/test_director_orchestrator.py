from __future__ import annotations

import pytest
from pydantic import BaseModel

from storyrig.core.director_orchestrator import (
    DirectorOrchestrator,
    DirectorPlanningError,
)
from storyrig.core.production_tasks import ProductionTaskGraphStore
from storyrig.core.specialist_dispatcher import (
    ProductionTaskDispatcher,
    SpecialistCapability,
    SpecialistRegistry,
)


class PromptInput(BaseModel):
    prompt: str


class PlanOutput(BaseModel):
    plan_id: str


class SceneInput(BaseModel):
    scene_prompt: str


class SceneOutput(BaseModel):
    scene_id: str


def make_orchestrator(tmp_path, planner):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="story.plan",
            input_model=PromptInput,
            output_model=PlanOutput,
            handler=lambda value: {"plan_id": "plan-" + value.prompt[:12]},
        )
    )
    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda value: {"scene_id": value.scene_prompt.lower().replace(" ", "-")},
        )
    )
    for kind in (
        "story.generate",
        "dialogue.generate",
        "voice.assign",
        "dialogue.synthesize",
        "video.render",
    ):
        registry.register(
            SpecialistCapability(
                kind=kind,
                input_model=PromptInput,
                output_model=PlanOutput,
                handler=lambda value: {"plan_id": value.prompt},
            )
        )
    dispatcher = ProductionTaskDispatcher(store, registry)
    return DirectorOrchestrator(planner=planner, task_store=store, dispatcher=dispatcher), store


def test_director_turns_prompt_into_a_persisted_dependency_graph(tmp_path):
    prompt = "Create a fox story in a moonlit forest"

    def planner(value):
        return {
            "title": "The Lantern Fox",
            "source_prompt": value,
            "asset_policies": {
                "scenes": "mixed",
                "characters": "saved_only",
                "props": "generate_new",
                "objects": "mixed",
            },
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.plan",
                    "input": {"prompt": value},
                },
                {
                    "id": "forest",
                    "kind": "scene.compose",
                    "input": {"scene_prompt": "Moonlit forest"},
                    "dependencies": ["story"],
                },
            ],
        }

    director, store = make_orchestrator(tmp_path, planner)
    submitted = director.submit_prompt(prompt, workflow_id="fox-story")

    assert submitted.workflow_id == "fox-story"
    assert submitted.plan.asset_policies.characters == "saved_only"
    assert {task.id for task in submitted.tasks} == {"story", "forest"}
    assert [result.task_id for result in director.dispatch_ready("fox-story")] == ["story"]
    assert director.progress("fox-story").succeeded == 1
    assert [result.task_id for result in director.dispatch_ready("fox-story")] == ["forest"]
    progress = director.progress("fox-story")
    assert progress.succeeded == 2
    assert progress.completed_ratio == 1.0
    assert store.get("fox-story", "forest").output == {"scene_id": "moonlit-forest"}


def test_director_rejects_blank_prompts_and_mismatched_plan_source(tmp_path):
    director, _ = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Story",
            "source_prompt": "not the submitted prompt",
            "tasks": [{"id": "story", "kind": "story.plan", "input": {"prompt": value}}],
        },
    )
    with pytest.raises(DirectorPlanningError, match="1 to 10000"):
        director.submit_prompt(" ")
    with pytest.raises(DirectorPlanningError, match="must match"):
        director.submit_prompt("A prompt")


def test_director_rejects_unavailable_specialist_before_persisting_tasks(tmp_path):
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Story",
            "source_prompt": value,
            "tasks": [{"id": "unknown", "kind": "image.generate", "input": {}}],
        },
    )
    with pytest.raises(DirectorPlanningError, match="image.generate"):
        director.submit_prompt("Generate a story", workflow_id="missing-specialist")
    assert store.list("missing-specialist") == []


def test_director_rejects_invalid_or_cyclic_plans_before_execution(tmp_path):
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Story",
            "source_prompt": value,
            "tasks": [
                {
                    "id": "first",
                    "kind": "story.plan",
                    "input": {"prompt": value},
                    "dependencies": ["second"],
                },
                {
                    "id": "second",
                    "kind": "scene.compose",
                    "input": {"scene_prompt": "Forest"},
                    "dependencies": ["first"],
                },
            ],
        },
    )
    with pytest.raises(DirectorPlanningError, match="dependency cycle"):
        director.submit_prompt("A prompt", workflow_id="cycle")
    assert store.list("cycle") == []


def test_director_reuses_idempotent_workflow_id_for_same_prompt_plan(tmp_path):
    prompt = "A tiny robot explores a garden"
    plan = {
        "title": "Robot Garden",
        "source_prompt": prompt,
        "tasks": [{"id": "story", "kind": "story.plan", "input": {"prompt": prompt}}],
    }
    director, store = make_orchestrator(tmp_path, lambda _value: plan)

    first = director.submit_prompt(prompt, workflow_id="robot-garden")
    second = director.submit_prompt(prompt, workflow_id="robot-garden")

    assert first.tasks[0].id == second.tasks[0].id
    assert len(store.list("robot-garden")) == 1


def test_director_runs_dependency_chain_until_quiescent(tmp_path):
    prompt = "Create a fox story in a moonlit forest"
    plan = {
        "title": "The Lantern Fox",
        "source_prompt": prompt,
        "tasks": [
            {
                "id": "story",
                "kind": "story.plan",
                "input": {"prompt": prompt},
            },
            {
                "id": "forest",
                "kind": "scene.compose",
                "input": {"scene_prompt": "Moonlit forest"},
                "dependencies": ["story"],
            },
        ],
    }
    director, _store = make_orchestrator(tmp_path, lambda _value: plan)
    director.submit_prompt(prompt, workflow_id="quiescent-story")

    results = director.run_until_quiescent("quiescent-story")

    assert [result.task_id for result in results] == ["story", "forest"]
    assert all(result.status == "succeeded" for result in results)
    assert director.progress("quiescent-story").completed_ratio == 1.0


def test_director_bounds_quiescent_dispatch_loop(tmp_path):
    director, _store = make_orchestrator(
        tmp_path,
        lambda prompt: {
            "title": "Story",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.plan",
                    "input": {"prompt": prompt},
                }
            ],
        },
    )
    director.submit_prompt("A fox story", workflow_id="bounded-story")

    with pytest.raises(ValueError, match="between 1 and 1000"):
        director.run_until_quiescent("bounded-story", max_dispatches=0)



def test_plan_level_asset_policy_overrides_untrusted_task_policy(tmp_path):
    class AssetInput(BaseModel):
        kind: str
        policy: str

    class AssetOutput(BaseModel):
        asset_id: str

    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="asset.resolve",
            input_model=AssetInput,
            output_model=AssetOutput,
            handler=lambda value: {"asset_id": value.kind},
        )
    )
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "Story",
            "source_prompt": prompt,
            "asset_policies": {"characters": "saved_only"},
            "tasks": [
                {
                    "id": "hero",
                    "kind": "asset.resolve",
                    "input": {
                        "kind": "character",
                        "policy": "generate_new",
                    },
                }
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    submitted = director.submit_prompt("A fox story", workflow_id="asset-policy")

    assert submitted.tasks[0].input == {
        "kind": "character",
        "policy": "saved_only",
    }


def test_asset_resolver_plan_rejects_unknown_asset_kind(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="asset.resolve",
            input_model=PromptInput,
            output_model=PlanOutput,
            handler=lambda value: {"plan_id": value.prompt},
        )
    )
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "Story",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "asset",
                    "kind": "asset.resolve",
                    "input": {"prompt": "unknown"},
                }
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    with pytest.raises(DirectorPlanningError, match="must declare kind"):
        director.submit_prompt("A story", workflow_id="bad-asset-kind")



def test_explicit_asset_policy_overrides_model_selected_defaults(tmp_path):
    prompt = "A fox story"
    director, _store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Fox Story",
            "source_prompt": value,
            "asset_policies": {
                "scenes": "mixed",
                "characters": "mixed",
                "props": "mixed",
                "objects": "mixed",
            },
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.plan",
                    "input": {"prompt": value},
                }
            ],
        },
    )

    submitted = director.submit_prompt(
        prompt,
        workflow_id="explicit-policies",
        asset_policies={
            "scenes": "saved_only",
            "characters": "generate_new",
            "props": "mixed",
            "objects": "saved_only",
        },
    )

    assert submitted.plan.asset_policies.scenes == "saved_only"
    assert submitted.plan.asset_policies.characters == "generate_new"
    assert submitted.plan.asset_policies.props == "mixed"
    assert submitted.plan.asset_policies.objects == "saved_only"


def test_invalid_explicit_asset_policy_is_rejected_before_persisting(tmp_path):
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Story",
            "source_prompt": value,
            "tasks": [{"id": "story", "kind": "story.plan", "input": {"prompt": value}}],
        },
    )

    with pytest.raises(DirectorPlanningError, match="Invalid asset sourcing policies"):
        director.submit_prompt(
            "A fox story",
            workflow_id="invalid-policies",
            asset_policies={"characters": "reuse_everything"},
        )
    assert store.list("invalid-policies") == []



def test_generated_asset_task_gets_deterministic_stable_id(tmp_path):
    prompt = "Create a fox story"
    plan = {
        "title": "Fox Story",
        "source_prompt": prompt,
        "asset_policies": {"characters": "generate_new"},
        "tasks": [
            {
                "id": "hero",
                "kind": "asset.resolve",
                "input": {"kind": "character", "name": "Mira"},
            }
        ],
    }

    def make_director(database):
        registry = SpecialistRegistry()

        class AssetInput(BaseModel):
            kind: str
            policy: str
            name: str
            stable_id: str

        registry.register(
            SpecialistCapability(
                kind="asset.resolve",
                input_model=AssetInput,
                output_model=PlanOutput,
                handler=lambda value: {"plan_id": value.stable_id},
            )
        )
        store = ProductionTaskGraphStore(database)
        return DirectorOrchestrator(
            planner=lambda _prompt: plan,
            task_store=store,
            dispatcher=ProductionTaskDispatcher(store, registry),
        )

    first = make_director(tmp_path / "first.sqlite3").submit_prompt(
        prompt, workflow_id="same-workflow"
    )
    second = make_director(tmp_path / "second.sqlite3").submit_prompt(
        prompt, workflow_id="same-workflow"
    )

    first_id = first.tasks[0].input["stable_id"]
    second_id = second.tasks[0].input["stable_id"]
    assert first_id == second_id
    assert first_id.startswith("asset_")



def test_scene_compose_receives_resolved_asset_dependency_outputs(tmp_path):
    class AssetInput(BaseModel):
        kind: str
        policy: str

    class AssetOutput(BaseModel):
        kind: str
        asset_id: str
        name: str
        version: int
        reused: bool
        payload: dict
        scene_id: str | None = None

    class SceneInput(BaseModel):
        story_id: str
        asset_policies: dict = {}
        resolved_assets: list[dict] = []

    class SceneOutput(BaseModel):
        received: list[dict]

    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="asset.resolve",
            input_model=AssetInput,
            output_model=AssetOutput,
            handler=lambda value: {
                "kind": value.kind,
                "asset_id": "prop:lantern",
                "name": "Lantern",
                "version": 2,
                "reused": True,
                "payload": {"id": "lantern", "name": "Lantern"},
                "scene_id": "opening",
            },
        )
    )
    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda value: {"received": value.resolved_assets},
        )
    )
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "Lantern story",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "lantern",
                    "kind": "asset.resolve",
                    "input": {"kind": "prop", "policy": "mixed"},
                },
                {
                    "id": "compose",
                    "kind": "scene.compose",
                    "input": {"story_id": "lantern-story"},
                    "dependencies": ["lantern"],
                },
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    submitted = director.submit_prompt("A lantern story", workflow_id="asset-placement")
    compose_task = next(task for task in submitted.tasks if task.id == "compose")
    assert compose_task.input["resolved_assets"][0]["payload"] == {
        "$task_output": {"task_id": "lantern", "path": "payload"}
    }
    dispatcher = director.dispatcher
    assert dispatcher.dispatch_ready("asset-placement")[0].status == "succeeded"
    result = dispatcher.dispatch_ready("asset-placement")[0]
    assert result.status == "succeeded"
    assert result.output["received"][0]["asset_id"] == "prop:lantern"
    assert result.output["received"][0]["scene_id"] == "opening"


def test_scene_compose_must_depend_on_every_resolved_asset(tmp_path):
    class AssetInput(BaseModel):
        kind: str
        policy: str
        name: str

    class AssetOutput(BaseModel):
        asset_id: str

    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(
        SpecialistCapability(
            kind="asset.resolve",
            input_model=AssetInput,
            output_model=AssetOutput,
            handler=lambda value: {"asset_id": value.name},
        )
    )
    registry.register(
        SpecialistCapability(
            kind="scene.compose",
            input_model=SceneInput,
            output_model=SceneOutput,
            handler=lambda value: {"scene_id": value.scene_prompt},
        )
    )
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "Lantern story",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "lantern",
                    "kind": "asset.resolve",
                    "input": {"kind": "prop", "name": "Lantern"},
                },
                {
                    "id": "compose",
                    "kind": "scene.compose",
                    "input": {"scene_prompt": "Forest"},
                },
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    with pytest.raises(DirectorPlanningError, match="depend on every asset.resolve"):
        director.submit_prompt("A fox finds a lantern", workflow_id="missing-asset-edge")
    assert store.list("missing-asset-edge") == []



@pytest.mark.parametrize(
    "tasks",
    [
        [
            {"id": "story", "kind": "story.generate", "input": {"prompt": "A fox story"}},
            {"id": "dialogue", "kind": "dialogue.generate", "input": {"prompt": "A fox story"}},
        ],
        [
            {"id": "story", "kind": "story.generate", "input": {"prompt": "A fox story"}},
            {
                "id": "dialogue",
                "kind": "dialogue.generate",
                "input": {"prompt": "A fox story"},
                "dependencies": ["story"],
            },
            {"id": "voice", "kind": "voice.assign", "input": {"prompt": "A fox story"}},
        ],
        [
            {"id": "story", "kind": "story.generate", "input": {"prompt": "A fox story"}},
            {
                "id": "dialogue",
                "kind": "dialogue.generate",
                "input": {"prompt": "A fox story"},
                "dependencies": ["story"],
            },
            {
                "id": "voice",
                "kind": "voice.assign",
                "input": {"prompt": "A fox story"},
                "dependencies": ["dialogue"],
            },
            {
                "id": "audio",
                "kind": "dialogue.synthesize",
                "input": {"prompt": "A fox story"},
            },
        ],
        [
            {"id": "scene", "kind": "scene.compose", "input": {"scene_prompt": "Forest"}},
            {"id": "render", "kind": "video.render", "input": {"prompt": "A fox story"}},
        ],
    ],
)
def test_director_rejects_missing_required_production_stage_dependency(tmp_path, tasks):
    prompt = "A fox story"
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Fox Story",
            "source_prompt": value,
            "tasks": tasks,
        },
    )

    with pytest.raises(DirectorPlanningError, match="must depend on every"):
        director.submit_prompt(prompt, workflow_id="missing-stage-edge")
    assert store.list("missing-stage-edge") == []


def test_video_render_must_wait_for_dialogue_synthesis(tmp_path):
    prompt = "A fox story"
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Fox Story",
            "source_prompt": value,
            "tasks": [
                {"id": "story", "kind": "story.generate", "input": {"prompt": value}},
                {
                    "id": "dialogue",
                    "kind": "dialogue.generate",
                    "input": {"prompt": value},
                    "dependencies": ["story"],
                },
                {
                    "id": "voice",
                    "kind": "voice.assign",
                    "input": {"prompt": value},
                    "dependencies": ["dialogue"],
                },
                {
                    "id": "audio",
                    "kind": "dialogue.synthesize",
                    "input": {"prompt": value},
                    "dependencies": ["voice"],
                },
                {
                    "id": "scene",
                    "kind": "scene.compose",
                    "input": {"scene_prompt": "Forest"},
                },
                {
                    "id": "render",
                    "kind": "video.render",
                    "input": {"prompt": value},
                    "dependencies": ["scene"],
                },
            ],
        },
    )

    with pytest.raises(DirectorPlanningError, match="dialogue.synthesize"):
        director.submit_prompt(prompt, workflow_id="render-before-audio")
    assert store.list("render-before-audio") == []



def test_silent_video_plan_can_render_without_dialogue_tasks(tmp_path):
    prompt = "A silent fox explores a forest"
    director, store = make_orchestrator(
        tmp_path,
        lambda value: {
            "title": "Silent Fox",
            "source_prompt": value,
            "tasks": [
                {
                    "id": "scene",
                    "kind": "scene.compose",
                    "input": {"scene_prompt": "Forest"},
                },
                {
                    "id": "render",
                    "kind": "video.render",
                    "input": {"prompt": value},
                    "dependencies": ["scene"],
                },
            ],
        },
    )

    submitted = director.submit_prompt(prompt, workflow_id="silent-fox")
    assert {task.id for task in submitted.tasks} == {"scene", "render"}
    assert store.list("silent-fox")



def test_world_builder_is_required_and_shared_with_assets_and_composition(tmp_path):
    class WorldInput(BaseModel):
        story_id: str

    class WorldOutput(BaseModel):
        story_id: str
        world_definition: dict

    class AssetInput(BaseModel):
        kind: str
        policy: str
        stable_id: str
        scene_id: str | None = None
        world_definition: dict

    class AssetOutput(BaseModel):
        kind: str
        asset_id: str
        name: str
        version: int
        reused: bool
        payload: dict
        scene_id: str | None = None

    class ComposeInput(BaseModel):
        story_id: str
        asset_policies: dict = {}
        resolved_assets: list[dict] = []
        world_definition: dict

    class ComposeOutput(BaseModel):
        story_id: str

    class StoryInput(BaseModel):
        prompt: str
        story_id: str
        scene_ids: list[str] = []

    class StoryOutput(BaseModel):
        story_id: str

    store = ProductionTaskGraphStore(tmp_path / "world-tasks.sqlite3")
    registry = SpecialistRegistry()
    registry.register(SpecialistCapability(
        kind="story.generate",
        input_model=StoryInput,
        output_model=StoryOutput,
        handler=lambda value: {"story_id": value.story_id},
    ))
    registry.register(SpecialistCapability(
        kind="world.build",
        input_model=WorldInput,
        output_model=WorldOutput,
        handler=lambda value: {
            "story_id": value.story_id,
            "world_definition": {"id": value.story_id},
        },
    ))
    registry.register(SpecialistCapability(
        kind="asset.resolve",
        input_model=AssetInput,
        output_model=AssetOutput,
        handler=lambda value: {
            "kind": value.kind,
            "asset_id": value.stable_id,
            "name": value.stable_id,
            "version": 1,
            "reused": False,
            "payload": {"id": value.stable_id},
            "scene_id": value.scene_id,
        },
    ))
    registry.register(SpecialistCapability(
        kind="scene.compose",
        input_model=ComposeInput,
        output_model=ComposeOutput,
        handler=lambda value: {"story_id": value.story_id},
    ))
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "World-bound story",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.generate",
                    "input": {
                        "prompt": prompt,
                        "story_id": "world-bound",
                        "scene_ids": ["opening"],
                    },
                },
                {
                    "id": "world",
                    "kind": "world.build",
                    "input": {
                        "story_id": {
                            "$task_output": {"task_id": "story", "path": "story_id"}
                        }
                    },
                    "dependencies": ["story"],
                },
                {
                    "id": "environment",
                    "kind": "asset.resolve",
                    "input": {
                        "kind": "scene",
                        "name": "Forest",
                        "stable_id": "forest",
                        "scene_id": "opening",
                    },
                    "dependencies": ["world"],
                },
                {
                    "id": "compose",
                    "kind": "scene.compose",
                    "input": {
                        "story_id": {
                            "$task_output": {"task_id": "story", "path": "story_id"}
                        }
                    },
                    "dependencies": ["story", "world", "environment"],
                },
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    submitted = director.submit_prompt(
        "A fox enters a winter forest.", workflow_id="world-bound-workflow"
    )
    tasks = {task.id: task for task in submitted.tasks}

    assert tasks["world"].dependencies == ("story",)
    assert tasks["environment"].input["world_definition"] == {
        "$task_output": {"task_id": "world", "path": "world_definition"}
    }
    assert tasks["compose"].input["world_definition"] == {
        "$task_output": {"task_id": "world", "path": "world_definition"}
    }
    assert tasks["compose"].input["resolved_assets"][0]["payload"] == {
        "$task_output": {"task_id": "environment", "path": "payload"}
    }


def test_world_builder_task_must_precede_asset_and_scene_work(tmp_path):
    class Input(BaseModel):
        story_id: str

    class Output(BaseModel):
        story_id: str

    store = ProductionTaskGraphStore(tmp_path / "missing-world-dependency.sqlite3")
    registry = SpecialistRegistry()
    for kind in ("story.generate", "world.build", "asset.resolve", "scene.compose"):
        registry.register(
            SpecialistCapability(
                kind=kind,
                input_model=Input,
                output_model=Output,
                handler=lambda value: {"story_id": value.story_id},
            )
        )
    director = DirectorOrchestrator(
        planner=lambda prompt: {
            "title": "Missing world edge",
            "source_prompt": prompt,
            "tasks": [
                {
                    "id": "story",
                    "kind": "story.generate",
                    "input": {"story_id": "missing-world"},
                },
                {
                    "id": "world",
                    "kind": "world.build",
                    "input": {
                        "story_id": {
                            "$task_output": {
                                "task_id": "story",
                                "path": "story_id",
                            }
                        }
                    },
                    "dependencies": ["story"],
                },
                {
                    "id": "asset",
                    "kind": "asset.resolve",
                    "input": {"story_id": "missing-world"},
                },
            ],
        },
        task_store=store,
        dispatcher=ProductionTaskDispatcher(store, registry),
    )

    with pytest.raises(DirectorPlanningError, match="must depend on world.build"):
        director.submit_prompt("A story", workflow_id="missing-world-edge")
    assert store.list("missing-world-edge") == []
