from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ValidationError

from storyrig.core.production_tasks import (
    ProductionTask,
    ProductionTaskGraphStore,
)


class SpecialistError(ValueError):
    """Base error for specialist registration and dispatch."""


class SpecialistNotFound(SpecialistError):
    """Raised when a task kind has no registered specialist."""


@dataclass(frozen=True, slots=True)
class SpecialistCapability:
    """Validated input/output contract and handler for one task kind."""

    kind: str
    input_model: type[BaseModel]
    output_model: type[BaseModel]
    handler: Callable[[BaseModel], BaseModel | dict[str, Any]]


@dataclass(frozen=True, slots=True)
class DispatchResult:
    task_id: str
    kind: str
    status: str
    attempts: int
    output: dict[str, Any] | None = None
    error: str | None = None


class SpecialistRegistry:
    """Explicit allowlist of specialist capabilities available to the Director."""

    def __init__(self) -> None:
        self._capabilities: dict[str, SpecialistCapability] = {}

    def register(self, capability: SpecialistCapability) -> None:
        kind = capability.kind.strip()
        if not kind or len(kind) > 100:
            raise SpecialistError("Specialist task kind must contain 1 to 100 characters.")
        if kind != capability.kind:
            raise SpecialistError("Specialist task kind cannot contain surrounding whitespace.")
        if kind in self._capabilities:
            raise SpecialistError(f"Specialist {kind!r} is already registered.")
        self._capabilities[kind] = capability

    def get(self, kind: str) -> SpecialistCapability | None:
        return self._capabilities.get(kind)

    def kinds(self) -> tuple[str, ...]:
        return tuple(sorted(self._capabilities))


def _resolve_task_output_references(
    value: Any,
    *,
    workflow_id: str,
    task: ProductionTask,
    store: ProductionTaskGraphStore,
) -> Any:
    """Resolve explicit references to successful direct-dependency outputs."""
    if isinstance(value, dict):
        if "$task_output" in value:
            if set(value) != {"$task_output"}:
                raise ValueError("Task output references cannot include extra keys.")
            reference = value["$task_output"]
            if not isinstance(reference, dict) or set(reference) != {"task_id", "path"}:
                raise ValueError(
                    "Task output references require exactly task_id and path."
                )
            task_id = reference["task_id"]
            path = reference["path"]
            if not isinstance(task_id, str) or task_id not in task.dependencies:
                raise ValueError(
                    "Task output references must target a declared direct dependency."
                )
            if not isinstance(path, str) or not path or len(path) > 240:
                raise ValueError("Task output reference path must be a non-empty string.")
            dependency = store.get(workflow_id, task_id)
            if dependency.status != "succeeded" or dependency.output is None:
                raise ValueError("Referenced dependency output is not available.")
            resolved: Any = dependency.output
            for segment in path.split("."):
                if not segment or not isinstance(resolved, dict) or segment not in resolved:
                    raise ValueError(
                        f"Task output reference path {path!r} does not exist."
                    )
                resolved = resolved[segment]
            return resolved
        return {
            key: _resolve_task_output_references(
                item, workflow_id=workflow_id, task=task, store=store
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        resolved_items = []
        for item in value:
            resolved_item = _resolve_task_output_references(
                item, workflow_id=workflow_id, task=task, store=store
            )
            # A task-output reference used as an array element is an expansion:
            # splice the referenced array into the containing input array instead
            # of producing an unintended nested list.
            if (
                isinstance(item, dict)
                and "$task_output" in item
                and isinstance(resolved_item, list)
            ):
                resolved_items.extend(resolved_item)
            else:
                resolved_items.append(resolved_item)
        return resolved_items
    return value


class ProductionTaskDispatcher:
    """Run claimed tasks only through explicitly registered, schema-checked handlers.

    The dispatcher contains no model/tool execution of its own. A Director may
    choose tasks and capabilities, while this boundary validates their contracts,
    records outputs, and delegates retry policy to the durable task store.
    """

    def __init__(
        self, store: ProductionTaskGraphStore, specialists: SpecialistRegistry
    ) -> None:
        self.store = store
        self.specialists = specialists

    def dispatch_ready(
        self, workflow_id: str, *, limit: int = 1
    ) -> list[DispatchResult]:
        claimed = self.store.claim_ready(workflow_id, limit=limit)
        results: list[DispatchResult] = []
        for task in claimed:
            results.append(self._dispatch_one(workflow_id, task))
        return results

    def _dispatch_one(
        self, workflow_id: str, task: ProductionTask
    ) -> DispatchResult:
        capability = self.specialists.get(task.kind)
        if capability is None:
            failed = self.store.fail(
                workflow_id,
                task.id,
                f"No specialist is registered for task kind {task.kind!r}.",
                retryable=False,
            )
            return self._result(failed)

        try:
            resolved_input = _resolve_task_output_references(
                task.input,
                workflow_id=workflow_id,
                task=task,
                store=self.store,
            )
            validated_input = capability.input_model.model_validate(resolved_input)
        except (ValidationError, ValueError) as exc:
            failed = self.store.fail(
                workflow_id,
                task.id,
                f"Specialist input validation failed: {exc}",
                retryable=False,
            )
            return self._result(failed)

        try:
            raw_output = capability.handler(validated_input)
        except Exception as exc:
            failed = self.store.fail(
                workflow_id,
                task.id,
                f"Specialist execution failed: {type(exc).__name__}: {exc}",
                retryable=True,
            )
            return self._result(failed)

        try:
            validated_output = capability.output_model.model_validate(raw_output)
        except ValidationError as exc:
            failed = self.store.fail(
                workflow_id,
                task.id,
                f"Specialist output validation failed: {exc}",
                retryable=False,
            )
            return self._result(failed)

        output = validated_output.model_dump(mode="json")
        completed = self.store.complete(workflow_id, task.id, output)
        return self._result(completed)

    @staticmethod
    def _result(task: ProductionTask) -> DispatchResult:
        return DispatchResult(
            task_id=task.id,
            kind=task.kind,
            status=task.status,
            attempts=task.attempts,
            output=task.output,
            error=task.error,
        )
