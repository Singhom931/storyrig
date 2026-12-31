from __future__ import annotations

import json
import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from storyrig.core.compat import UTC
from storyrig.core.director_store import DirectorDraftConflict, DirectorDraftNotFound


class RevisionPlanNotFound(ValueError):
    """Raised when a persisted revision plan cannot be found."""


class RevisionPlanStore:
    """Durable, review-only revision proposals bound to a project snapshot."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_revision_plans (
                    revision_id TEXT PRIMARY KEY,
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    prompt TEXT NOT NULL,
                    project_version INTEGER NOT NULL CHECK (project_version >= 1),
                    context_versions_json TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('pending_review', 'superseded')),
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_revision_plans_story "
                "ON director_revision_plans(story_id, created_at DESC)"
            )

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 15000")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _record(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "revision_id": row["revision_id"],
            "story_id": row["story_id"],
            "prompt": row["prompt"],
            "project_version": row["project_version"],
            "context_versions": json.loads(row["context_versions_json"]),
            "plan": json.loads(row["plan_json"]),
            "status": row["status"],
            "created_at": row["created_at"],
            "applied": False,
        }

    def create(
        self,
        story_id: str,
        *,
        prompt: str,
        project_version: int,
        context_versions: dict[str, int],
        plan: dict[str, Any],
    ) -> dict[str, Any]:
        if not prompt.strip():
            raise ValueError("Revision prompt must not be empty.")
        revision_id = uuid.uuid4().hex
        now = datetime.now(UTC).isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            project = connection.execute(
                "SELECT version FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["version"] != project_version:
                raise DirectorDraftConflict(
                    "Project changed while the revision plan was being generated."
                )
            connection.execute(
                """
                INSERT INTO director_revision_plans (
                    revision_id, story_id, prompt, project_version,
                    context_versions_json, plan_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'pending_review', ?)
                """,
                (
                    revision_id,
                    story_id,
                    prompt,
                    project_version,
                    json.dumps(context_versions, ensure_ascii=False, sort_keys=True),
                    json.dumps(plan, ensure_ascii=False, sort_keys=True),
                    now,
                ),
            )
            row = connection.execute(
                "SELECT * FROM director_revision_plans WHERE revision_id = ?",
                (revision_id,),
            ).fetchone()
            return self._record(row)

    def get(self, story_id: str, revision_id: str) -> dict[str, Any]:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM director_revision_plans "
                "WHERE story_id = ? AND revision_id = ?",
                (story_id, revision_id),
            ).fetchone()
        if row is None:
            raise RevisionPlanNotFound(
                f"Revision plan '{revision_id}' was not found for story '{story_id}'."
            )
        return self._record(row)

    def list(self, story_id: str) -> list[dict[str, Any]]:
        with self._connection() as connection:
            project = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                "SELECT * FROM director_revision_plans "
                "WHERE story_id = ? ORDER BY created_at DESC, revision_id DESC",
                (story_id,),
            ).fetchall()
            return [self._record(row) for row in rows]
