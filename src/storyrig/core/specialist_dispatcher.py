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
            validated_input = capability.input_model.model_validate(task.input)
        except ValidationError as exc:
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
