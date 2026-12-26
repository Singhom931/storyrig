from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from storyrig.core.compat import UTC

RenderJobKind = Literal["zip", "mp4"]
RenderJobStatus = Literal["queued", "running", "completed", "failed", "cancelled"]


class RenderJobError(ValueError):
    """Base error for invalid render-job operations."""


class RenderJobNotFound(RenderJobError):
    """Raised when a requested render job does not exist."""


class RenderJobConflict(RenderJobError):
    """Raised when a job cannot make the requested state transition."""


@dataclass(frozen=True, slots=True)
class RenderJob:
    id: str
    kind: RenderJobKind
    status: RenderJobStatus
    request: dict[str, Any]
    created_at: str
    updated_at: str
    completed_units: int
    total_units: int | None
    result_path: str | None
    result_sha256: str | None
    result_size_bytes: int | None
    result: dict[str, Any] | None
    error: str | None
    cancel_requested: bool

    @property
    def progress(self) -> float | None:
        if self.total_units is None:
            return None
        return self.completed_units / self.total_units


class RenderJobStore:
    """Small SQLite-backed durable store for asynchronous render-job state.

    Each operation owns its connection so the store can safely be shared by
    FastAPI worker threads. The database path should point at persistent storage.
    """

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS render_jobs (
                    id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL CHECK (kind IN ('zip', 'mp4')),
                    status TEXT NOT NULL CHECK (
                        status IN ('queued', 'running', 'completed', 'failed', 'cancelled')
                    ),
                    request_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    completed_units INTEGER NOT NULL DEFAULT 0 CHECK (completed_units >= 0),
                    total_units INTEGER CHECK (total_units IS NULL OR total_units > 0),
                    result_path TEXT,
                    result_sha256 TEXT,
                    result_size_bytes INTEGER CHECK (
                        result_size_bytes IS NULL OR result_size_bytes >= 0
                    ),
                    result_json TEXT,
                    error TEXT,
                    cancel_requested INTEGER NOT NULL DEFAULT 0 CHECK (cancel_requested IN (0, 1))
                )
                """
            )
            schema = connection.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'render_jobs'"
            ).fetchone()["sql"]
            if "'cancelled'" not in schema:
                connection.execute("ALTER TABLE render_jobs RENAME TO render_jobs_legacy")
                connection.execute("""
                    CREATE TABLE render_jobs (
                        id TEXT PRIMARY KEY,
                        kind TEXT NOT NULL CHECK (kind IN ('zip', 'mp4')),
                        status TEXT NOT NULL CHECK (
                            status IN ('queued', 'running', 'completed', 'failed', 'cancelled')
                        ),
                        request_json TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        completed_units INTEGER NOT NULL DEFAULT 0 CHECK (completed_units >= 0),
                        total_units INTEGER CHECK (total_units IS NULL OR total_units > 0),
                        result_path TEXT,
                        result_sha256 TEXT,
                        result_size_bytes INTEGER CHECK (
                            result_size_bytes IS NULL OR result_size_bytes >= 0
                        ),
                        result_json TEXT,
                        error TEXT,
                        cancel_requested INTEGER NOT NULL DEFAULT 0 CHECK (
                            cancel_requested IN (0, 1)
                        )
                    )
                """)
                connection.execute("""
                    INSERT INTO render_jobs (
                        id, kind, status, request_json, created_at, updated_at,
                        completed_units, total_units, result_path, result_sha256,
                        result_size_bytes, error, cancel_requested
                    )
                    SELECT id, kind, status, request_json, created_at, updated_at,
                        completed_units, total_units, result_path, result_sha256,
                        result_size_bytes, error, 0
                    FROM render_jobs_legacy
                """)
                connection.execute("DROP TABLE render_jobs_legacy")
            columns = {
                row["name"] for row in connection.execute("PRAGMA table_info(render_jobs)")
            }
            if "result_json" not in columns:
                connection.execute("ALTER TABLE render_jobs ADD COLUMN result_json TEXT")
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_render_jobs_created "
                "ON render_jobs(created_at DESC)"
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
    def _from_row(row: sqlite3.Row) -> RenderJob:
        return RenderJob(
            id=row["id"],
            kind=row["kind"],
            status=row["status"],
            request=json.loads(row["request_json"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_units=row["completed_units"],
            total_units=row["total_units"],
            result_path=row["result_path"],
            result_sha256=row["result_sha256"],
            result_size_bytes=row["result_size_bytes"],
            result=(json.loads(row["result_json"]) if row["result_json"] else None),
            error=row["error"],
            cancel_requested=bool(row["cancel_requested"]),
        )

    def create(
        self,
        kind: RenderJobKind,
        request: dict[str, Any],
        *,
        job_id: str | None = None,
    ) -> RenderJob:
        if kind not in ("zip", "mp4"):
            raise RenderJobError("Render job kind must be 'zip' or 'mp4'.")
        identifier = job_id or uuid4().hex
        if not identifier or len(identifier) > 128:
            raise RenderJobError("Render job ID must contain 1 to 128 characters.")
        try:
            request_json = json.dumps(request, ensure_ascii=False, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise RenderJobError("Render job request must be JSON serializable.") from exc
        now = self._now()
        try:
            with self._connection() as connection:
                connection.execute(
                    """
                    INSERT INTO render_jobs (
                        id, kind, status, request_json, created_at, updated_at
                    ) VALUES (?, ?, 'queued', ?, ?, ?)
                    """,
                    (identifier, kind, request_json, now, now),
                )
        except sqlite3.IntegrityError as exc:
            raise RenderJobConflict(f"Render job '{identifier}' already exists.") from exc
        return self.get(identifier)

    def get(self, job_id: str) -> RenderJob:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        if row is None:
            raise RenderJobNotFound(f"Render job '{job_id}' was not found.")
        return self._from_row(row)

    def list_recent(self, *, limit: int = 20) -> list[RenderJob]:
        if not 1 <= limit <= 100:
            raise RenderJobError("Render job list limit must be between 1 and 100.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM render_jobs ORDER BY created_at DESC, id LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def list_queued(self, *, limit: int = 100) -> list[RenderJob]:
        if not 1 <= limit <= 100:
            raise RenderJobError("Render job list limit must be between 1 and 100.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM render_jobs WHERE status = 'queued' "
                "ORDER BY created_at, id LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def delete_queued(self, job_id: str) -> bool:
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM render_jobs WHERE id = ? AND status = 'queued'",
                (job_id,),
            )
        return cursor.rowcount == 1

    def claim(self, job_id: str) -> RenderJob:
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            cursor = connection.execute(
                """
                UPDATE render_jobs SET status = 'running', updated_at = ?
                WHERE id = ? AND status = 'queued'
                """,
                (now, job_id),
            )
            if cursor.rowcount != 1:
                self._raise_transition_error(connection, job_id, "claim")
            row = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(row)

    def update_progress(
        self, job_id: str, *, completed_units: int, total_units: int
    ) -> RenderJob:
        if total_units < 1 or completed_units < 0 or completed_units > total_units:
            raise RenderJobError("Progress must satisfy 0 <= completed_units <= total_units.")
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                raise RenderJobNotFound(f"Render job '{job_id}' was not found.")
            if row["status"] != "running":
                raise RenderJobConflict("Progress can only be updated while a job is running.")
            if completed_units < row["completed_units"]:
                raise RenderJobConflict("Render job progress cannot move backwards.")
            if row["total_units"] not in (None, total_units):
                raise RenderJobConflict("Render job total_units cannot change after it is set.")
            connection.execute(
                """
                UPDATE render_jobs
                SET completed_units = ?, total_units = ?, updated_at = ?
                WHERE id = ? AND status = 'running'
                """,
                (completed_units, total_units, now, job_id),
            )
            updated = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(updated)

    def complete(
        self,
        job_id: str,
        *,
        result_path: str,
        result_sha256: str,
        result_size_bytes: int,
        result_data: dict[str, Any] | None = None,
    ) -> RenderJob:
        if not result_path or not result_sha256 or result_size_bytes < 0:
            raise RenderJobError("Completed jobs require result metadata.")
        try:
            result_json = (
                json.dumps(result_data, ensure_ascii=False, sort_keys=True)
                if result_data is not None
                else None
            )
        except (TypeError, ValueError) as exc:
            raise RenderJobError("Render job result must be JSON serializable.") from exc
        return self._finish(
            job_id,
            status="completed",
            result_path=result_path,
            result_sha256=result_sha256,
            result_size_bytes=result_size_bytes,
            result_json=result_json,
            error=None,
        )

    def fail(self, job_id: str, *, error: str) -> RenderJob:
        if not error.strip():
            raise RenderJobError("Failed jobs require a non-empty error message.")
        return self._finish(
            job_id,
            status="failed",
            result_path=None,
            result_sha256=None,
            result_size_bytes=None,
            result_json=None,
            error=error[:2000],
        )

    def _finish(
        self,
        job_id: str,
        *,
        status: Literal["completed", "failed"],
        result_path: str | None,
        result_sha256: str | None,
        result_size_bytes: int | None,
        result_json: str | None,
        error: str | None,
    ) -> RenderJob:
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            cursor = connection.execute(
                """
                UPDATE render_jobs
                SET status = ?, result_path = ?, result_sha256 = ?,
                    result_size_bytes = ?, result_json = ?, error = ?, updated_at = ?
                WHERE id = ? AND status = 'running' AND cancel_requested = 0
                """,
                (
                    status,
                    result_path,
                    result_sha256,
                    result_size_bytes,
                    result_json,
                    error,
                    now,
                    job_id,
                ),
            )
            if cursor.rowcount != 1:
                self._raise_transition_error(connection, job_id, status)
            row = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(row)

    @staticmethod
    def _raise_transition_error(
        connection: sqlite3.Connection, job_id: str, action: str
    ) -> None:
        row = connection.execute(
            "SELECT status FROM render_jobs WHERE id = ?", (job_id,)
        ).fetchone()
        if row is None:
            raise RenderJobNotFound(f"Render job '{job_id}' was not found.")
        raise RenderJobConflict(
            f"Cannot {action} render job '{job_id}' from status '{row['status']}'."
        )

    def request_cancel(self, job_id: str) -> RenderJob:
        """Cancel queued work immediately or flag a running worker to stop cooperatively."""
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT status FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                raise RenderJobNotFound(f"Render job '{job_id}' was not found.")
            if row["status"] == "queued":
                connection.execute(
                    "UPDATE render_jobs SET status = 'cancelled', "
                    "error = 'Cancelled before execution.', updated_at = ? "
                    "WHERE id = ? AND status = 'queued'",
                    (now, job_id),
                )
            elif row["status"] == "running":
                connection.execute(
                    "UPDATE render_jobs SET cancel_requested = 1, updated_at = ? "
                    "WHERE id = ? AND status = 'running'",
                    (now, job_id),
                )
            else:
                raise RenderJobConflict(
                    f"Cannot cancel render job '{job_id}' from status '{row['status']}'."
                )
            updated = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(updated)

    def cancellation_requested(self, job_id: str) -> bool:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT cancel_requested FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        if row is None:
            raise RenderJobNotFound(f"Render job '{job_id}' was not found.")
        return bool(row["cancel_requested"])

    def mark_cancelled(self, job_id: str) -> RenderJob:
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            cursor = connection.execute(
                "UPDATE render_jobs SET status = 'cancelled', "
                "error = 'Cancellation requested.', result_path = NULL, "
                "result_sha256 = NULL, result_size_bytes = NULL, updated_at = ? "
                "WHERE id = ? AND status = 'running' AND cancel_requested = 1",
                (now, job_id),
            )
            if cursor.rowcount != 1:
                self._raise_transition_error(connection, job_id, "cancel")
            row = connection.execute(
                "SELECT * FROM render_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return self._from_row(row)


    def list_expired_completed(
        self, *, before: str, limit: int = 1000
    ) -> list[RenderJob]:
        """List completed jobs whose artifacts have passed the retention cutoff."""
        if not 1 <= limit <= 10000:
            raise RenderJobError("Expired render job limit must be between 1 and 10000.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM render_jobs WHERE status = 'completed' "
                "AND updated_at < ? ORDER BY updated_at, id LIMIT ?",
                (before, limit),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def delete_completed(self, job_id: str) -> bool:
        """Delete a completed job record after its artifact has been removed."""
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM render_jobs WHERE id = ? AND status = 'completed'",
                (job_id,),
            )
        return cursor.rowcount == 1

    def recover_interrupted(self, *, reason: str = "Worker stopped before completion.") -> int:
        """Mark jobs left running by a prior process as failed during startup."""
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE render_jobs
                SET status = CASE
                        WHEN cancel_requested = 1 THEN 'cancelled'
                        ELSE 'failed'
                    END,
                    error = CASE
                        WHEN cancel_requested = 1 THEN 'Cancellation requested before restart.'
                        ELSE ?
                    END,
                    updated_at = ?
                WHERE status = 'running'
                """,
                (reason[:2000], self._now()),
            )
        return cursor.rowcount
