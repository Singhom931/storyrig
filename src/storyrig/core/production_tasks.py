from __future__ import annotations

import json
import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from storyrig.core.compat import UTC

ProductionTaskStatus = Literal[
    "queued", "running", "succeeded", "failed", "blocked", "cancelled"
]
_TASK_ID = re.compile(r"^[a-zA-Z0-9_-]{1,80}$")
_TASK_KIND = re.compile(r"^[a-zA-Z0-9_.-]{1,100}$")
_MAX_TASKS_PER_GRAPH = 100
_MAX_ATTEMPTS = 8
_MAX_JSON_BYTES = 1_000_000


class ProductionTaskError(ValueError):
    """Base error for persisted production task graph operations."""


class ProductionTaskNotFound(ProductionTaskError):
    """Raised when a task cannot be found in its workflow."""


class ProductionTaskConflict(ProductionTaskError):
    """Raised when a task transition or idempotency check conflicts."""


@dataclass(frozen=True, slots=True)
class ProductionTaskSpec:
    id: str
    kind: str
    input: dict[str, Any]
    dependencies: tuple[str, ...] = ()
    max_attempts: int = 3
    idempotency_key: str | None = None


@dataclass(frozen=True, slots=True)
class ProductionTask:
    id: str
    workflow_id: str
    kind: str
    input: dict[str, Any]
    dependencies: tuple[str, ...]
    status: ProductionTaskStatus
    attempts: int
    max_attempts: int
    output: dict[str, Any] | None
    error: str | None
    idempotency_key: str | None
    created_at: str
    updated_at: str


