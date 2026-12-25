from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

DialogueJobStatus = Literal["queued", "running", "completed", "failed"]


class DialogueJobError(ValueError):
    """Base error for dialogue synthesis job operations."""


class DialogueJobNotFound(DialogueJobError):
    """Raised when a dialogue synthesis job does not exist."""


class DialogueJobConflict(DialogueJobError):
    """Raised when a dialogue synthesis job cannot change state."""


@dataclass(frozen=True, slots=True)
class DialogueSynthesisJob:
    id: str
    story_id: str
    status: DialogueJobStatus
    request: dict[str, Any]
    created_at: str
    updated_at: str
    completed_units: int
    total_units: int | None
    result: dict[str, Any] | None
    error: str | None

    @property
    def progress(self) -> float | None:
        if self.total_units is None:
            return None
        return self.completed_units / self.total_units


class DialogueSynthesisJobStore:
    """SQLite-backed dialogue synthesis job state with restart recovery."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS dialogue_synthesis_jobs (
                    id TEXT PRIMARY KEY,
                    story_id TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (
                        status IN ('queued', 'running', 'completed', 'failed')
                    ),
                    request_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    completed_units INTEGER NOT NULL DEFAULT 0
                        CHECK (completed_units >= 0),
                    total_units INTEGER CHECK (total_units IS NULL OR total_units > 0),
                    result_json TEXT,
                    error TEXT
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_dialogue_synthesis_jobs_created "
                "ON dialogue_synthesis_jobs(created_at DESC)"
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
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
    def _from_row(row: sqlite3.Row) -> DialogueSynthesisJob:
        return DialogueSynthesisJob(
            id=row["id"],
            story_id=row["story_id"],
            status=row["status"],
            request=json.loads(row["request_json"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_units=row["completed_units"],
            total_units=row["total_units"],
            result=json.loads(row["result_json"]) if row["result_json"] else None,
            error=row["error"],
        )

    def create(
        self, story_id: str, request: dict[str, Any], *, job_id: str | None = None
    ) -> DialogueSynthesisJob:
        if not story_id.strip() or len(story_id) > 128:
            raise DialogueJobError("Story ID must contain 1 to 128 characters.")
        try:
            payload = json.dumps(request, ensure_ascii=False, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise DialogueJobError(
                "Dialogue job request must be JSON serializable."
            ) from exc
        identifier = job_id or uuid4().hex
        now = self._now()
        try:
            with self._connection() as connection:
                connection.execute(
                    """
                    INSERT INTO dialogue_synthesis_jobs (
                        id, story_id, status, request_json, created_at, updated_at
                    ) VALUES (?, ?, 'queued', ?, ?, ?)
                    """,
                    (identifier, story_id, payload, now, now),
                )
        except sqlite3.IntegrityError as exc:
            raise DialogueJobConflict(
                "Dialogue synthesis job ID already exists."
            ) from exc
        return self.get(identifier)

    def get(self, job_id: str) -> DialogueSynthesisJob:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        if row is None:
            raise DialogueJobNotFound(
                f"Dialogue synthesis job '{job_id}' was not found."
            )
        return self._from_row(row)

    def list_queued(self, *, limit: int = 100) -> list[DialogueSynthesisJob]:
        if not 1 <= limit <= 100:
            raise DialogueJobError(
                "Queued dialogue job limit must be between 1 and 100."
            )
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE status = 'queued' "
                "ORDER BY created_at, id LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def list_recent(
        self, story_id: str, *, limit: int = 10
    ) -> list[DialogueSynthesisJob]:
        if not 1 <= limit <= 50:
            raise DialogueJobError("Dialogue job list limit must be between 1 and 50.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE story_id = ? "
                "ORDER BY created_at DESC, id LIMIT ?",
                (story_id, limit),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def claim(self, job_id: str) -> DialogueSynthesisJob:
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            cursor = connection.execute(
                "UPDATE dialogue_synthesis_jobs SET status = 'running', updated_at = ? "
                "WHERE id = ? AND status = 'queued'",
                (now, job_id),
            )
            if cursor.rowcount != 1:
                row = connection.execute(
                    "SELECT status FROM dialogue_synthesis_jobs WHERE id = ?", (job_id,)
                ).fetchone()
                if row is None:
                    raise DialogueJobNotFound(
                        f"Dialogue synthesis job '{job_id}' was not found."
                    )
                raise DialogueJobConflict(
                    f"Cannot claim dialogue synthesis job from status '{row['status']}'."
                )
            row = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(row)

    def update_progress(
        self, job_id: str, *, completed_units: int, total_units: int
    ) -> DialogueSynthesisJob:
        if total_units < 1 or completed_units < 0 or completed_units > total_units:
            raise DialogueJobError("Progress must satisfy 0 <= completed <= total.")
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                raise DialogueJobNotFound(f"Dialogue synthesis job '{job_id}' was not found.")
            if row["status"] != "running":
                raise DialogueJobConflict(
                    "Progress can only change while a job is running."
                )
            if completed_units < row["completed_units"]:
                raise DialogueJobConflict(
                    "Dialogue job progress cannot move backwards."
                )
            if row["total_units"] not in (None, total_units):
                raise DialogueJobConflict(
                    "Dialogue job total cannot change after it is set."
                )
            connection.execute(
                "UPDATE dialogue_synthesis_jobs SET completed_units = ?, "
                "total_units = ?, updated_at = ? WHERE id = ? AND status = 'running'",
                (completed_units, total_units, now, job_id),
            )
            updated = connection.execute(
                "SELECT * FROM dialogue_synthesis_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(updated)

    def complete(self, job_id: str, result: dict[str, Any]) -> DialogueSynthesisJob:
        payload = json.dumps(result, ensure_ascii=False, sort_keys=True)
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE dialogue_synthesis_jobs SET status = 'completed', "
                "result_json = ?, updated_at = ? WHERE id = ? AND status = 'running'",
                (payload, now, job_id),
            )
            if cursor.rowcount != 1:
                raise DialogueJobConflict("Only a running dialogue job can complete.")
        return self.get(job_id)

    def fail(self, job_id: str, error: str) -> DialogueSynthesisJob:
        if not error.strip():
            error = "Dialogue synthesis failed."
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE dialogue_synthesis_jobs SET status = 'failed', error = ?, "
                "updated_at = ? WHERE id = ? AND status = 'running'",
                (error[:2000], now, job_id),
            )
            if cursor.rowcount != 1:
                raise DialogueJobConflict("Only a running dialogue job can fail.")
        return self.get(job_id)

    def delete_queued(self, job_id: str) -> bool:
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM dialogue_synthesis_jobs WHERE id = ? AND status = 'queued'",
                (job_id,),
            )
        return cursor.rowcount == 1

    def recover_interrupted(self) -> int:
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE dialogue_synthesis_jobs SET status = 'failed', "
                "error = 'Worker stopped before completion; submit a new batch to resume.', "
                "updated_at = ? WHERE status = 'running'",
                (now,),
            )
        return cursor.rowcount
