from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal
from uuid import NAMESPACE_URL, uuid4, uuid5

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.core.production_tasks import (
    ProductionTask,
    ProductionTaskGraphStore,
    ProductionTaskSpec,
)
from storyrig.core.specialist_dispatcher import (
    DispatchResult,
    ProductionTaskDispatcher,
)


class AssetSourcingPolicies(BaseModel):
    """Independent asset reuse/generation choice for each visual category."""

    model_config = ConfigDict(extra="forbid")

    scenes: Literal["saved_only", "generate_new", "mixed"] = "mixed"
    characters: Literal["saved_only", "generate_new", "mixed"] = "mixed"
    props: Literal["saved_only", "generate_new", "mixed"] = "mixed"
    objects: Literal["saved_only", "generate_new", "mixed"] = "mixed"


class PlannedProductionTask(BaseModel):
    """One typed node in the Director's validated production task graph."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    kind: str = Field(min_length=1, max_length=100)
    input: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)
    max_attempts: int = Field(default=3, ge=1, le=8)


class DirectorProductionPlan(BaseModel):
    """Structured output contract returned by a prompt planner."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=160)
    source_prompt: str = Field(min_length=1, max_length=10_000)
    asset_policies: AssetSourcingPolicies = Field(default_factory=AssetSourcingPolicies)
    tasks: list[PlannedProductionTask] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_task_identity_and_dependencies(self) -> DirectorProductionPlan:
        task_ids = [task.id for task in self.tasks]
        if len(task_ids) != len(set(task_ids)):
            raise ValueError("Production task IDs must be unique.")
        known = set(task_ids)
        for task in self.tasks:
            if task.id in task.dependencies:
                raise ValueError(f"Task {task.id!r} cannot depend on itself.")
            unknown = sorted(set(task.dependencies) - known)
            if unknown:
                raise ValueError(
                    f"Task {task.id!r} has unknown dependencies: {', '.join(unknown)}."
                )
        return self


@dataclass(frozen=True, slots=True)
class SubmittedProduction:
    workflow_id: str
    plan: DirectorProductionPlan
    tasks: tuple[ProductionTask, ...]


@dataclass(frozen=True, slots=True)
class ProductionProgress:
    workflow_id: str
    total: int
    queued: int
    running: int
    succeeded: int
    failed: int
    blocked: int
    cancelled: int

    @property
    def completed_ratio(self) -> float:
        if self.total == 0:
            return 0.0
        return self.succeeded / self.total


class DirectorPlanningError(ValueError):
    """Raised when a planner returns an unsupported or invalid production plan."""


