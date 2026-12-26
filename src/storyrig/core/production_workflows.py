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

ProductionWorkflowStatus = Literal[
    "queued", "preparing", "awaiting_approval", "rendering", "completed", "failed"
]


class ProductionWorkflowError(ValueError):
    """Base error for production workflow state operations."""


class ProductionWorkflowNotFound(ProductionWorkflowError):
    """Raised when a production workflow does not exist."""


@dataclass(frozen=True, slots=True)
class ProductionWorkflow:
    id: str
    story_id: str
    status: ProductionWorkflowStatus
    stages: list[dict[str, Any]]
    render_job_id: str | None
    error: str | None
    created_at: str
    updated_at: str


class ProductionWorkflowStore:
    """Durable orchestration state; render artifacts remain owned by RenderJobStore."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS production_workflows (
                    id TEXT PRIMARY KEY,
                    story_id TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN (
                        'queued', 'preparing', 'awaiting_approval',
                        'rendering', 'completed', 'failed'
                    )),
                    stages_json TEXT NOT NULL,
                    render_job_id TEXT,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_production_workflows_story "
                "ON production_workflows(story_id, created_at DESC)"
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
    def _from_row(row: sqlite3.Row) -> ProductionWorkflow:
        return ProductionWorkflow(
            id=row["id"],
            story_id=row["story_id"],
            status=row["status"],
            stages=json.loads(row["stages_json"]),
            render_job_id=row["render_job_id"],
            error=row["error"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def create(
        self,
        story_id: str,
        *,
        generate_missing_backgrounds: bool = False,
        max_generated_images: int = 3,
        generate_missing_dialogue: bool = False,
    ) -> ProductionWorkflow:
        if not story_id.strip() or len(story_id) > 64:
            raise ProductionWorkflowError("Story ID must contain 1 to 64 characters.")
        if not 1 <= max_generated_images <= 10:
            raise ProductionWorkflowError("Maximum generated images must be between 1 and 10.")
        identifier = uuid4().hex
        now = self._now()
        stages = [
            {"id": "validate", "status": "queued"},
            {"id": "compose_scenes", "status": "queued"},
            {
                "id": "select_visual_assets",
                "status": "queued",
                "generate_missing_backgrounds": generate_missing_backgrounds,
                "max_generated_images": max_generated_images,
            },
            {"id": "generate_soundtrack", "status": "queued"},
            {"id": "generate_sound_effects", "status": "queued"},
            {
                "id": "author_dialogue",
                "status": "queued",
                "generate_missing_dialogue": generate_missing_dialogue,
            },
            {"id": "synthesize_dialogue", "status": "queued"},
            {"id": "check_audio", "status": "queued"},
            {"id": "approval_gate", "status": "queued"},
            {"id": "render_mp4", "status": "blocked"},
        ]
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO production_workflows (
                    id, story_id, status, stages_json, created_at, updated_at
                ) VALUES (?, ?, 'queued', ?, ?, ?)
                """,
                (identifier, story_id, json.dumps(stages), now, now),
            )
        return self.get(identifier)

    def get(self, workflow_id: str) -> ProductionWorkflow:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM production_workflows WHERE id = ?", (workflow_id,)
            ).fetchone()
        if row is None:
            raise ProductionWorkflowNotFound(
                f"Production workflow '{workflow_id}' was not found."
            )
        return self._from_row(row)

    def list_recent(self, story_id: str, *, limit: int = 20) -> list[ProductionWorkflow]:
        if not 1 <= limit <= 100:
            raise ProductionWorkflowError("Workflow list limit must be between 1 and 100.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM production_workflows WHERE story_id = ? "
                "ORDER BY created_at DESC LIMIT ?",
                (story_id, limit),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def list_by_status(self, status: ProductionWorkflowStatus) -> list[ProductionWorkflow]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM production_workflows WHERE status = ? "
                "ORDER BY created_at ASC",
                (status,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def update(
        self,
        workflow_id: str,
        *,
        status: ProductionWorkflowStatus | None = None,
        stage_updates: dict[str, dict[str, Any]] | None = None,
        render_job_id: str | None = None,
        error: str | None = None,
    ) -> ProductionWorkflow:
        current = self.get(workflow_id)
        stages = [dict(stage) for stage in current.stages]
        updates = stage_updates or {}
        for stage in stages:
            if stage["id"] in updates:
                stage.update(updates[stage["id"]])
        now = self._now()
        with self._connection() as connection:
            connection.execute(
                """
                UPDATE production_workflows
                SET status = ?, stages_json = ?, render_job_id = ?, error = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    status or current.status,
                    json.dumps(stages, ensure_ascii=False),
                    render_job_id if render_job_id is not None else current.render_job_id,
                    error,
                    now,
                    workflow_id,
                ),
            )
        return self.get(workflow_id)


    def claim_for_prepare(self, workflow_id: str) -> bool:
        """Atomically claim one queued workflow, excluding concurrent work for its story."""
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE production_workflows
                SET status = 'preparing', error = NULL, updated_at = ?
                WHERE id = ?
                  AND status = 'queued'
                  AND NOT EXISTS (
                      SELECT 1
                      FROM production_workflows AS active
                      WHERE active.story_id = production_workflows.story_id
                        AND active.status = 'preparing'
                  )
                """,
                (now, workflow_id),
            )
            if cursor.rowcount == 1:
                return True
            exists = connection.execute(
                "SELECT 1 FROM production_workflows WHERE id = ?",
                (workflow_id,),
            ).fetchone()
            if exists is None:
                raise ProductionWorkflowNotFound(
                    f"Production workflow '{workflow_id}' was not found."
                )
            return False

    def recover_interrupted(self) -> int:
        """Requeue interrupted preparation; preserve approval-waiting workflows."""
        now = self._now()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE production_workflows
                SET status = 'queued', error = 'Worker restarted during preparation.',
                    updated_at = ?
                WHERE status = 'preparing'
                """,
                (now,),
            )
            return cursor.rowcount