class ProductionTaskGraphStore:
    """SQLite-backed DAG state with atomic claims, bounded retries, and idempotency.

    This store owns task execution metadata only. Specialist implementations and
    generated artifacts remain owned by their respective domain services.
    """

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS production_tasks (
                    id TEXT NOT NULL,
                    workflow_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    input_json TEXT NOT NULL,
                    dependencies_json TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN (
                        'queued', 'running', 'succeeded', 'failed', 'blocked', 'cancelled'
                    )),
                    attempts INTEGER NOT NULL CHECK (attempts >= 0),
                    max_attempts INTEGER NOT NULL CHECK (max_attempts BETWEEN 1 AND 8),
                    output_json TEXT,
                    error TEXT,
                    idempotency_key TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY(workflow_id, id),
                    UNIQUE(workflow_id, idempotency_key)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_production_tasks_workflow "
                "ON production_tasks(workflow_id, created_at, id)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_production_tasks_ready "
                "ON production_tasks(workflow_id, status, created_at)"
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 15000")
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()

    @staticmethod
    def _json(value: Any, label: str) -> str:
        try:
            encoded = json.dumps(value, ensure_ascii=False, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise ProductionTaskError(f"{label} must be JSON serializable.") from exc
        if len(encoded.encode("utf-8")) > _MAX_JSON_BYTES:
            raise ProductionTaskError(f"{label} exceeds the 1 MiB limit.")
        return encoded

    @staticmethod
    def _validate_graph(tasks: list[ProductionTaskSpec]) -> None:
        if not tasks or len(tasks) > _MAX_TASKS_PER_GRAPH:
            raise ProductionTaskError("A task graph must contain between 1 and 100 tasks.")
        ids = [task.id for task in tasks]
        if len(ids) != len(set(ids)):
            raise ProductionTaskError("Task IDs must be unique within a graph.")
        known = set(ids)
        for task in tasks:
            if not _TASK_ID.fullmatch(task.id):
                raise ProductionTaskError(f"Invalid task ID: {task.id!r}.")
            if not _TASK_KIND.fullmatch(task.kind):
                raise ProductionTaskError(f"Invalid task kind: {task.kind!r}.")
            if not 1 <= task.max_attempts <= _MAX_ATTEMPTS:
                raise ProductionTaskError("Task max_attempts must be between 1 and 8.")
            if task.idempotency_key is not None and not 1 <= len(task.idempotency_key) <= 160:
                raise ProductionTaskError("Idempotency keys must contain 1 to 160 characters.")
            if len(task.dependencies) != len(set(task.dependencies)):
                raise ProductionTaskError(f"Task {task.id} has duplicate dependencies.")
            if task.id in task.dependencies:
                raise ProductionTaskError(f"Task {task.id} cannot depend on itself.")
            missing = set(task.dependencies) - known
            if missing:
                raise ProductionTaskError(
                    f"Task {task.id} references unknown dependencies: {', '.join(sorted(missing))}."
                )
        # Kahn's algorithm rejects cycles before any database writes occur.
        remaining = {task.id: set(task.dependencies) for task in tasks}
        ready = [task_id for task_id, deps in remaining.items() if not deps]
        visited = 0
        while ready:
            completed = ready.pop()
            visited += 1
            for task_id, deps in remaining.items():
                if completed in deps:
                    deps.remove(completed)
                    if not deps:
                        ready.append(task_id)
        if visited != len(tasks):
            raise ProductionTaskError("Task graph contains a dependency cycle.")

    @staticmethod
    def _from_row(row: sqlite3.Row) -> ProductionTask:
        return ProductionTask(
            id=row["id"],
            workflow_id=row["workflow_id"],
            kind=row["kind"],
            input=json.loads(row["input_json"]),
            dependencies=tuple(json.loads(row["dependencies_json"])),
            status=row["status"],
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
            output=json.loads(row["output_json"]) if row["output_json"] else None,
            error=row["error"],
            idempotency_key=row["idempotency_key"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def create_graph(
        self, workflow_id: str, tasks: list[ProductionTaskSpec]
    ) -> list[ProductionTask]:
        if not _TASK_ID.fullmatch(workflow_id):
            raise ProductionTaskError("Workflow ID must contain 1 to 80 safe characters.")
        self._validate_graph(tasks)
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            for task in tasks:
                existing = None
                if task.idempotency_key is not None:
                    existing = connection.execute(
                        "SELECT * FROM production_tasks "
                        "WHERE workflow_id = ? AND idempotency_key = ?",
                        (workflow_id, task.idempotency_key),
                    ).fetchone()
                if existing is not None:
                    same = (
                        existing["id"] == task.id
                        and existing["kind"] == task.kind
                        and existing["input_json"] == self._json(task.input, "Task input")
                        and existing["dependencies_json"] == self._json(
                            list(task.dependencies), "Task dependencies"
                        )
                        and existing["max_attempts"] == task.max_attempts
                    )
                    if not same:
                        raise ProductionTaskConflict(
                            f"Idempotency key {task.idempotency_key!r} was reused "
                            "with a different task definition."
                        )
                    continue
                connection.execute(
                    """
                    INSERT INTO production_tasks (
                        id, workflow_id, kind, input_json, dependencies_json,
                        status, attempts, max_attempts, idempotency_key,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, 'queued', 0, ?, ?, ?, ?)
                    """,
                    (
                        task.id,
                        workflow_id,
                        task.kind,
                        self._json(task.input, "Task input"),
                        self._json(list(task.dependencies), "Task dependencies"),
                        task.max_attempts,
                        task.idempotency_key,
                        now,
                        now,
                    ),
                )
            rows = connection.execute(
                "SELECT * FROM production_tasks WHERE workflow_id = ? "
                "ORDER BY created_at, id",
                (workflow_id,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def get(self, workflow_id: str, task_id: str) -> ProductionTask:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM production_tasks WHERE workflow_id = ? AND id = ?",
                (workflow_id, task_id),
            ).fetchone()
        if row is None:
            raise ProductionTaskNotFound(f"Task {task_id!r} was not found.")
        return self._from_row(row)

    def list(self, workflow_id: str) -> list[ProductionTask]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM production_tasks WHERE workflow_id = ? "
                "ORDER BY created_at, id",
                (workflow_id,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def claim_ready(
        self, workflow_id: str, *, limit: int = 1
    ) -> list[ProductionTask]:
        """Atomically claim tasks whose dependencies have all succeeded."""
        if not 1 <= limit <= 16:
            raise ProductionTaskError("Claim limit must be between 1 and 16.")
        now = self._now()
        claimed: list[str] = []
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            rows = connection.execute(
                """
                SELECT task.*
                FROM production_tasks AS task
                WHERE task.workflow_id = ?
                  AND task.status = 'queued'
                  AND task.attempts < task.max_attempts
                  AND NOT EXISTS (
                      SELECT 1
                      FROM json_each(task.dependencies_json) AS dependency
                      LEFT JOIN production_tasks AS parent
                        ON parent.workflow_id = task.workflow_id
                       AND parent.id = dependency.value
                      WHERE parent.status IS NULL OR parent.status != 'succeeded'
                  )
                ORDER BY task.created_at, task.id
                LIMIT ?
                """,
                (workflow_id, limit),
            ).fetchall()
            for row in rows:
                cursor = connection.execute(
                    """
                    UPDATE production_tasks
                    SET status = 'running', attempts = attempts + 1, error = NULL,
                        updated_at = ?
                    WHERE id = ? AND workflow_id = ? AND status = 'queued'
                    """,
                    (now, row["id"], workflow_id),
                )
                if cursor.rowcount == 1:
                    claimed.append(row["id"])
            if not claimed:
                return []
            placeholders = ",".join("?" for _ in claimed)
            result = connection.execute(
                f"SELECT * FROM production_tasks WHERE workflow_id = ? "
                f"AND id IN ({placeholders}) ORDER BY created_at, id",
                (workflow_id, *claimed),
            ).fetchall()
        return [self._from_row(row) for row in result]

    def complete(
        self, workflow_id: str, task_id: str, output: dict[str, Any]
    ) -> ProductionTask:
        output_json = self._json(output, "Task output")
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE production_tasks
                SET status = 'succeeded', output_json = ?, error = NULL, updated_at = ?
                WHERE workflow_id = ? AND id = ? AND status = 'running'
                """,
                (output_json, now, workflow_id, task_id),
            )
            if cursor.rowcount != 1:
                self._raise_transition_error(connection, workflow_id, task_id)
        return self.get(workflow_id, task_id)

    def fail(
        self,
        workflow_id: str,
        task_id: str,
        error: str,
        *,
        retryable: bool = True,
    ) -> ProductionTask:
        message = error.strip()[:2000] or "Task failed without an error message."
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT * FROM production_tasks WHERE workflow_id = ? AND id = ?",
                (workflow_id, task_id),
            ).fetchone()
            if row is None:
                raise ProductionTaskNotFound(f"Task {task_id!r} was not found.")
            if row["status"] != "running":
                raise ProductionTaskConflict(
                    f"Cannot fail task {task_id!r} from status {row['status']!r}."
                )
            retry = retryable and row["attempts"] < row["max_attempts"]
            status = "queued" if retry else "failed"
            connection.execute(
                "UPDATE production_tasks SET status = ?, error = ?, updated_at = ? "
                "WHERE workflow_id = ? AND id = ?",
                (status, message, now, workflow_id, task_id),
            )
            if not retry:
                self._block_descendants(connection, workflow_id, task_id, now)
        return self.get(workflow_id, task_id)

    @staticmethod
    def _block_descendants(
        connection: sqlite3.Connection, workflow_id: str, failed_task_id: str, now: str
    ) -> None:
        blocked = {failed_task_id}
        while True:
            rows = connection.execute(
                "SELECT id, dependencies_json FROM production_tasks "
                "WHERE workflow_id = ? AND status = 'queued'",
                (workflow_id,),
            ).fetchall()
            next_blocked = {
                row["id"]
                for row in rows
                if blocked.intersection(json.loads(row["dependencies_json"]))
            }
            if not next_blocked:
                return
            placeholders = ",".join("?" for _ in next_blocked)
            connection.execute(
                f"UPDATE production_tasks SET status = 'blocked', "
                f"error = 'A dependency failed.', updated_at = ? "
                f"WHERE workflow_id = ? AND id IN ({placeholders})",
                (now, workflow_id, *sorted(next_blocked)),
            )
            blocked.update(next_blocked)

    @staticmethod
    def _raise_transition_error(
        connection: sqlite3.Connection, workflow_id: str, task_id: str
    ) -> None:
        row = connection.execute(
            "SELECT status FROM production_tasks WHERE workflow_id = ? AND id = ?",
            (workflow_id, task_id),
        ).fetchone()
        if row is None:
            raise ProductionTaskNotFound(f"Task {task_id!r} was not found.")
        raise ProductionTaskConflict(
            f"Cannot complete task {task_id!r} from status {row['status']!r}."
        )

    def recover_interrupted(self, workflow_id: str | None = None) -> int:
        """Requeue interrupted work when attempts remain; terminally fail exhausted work."""
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            if workflow_id is None:
                rows = connection.execute(
                    "SELECT * FROM production_tasks WHERE status = 'running'"
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM production_tasks "
                    "WHERE workflow_id = ? AND status = 'running'",
                    (workflow_id,),
                ).fetchall()
            recovered = 0
            for row in rows:
                retry = row["attempts"] < row["max_attempts"]
                status = "queued" if retry else "failed"
                connection.execute(
                    "UPDATE production_tasks SET status = ?, error = ?, updated_at = ? "
                    "WHERE workflow_id = ? AND id = ?",
                    (
                        status,
                        "Worker restarted during task execution.",
                        now,
                        row["workflow_id"],
                        row["id"],
                    ),
                )
                recovered += 1
                if not retry:
                    self._block_descendants(connection, row["workflow_id"], row["id"], now)
            return recovered
