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
    """Durable revision proposals and explicit approval records."""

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
                """
                CREATE TABLE IF NOT EXISTS director_revision_approvals (
                    revision_id TEXT PRIMARY KEY
                        REFERENCES director_revision_plans(revision_id),
                    story_id TEXT NOT NULL,
                    approved_at TEXT NOT NULL,
                    context_versions_json TEXT NOT NULL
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
    def _select_sql() -> str:
        return (
            "SELECT plan.*, approval.approved_at, "
            "approval.context_versions_json AS approval_context_versions_json "
            "FROM director_revision_plans AS plan "
            "LEFT JOIN director_revision_approvals AS approval "
            "ON approval.revision_id = plan.revision_id "
        )

    @staticmethod
    def _record(row: sqlite3.Row) -> dict[str, Any]:
        approved_at = row["approved_at"]
        approval_versions = row["approval_context_versions_json"]
        return {
            "revision_id": row["revision_id"],
            "story_id": row["story_id"],
            "prompt": row["prompt"],
            "project_version": row["project_version"],
            "context_versions": json.loads(row["context_versions_json"]),
            "plan": json.loads(row["plan_json"]),
            "status": "approved" if approved_at else row["status"],
            "created_at": row["created_at"],
            "approved_at": approved_at,
            "approval_context_versions": (
                json.loads(approval_versions) if approval_versions else None
            ),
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
                self._select_sql() + "WHERE plan.revision_id = ?",
                (revision_id,),
            ).fetchone()
            return self._record(row)

    def approve(
        self,
        story_id: str,
        revision_id: str,
        *,
        expected_project_version: int,
        context_versions: dict[str, int],
    ) -> dict[str, Any]:
        now = datetime.now(UTC).isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                self._select_sql()
                + "WHERE plan.story_id = ? AND plan.revision_id = ?",
                (story_id, revision_id),
            ).fetchone()
            if row is None:
                raise RevisionPlanNotFound(
                    f"Revision plan '{revision_id}' was not found for story '{story_id}'."
                )
            project = connection.execute(
                "SELECT version FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["version"] != expected_project_version:
                raise DirectorDraftConflict(
                    "Project changed. Reload it before approving this revision."
                )
            if row["project_version"] != expected_project_version:
                raise DirectorDraftConflict(
                    "Revision plan was created for a different project version."
                )
            planned_versions = json.loads(row["context_versions_json"])
            if planned_versions != context_versions:
                raise DirectorDraftConflict(
                    "Project artifacts changed. Re-plan before approving this revision."
                )
            if row["approved_at"]:
                return self._record(row)
            if row["status"] != "pending_review":
                raise DirectorDraftConflict(
                    f"Revision plan cannot be approved from status {row['status']!r}."
                )
            connection.execute(
                """
                INSERT INTO director_revision_approvals (
                    revision_id, story_id, approved_at, context_versions_json
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    revision_id,
                    story_id,
                    now,
                    json.dumps(context_versions, ensure_ascii=False, sort_keys=True),
                ),
            )
            approved = connection.execute(
                self._select_sql() + "WHERE plan.revision_id = ?",
                (revision_id,),
            ).fetchone()
            return self._record(approved)

    def get(self, story_id: str, revision_id: str) -> dict[str, Any]:
        with self._connection() as connection:
            row = connection.execute(
                self._select_sql()
                + "WHERE plan.story_id = ? AND plan.revision_id = ?",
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
                self._select_sql()
                + "WHERE plan.story_id = ? "
                "ORDER BY plan.created_at DESC, plan.revision_id DESC",
                (story_id,),
            ).fetchall()
            return [self._record(row) for row in rows]
