from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from storyrig.core.director import StoryBrief, StoryDraft


class DirectorStoreError(ValueError):
    """Base error for persistent story-director operations."""


class DirectorDraftNotFound(DirectorStoreError):
    """Raised when a persisted story draft does not exist."""


class DirectorDraftConflict(DirectorStoreError):
    """Raised when a draft is stale or has an incompatible state."""


@dataclass(frozen=True, slots=True)
class StoredDirectorDraft:
    story_id: str
    brief: dict[str, Any]
    draft: dict[str, Any]
    status: str
    version: int
    created_at: str
    updated_at: str
    approved_by: str | None
    approved_at: str | None


class DirectorDraftStore:
    """Durable SQLite story drafts with optimistic revisions and approval events."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_drafts (
                    story_id TEXT PRIMARY KEY,
                    brief_json TEXT NOT NULL,
                    draft_json TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('pending_approval', 'approved')),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    approved_by TEXT,
                    approved_at TEXT
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    event_type TEXT NOT NULL CHECK (
                        event_type IN ('created', 'updated', 'approved')
                    ),
                    actor TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    details_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_events_story "
                "ON director_events(story_id, event_id)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_drafts_updated "
                "ON director_drafts(updated_at DESC)"
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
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
    def _record(row: sqlite3.Row) -> StoredDirectorDraft:
        return StoredDirectorDraft(
            story_id=row["story_id"],
            brief=json.loads(row["brief_json"]),
            draft=json.loads(row["draft_json"]),
            status=row["status"],
            version=row["version"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            approved_by=row["approved_by"],
            approved_at=row["approved_at"],
        )

    @staticmethod
    def _event(
        connection: sqlite3.Connection,
        *,
        story_id: str,
        event_type: str,
        actor: str,
        version: int,
        created_at: str,
        details: dict[str, Any],
    ) -> None:
        connection.execute(
            """
            INSERT INTO director_events (
                story_id, event_type, actor, version, created_at, details_json
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (story_id, event_type, actor, version, created_at, json.dumps(details)),
        )

    def create(
        self,
        brief: StoryBrief,
        draft: StoryDraft,
        *,
        actor: str = "system",
    ) -> StoredDirectorDraft:
        if brief.story_id != draft.story_id:
            raise DirectorStoreError("Brief and draft story IDs must match.")
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        now = self._now()
        pending = draft.model_copy(update={"approval_status": "pending_approval"})
        with self._connection() as connection:
            try:
                connection.execute(
                    """
                    INSERT INTO director_drafts (
                        story_id, brief_json, draft_json, status, version,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, 'pending_approval', 1, ?, ?)
                    """,
                    (
                        brief.story_id,
                        brief.model_dump_json(),
                        pending.model_dump_json(),
                        now,
                        now,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise DirectorDraftConflict(
                    f"Story '{brief.story_id}' already exists."
                ) from exc
            self._event(
                connection,
                story_id=brief.story_id,
                event_type="created",
                actor=actor,
                version=1,
                created_at=now,
                details={"status": "pending_approval"},
            )
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (brief.story_id,),
            ).fetchone()
            return self._record(row)

    def get(self, story_id: str) -> StoredDirectorDraft:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            return self._record(row)

    def list(self, *, limit: int = 50) -> list[StoredDirectorDraft]:
        if not 1 <= limit <= 200:
            raise DirectorStoreError("List limit must be between 1 and 200.")
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM director_drafts ORDER BY updated_at DESC, story_id LIMIT ?",
                (limit,),
            ).fetchall()
            return [self._record(row) for row in rows]

    def update(
        self,
        story_id: str,
        brief: StoryBrief,
        draft: StoryDraft,
        *,
        expected_version: int,
        actor: str,
    ) -> StoredDirectorDraft:
        if brief.story_id != story_id or draft.story_id != story_id:
            raise DirectorStoreError("Path, brief, and draft story IDs must match.")
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if expected_version < 1:
            raise DirectorStoreError("expected_version must be at least 1.")
        now = self._now()
        pending = draft.model_copy(update={"approval_status": "pending_approval"})
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if row["status"] != "pending_approval":
                raise DirectorDraftConflict("Approved story drafts are immutable.")
            if row["version"] != expected_version:
                raise DirectorDraftConflict(
                    f"Stale draft version; current version is {row['version']}."
                )
            next_version = expected_version + 1
            result = connection.execute(
                """
                UPDATE director_drafts
                SET brief_json = ?, draft_json = ?, version = ?, updated_at = ?
                WHERE story_id = ? AND version = ? AND status = 'pending_approval'
                """,
                (
                    brief.model_dump_json(),
                    pending.model_dump_json(),
                    next_version,
                    now,
                    story_id,
                    expected_version,
                ),
            )
            if result.rowcount != 1:
                raise DirectorDraftConflict("Draft changed during update; reload it.")
            self._event(
                connection,
                story_id=story_id,
                event_type="updated",
                actor=actor,
                version=next_version,
                created_at=now,
                details={"previous_version": expected_version},
            )
            updated = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            return self._record(updated)

    def approve(
        self,
        story_id: str,
        *,
        expected_version: int,
        approved_by: str,
    ) -> StoredDirectorDraft:
        actor = approved_by.strip()
        if not actor:
            raise DirectorStoreError("approved_by must identify the human approver.")
        if expected_version < 1:
            raise DirectorStoreError("expected_version must be at least 1.")
        now = self._now()
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if row["status"] != "pending_approval":
                raise DirectorDraftConflict("Only pending story drafts can be approved.")
            if row["version"] != expected_version:
                raise DirectorDraftConflict(
                    f"Stale draft version; current version is {row['version']}."
                )
            draft = StoryDraft.model_validate_json(row["draft_json"]).model_copy(
                update={"approval_status": "approved"}
            )
            next_version = expected_version + 1
            result = connection.execute(
                """
                UPDATE director_drafts
                SET draft_json = ?, status = 'approved', version = ?,
                    updated_at = ?, approved_by = ?, approved_at = ?
                WHERE story_id = ? AND version = ? AND status = 'pending_approval'
                """,
                (
                    draft.model_dump_json(),
                    next_version,
                    now,
                    actor,
                    now,
                    story_id,
                    expected_version,
                ),
            )
            if result.rowcount != 1:
                raise DirectorDraftConflict("Draft changed during approval; reload it.")
            self._event(
                connection,
                story_id=story_id,
                event_type="approved",
                actor=actor,
                version=next_version,
                created_at=now,
                details={"previous_version": expected_version},
            )
            approved = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            return self._record(approved)

    def events(self, story_id: str) -> list[dict[str, Any]]:
        with self._connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if exists is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                """
                SELECT event_id, event_type, actor, version, created_at, details_json
                FROM director_events WHERE story_id = ? ORDER BY event_id
                """,
                (story_id,),
            ).fetchall()
            return [
                {
                    "event_id": row["event_id"],
                    "event_type": row["event_type"],
                    "actor": row["actor"],
                    "version": row["version"],
                    "created_at": row["created_at"],
                    "details": json.loads(row["details_json"]),
                }
                for row in rows
            ]