class DirectorOrchestrator:
    """Turn a prompt into a validated task graph and coordinate registered specialists.

    The planner is a replaceable boundary: it may be a model-backed Director or a
    deterministic planner in tests. Its output is treated as untrusted structured
    data and must pass the plan schema and capability checks before persistence.
    """

    def __init__(
        self,
        *,
        planner: Callable[[str], DirectorProductionPlan | dict[str, Any]],
        task_store: ProductionTaskGraphStore,
        dispatcher: ProductionTaskDispatcher,
    ) -> None:
        self.planner = planner
        self.task_store = task_store
        self.dispatcher = dispatcher

    def submit_prompt(
        self,
        prompt: str,
        *,
        workflow_id: str | None = None,
        asset_policies: AssetSourcingPolicies | dict[str, str] | None = None,
    ) -> SubmittedProduction:
        normalized_prompt = prompt.strip()
        if not normalized_prompt or len(normalized_prompt) > 10_000:
            raise DirectorPlanningError("Prompt must contain 1 to 10000 characters.")
        try:
            plan = DirectorProductionPlan.model_validate(self.planner(normalized_prompt))
        except Exception as exc:
            raise DirectorPlanningError(f"Director could not produce a valid plan: {exc}") from exc
        if plan.source_prompt.strip() != normalized_prompt:
            raise DirectorPlanningError(
                "Director plan source_prompt must match the submitted prompt."
            )

        if asset_policies is not None:
            try:
                selected_policies = AssetSourcingPolicies.model_validate(asset_policies)
            except Exception as exc:
                raise DirectorPlanningError(
                    f"Invalid asset sourcing policies: {exc}"
                ) from exc
            plan = plan.model_copy(update={"asset_policies": selected_policies})

        missing = sorted({
            task.kind
            for task in plan.tasks
            if self.dispatcher.specialists.get(task.kind) is None
        })
        if missing:
            raise DirectorPlanningError(
                "No registered specialist supports: " + ", ".join(missing)
            )

        asset_tasks = {
            task.id: task for task in plan.tasks if task.kind == "asset.resolve"
        }
        for compose_task in (
            task for task in plan.tasks if task.kind == "scene.compose"
        ):
            missing_asset_dependencies = sorted(
                set(asset_tasks) - set(compose_task.dependencies)
            )
            if missing_asset_dependencies:
                raise DirectorPlanningError(
                    "scene.compose tasks must depend on every asset.resolve task; "
                    "missing dependencies: " + ", ".join(missing_asset_dependencies)
                )
        world_tasks = [task for task in plan.tasks if task.kind == "world.build"]
        if (
            self.dispatcher.specialists.get("world.build") is not None
            and any(task.kind == "story.generate" for task in plan.tasks)
            and not world_tasks
        ):
            raise DirectorPlanningError(
                "Story production requires a world.build task."
            )
        if world_tasks:
            story_tasks = [task for task in plan.tasks if task.kind == "story.generate"]
            if len(world_tasks) != 1 or len(story_tasks) != 1:
                raise DirectorPlanningError(
                    "world.build requires exactly one world.build and story.generate task."
                )
            world_task = world_tasks[0]
            story_task = story_tasks[0]
            if story_task.id not in world_task.dependencies:
                raise DirectorPlanningError(
                    "world.build must depend on story.generate."
                )
            expected_story_reference = {
                "$task_output": {"task_id": story_task.id, "path": "story_id"}
            }
            if world_task.input.get("story_id") != expected_story_reference:
                raise DirectorPlanningError(
                    "world.build must use the story_id output from story.generate."
                )
            for task in plan.tasks:
                requires_world = task.kind in {"asset.resolve", "scene.compose"}
                if requires_world and world_task.id not in task.dependencies:
                    raise DirectorPlanningError(
                        f"{task.kind} task {task.id!r} must depend on world.build."
                    )

        # Validate the semantic production chain before any task is persisted.
        # A task graph can be acyclic yet still omit a required production stage.
        required_predecessors = {
            "dialogue.generate": ("story.generate",),
            "voice.assign": ("dialogue.generate",),
            "dialogue.synthesize": ("voice.assign",),
            "video.render": ("scene.compose",),
        }
        tasks_by_kind: dict[str, list[PlannedProductionTask]] = {}
        for task in plan.tasks:
            tasks_by_kind.setdefault(task.kind, []).append(task)
        for task in plan.tasks:
            required_kinds = required_predecessors.get(task.kind, ())
            for required_kind in required_kinds:
                candidates = tasks_by_kind.get(required_kind, [])
                if not candidates:
                    raise DirectorPlanningError(
                        f"{task.kind} task {task.id!r} requires a {required_kind} task."
                    )
                missing_predecessors = sorted(
                    candidate.id
                    for candidate in candidates
                    if candidate.id not in task.dependencies
                )
                if missing_predecessors:
                    raise DirectorPlanningError(
                        f"{task.kind} task {task.id!r} must depend on every "
                        f"{required_kind} task; missing dependencies: "
                        + ", ".join(missing_predecessors)
                    )
        synthesis_tasks = tasks_by_kind.get("dialogue.synthesize", [])
        if synthesis_tasks:
            for render_task in tasks_by_kind.get("video.render", []):
                missing_audio_dependencies = sorted(
                    task.id
                    for task in synthesis_tasks
                    if task.id not in render_task.dependencies
                )
                if missing_audio_dependencies:
                    raise DirectorPlanningError(
                        f"video.render task {render_task.id!r} must depend on every "
                        "dialogue.synthesize task; missing dependencies: "
                        + ", ".join(missing_audio_dependencies)
                    )

        scoped_assets = [
            task for task in asset_tasks.values() if task.input.get("scene_id")
        ]
        if scoped_assets:
            story_tasks = [
                task for task in plan.tasks if task.kind == "story.generate"
            ]
            if len(story_tasks) != 1:
                raise DirectorPlanningError(
                    "Scene-scoped assets require exactly one story.generate task."
                )
            planned_scene_ids = set(story_tasks[0].input.get("scene_ids", []))
            if not planned_scene_ids:
                raise DirectorPlanningError(
                    "story.generate must declare scene_ids when assets target specific scenes."
                )
            unknown_scene_ids = sorted({
                str(task.input["scene_id"])
                for task in scoped_assets
                if task.input["scene_id"] not in planned_scene_ids
            })
            if unknown_scene_ids:
                raise DirectorPlanningError(
                    "Scene-scoped assets target unknown planned scene IDs: "
                    + ", ".join(unknown_scene_ids)
                )

        identifier = workflow_id or uuid4().hex
        specs = []
        policy_fields = {
            "scene": "scenes",
            "character": "characters",
            "prop": "props",
            "object": "objects",
        }
        tasks_by_id = {task.id: task for task in plan.tasks}
        for task in plan.tasks:
            task_input = dict(task.input)
            if task.kind == "scene.compose":
                # Scene composition must receive the same user-selected policies as
                # standalone asset-resolution tasks; otherwise prompt-level choices
                # would be persisted but silently ignored by the production pipeline.
                task_input["asset_policies"] = plan.asset_policies.model_dump(mode="json")
                asset_dependencies = [
                    dependency_id
                    for dependency_id in task.dependencies
                    if dependency_id in tasks_by_id
                    and tasks_by_id[dependency_id].kind == "asset.resolve"
                ]
                task_input["resolved_assets"] = [
                    {
                        field: {
                            "$task_output": {
                                "task_id": dependency_id,
                                "path": field,
                            }
                        }
                        for field in (
                            "kind", "asset_id", "name", "version", "reused", "payload", "scene_id"
                        )
                    }
                    for dependency_id in asset_dependencies
                ]
            if task.kind in {"asset.resolve", "scene.compose"} and world_tasks:
                task_input["world_definition"] = {
                    "$task_output": {
                        "task_id": world_tasks[0].id,
                        "path": "world_definition",
                    }
                }
            if task.kind == "asset.resolve":
                asset_kind = task_input.get("kind")
                policy_field = (
                    policy_fields.get(asset_kind)
                    if isinstance(asset_kind, str)
                    else None
                )
                if policy_field is None:
                    raise DirectorPlanningError(
                        "asset.resolve tasks must declare kind as scene, character, "
                        "prop, or object."
                    )
                # The plan-level policy is authoritative; a model-generated task
                # cannot silently override the user's per-category sourcing choice.
                effective_policy = getattr(plan.asset_policies, policy_field)
                task_input["policy"] = effective_policy
                if effective_policy != "saved_only" and not task_input.get("stable_id"):
                    stable_suffix = uuid5(
                        NAMESPACE_URL, f"storyrig:{identifier}:{task.id}"
                    ).hex[:24]
                    task_input["stable_id"] = f"asset_{stable_suffix}"
            specs.append(
                ProductionTaskSpec(
                    id=task.id,
                    kind=task.kind,
                    input=task_input,
                    dependencies=tuple(task.dependencies),
                    max_attempts=task.max_attempts,
                    idempotency_key=f"{identifier}:{task.id}",
                )
            )
        try:
            tasks = self.task_store.create_graph(identifier, specs)
        except ValueError as exc:
            raise DirectorPlanningError(f"Director task graph was rejected: {exc}") from exc
        return SubmittedProduction(identifier, plan, tuple(tasks))

    def dispatch_ready(
        self, workflow_id: str, *, limit: int = 1
    ) -> list[DispatchResult]:
        return self.dispatcher.dispatch_ready(workflow_id, limit=limit)


    def run_until_quiescent(
        self, workflow_id: str, *, max_dispatches: int = 100
    ) -> list[DispatchResult]:
        """Dispatch dependency-ready work until no task is runnable or the bound is hit.

        Each dispatch claims one task so newly completed dependencies can unlock the
        next task immediately. The hard bound prevents a malformed specialist graph
        or repeatedly failing handler from creating an unbounded worker loop.
        """
        if not 1 <= max_dispatches <= 1000:
            raise ValueError("max_dispatches must be between 1 and 1000.")
        results: list[DispatchResult] = []
        for _ in range(max_dispatches):
            batch = self.dispatch_ready(workflow_id, limit=1)
            if not batch:
                break
            results.extend(batch)
        return results

    def progress(self, workflow_id: str) -> ProductionProgress:
        tasks = self.task_store.list(workflow_id)
        counts = {
            status: sum(task.status == status for task in tasks)
            for status in (
                "queued", "running", "succeeded", "failed", "blocked", "cancelled"
            )
        }
        return ProductionProgress(workflow_id=workflow_id, total=len(tasks), **counts)
