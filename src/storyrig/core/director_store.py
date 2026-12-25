from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from storyrig.animation.timeline import AnimationTimeline
from storyrig.core.compat import UTC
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
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    brief_json TEXT NOT NULL,
                    draft_json TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('pending_approval', 'approved')),
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (story_id, version)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_revisions_story "
                "ON director_revisions(story_id, version DESC)"
            )
            connection.execute(
                """
                INSERT INTO director_revisions (
                    story_id, version, brief_json, draft_json, status, created_at
                )
                SELECT d.story_id, d.version, d.brief_json, d.draft_json,
                       d.status, d.updated_at
                FROM director_drafts AS d
                WHERE NOT EXISTS (
                    SELECT 1 FROM director_revisions AS r
                    WHERE r.story_id = d.story_id
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_timelines (
                    story_id TEXT PRIMARY KEY REFERENCES director_drafts(story_id),
                    timeline_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_timeline_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    timeline_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    PRIMARY KEY (story_id, version)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_timeline_revisions_story "
                "ON director_timeline_revisions(story_id, version DESC)"
            )
            connection.execute(
                """
                INSERT INTO director_timeline_revisions (
                    story_id, version, timeline_json, created_at, actor
                )
                SELECT t.story_id, t.version, t.timeline_json, t.updated_at, 'migration'
                FROM director_timelines AS t
                WHERE NOT EXISTS (
                    SELECT 1 FROM director_timeline_revisions AS r
                    WHERE r.story_id = t.story_id
                )
                """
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

    def _snapshot(
        self,
        connection: sqlite3.Connection,
        *,
        story_id: str,
        version: int,
        brief_json: str,
        draft_json: str,
        status: str,
        created_at: str,
    ) -> None:
        connection.execute(
            """
            INSERT INTO director_revisions (
                story_id, version, brief_json, draft_json, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (story_id, version, brief_json, draft_json, status, created_at),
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
            self._snapshot(
                connection,
                story_id=brief.story_id,
                version=1,
                brief_json=brief.model_dump_json(),
                draft_json=pending.model_dump_json(),
                status="pending_approval",
                created_at=now,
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

    def list(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        status: str | None = None,
        query: str | None = None,
    ) -> list[StoredDirectorDraft]:
        if not 1 <= limit <= 200:
            raise DirectorStoreError("List limit must be between 1 and 200.")
        if offset < 0:
            raise DirectorStoreError("List offset must not be negative.")
        if status not in (None, "pending_approval", "approved"):
            raise DirectorStoreError("Status must be pending_approval or approved.")
        normalized_query = (query or "").strip()
        if len(normalized_query) > 120:
            raise DirectorStoreError("Search query must be 120 characters or fewer.")

        clauses: list[str] = []
        parameters: list[Any] = []
        if status is not None:
            clauses.append("status = ?")
            parameters.append(status)
        if normalized_query:
            clauses.append(
                "(instr(lower(story_id), lower(?)) > 0 "
                "OR instr(lower(json_extract(brief_json, '$.title')), lower(?)) > 0 "
                "OR instr(lower(json_extract(draft_json, '$.title')), lower(?)) > 0)"
            )
            parameters.extend([normalized_query, normalized_query, normalized_query])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        parameters.extend([limit, offset])
        with self._connection() as connection:
            rows = connection.execute(
                f"""
                SELECT * FROM director_drafts
                {where}
                ORDER BY updated_at DESC, story_id
                LIMIT ? OFFSET ?
                """,
                parameters,
            ).fetchall()
            return [self._record(row) for row in rows]

    def count(self, *, status: str | None = None, query: str | None = None) -> int:
        if status not in (None, "pending_approval", "approved"):
            raise DirectorStoreError("Status must be pending_approval or approved.")
        normalized_query = (query or "").strip()
        if len(normalized_query) > 120:
            raise DirectorStoreError("Search query must be 120 characters or fewer.")
        clauses: list[str] = []
        parameters: list[Any] = []
        if status is not None:
            clauses.append("status = ?")
            parameters.append(status)
        if normalized_query:
            clauses.append(
                "(instr(lower(story_id), lower(?)) > 0 "
                "OR instr(lower(json_extract(brief_json, '$.title')), lower(?)) > 0 "
                "OR instr(lower(json_extract(draft_json, '$.title')), lower(?)) > 0)"
            )
            parameters.extend([normalized_query, normalized_query, normalized_query])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connection() as connection:
            row = connection.execute(
                f"SELECT COUNT(*) AS total FROM director_drafts {where}", parameters
            ).fetchone()
            return int(row["total"])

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
            self._snapshot(
                connection,
                story_id=story_id,
                version=next_version,
                brief_json=brief.model_dump_json(),
                draft_json=pending.model_dump_json(),
                status="pending_approval",
                created_at=now,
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
            self._snapshot(
                connection,
                story_id=story_id,
                version=next_version,
                brief_json=row["brief_json"],
                draft_json=draft.model_dump_json(),
                status="approved",
                created_at=now,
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


    def revisions(self, story_id: str) -> list[dict[str, Any]]:
        """Return immutable historical revision metadata, newest first."""
        with self._connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if exists is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                """
                SELECT version, status, created_at
                FROM director_revisions WHERE story_id = ? ORDER BY version DESC
                """,
                (story_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def restore(
        self,
        story_id: str,
        *,
        source_version: int,
        expected_version: int,
        actor: str,
    ) -> StoredDirectorDraft:
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if source_version < 1 or expected_version < 1:
            raise DirectorStoreError("Revision versions must be at least 1.")
        now = self._now()
        with self._connection() as connection:
            current = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if current is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if current["status"] != "pending_approval":
                raise DirectorDraftConflict("Approved story drafts are immutable.")
            if current["version"] != expected_version:
                raise DirectorDraftConflict(
                    f"Stale draft version; current version is {current['version']}."
                )
            source = connection.execute(
                "SELECT * FROM director_revisions WHERE story_id = ? AND version = ?",
                (story_id, source_version),
            ).fetchone()
            if source is None:
                raise DirectorDraftNotFound(
                    f"Revision {source_version} for story '{story_id}' was not found."
                )
            if source["status"] != "pending_approval":
                raise DirectorDraftConflict("Only pending revisions can be restored.")
            restored_draft = StoryDraft.model_validate_json(
                source["draft_json"]
            ).model_copy(update={"approval_status": "pending_approval"})
            next_version = expected_version + 1
            result = connection.execute(
                """
                UPDATE director_drafts
                SET brief_json = ?, draft_json = ?, version = ?, updated_at = ?
                WHERE story_id = ? AND version = ? AND status = 'pending_approval'
                """,
                (
                    source["brief_json"],
                    restored_draft.model_dump_json(),
                    next_version,
                    now,
                    story_id,
                    expected_version,
                ),
            )
            if result.rowcount != 1:
                raise DirectorDraftConflict("Draft changed during restore; reload it.")
            self._snapshot(
                connection,
                story_id=story_id,
                version=next_version,
                brief_json=source["brief_json"],
                draft_json=restored_draft.model_dump_json(),
                status="pending_approval",
                created_at=now,
            )
            self._event(
                connection,
                story_id=story_id,
                event_type="updated",
                actor=actor,
                version=next_version,
                created_at=now,
                details={
                    "operation": "restored",
                    "source_version": source_version,
                    "previous_version": expected_version,
                },
            )
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            return self._record(row)

    def branch(
        self,
        story_id: str,
        *,
        new_story_id: str,
        source_version: int | None,
        actor: str,
    ) -> StoredDirectorDraft:
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if not new_story_id or new_story_id == story_id:
            raise DirectorStoreError("new_story_id must be a different non-empty ID.")
        now = self._now()
        with self._connection() as connection:
            source_project = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if source_project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if source_version is None:
                brief_json = source_project["brief_json"]
                draft_json = source_project["draft_json"]
                selected_version = source_project["version"]
            else:
                revision = connection.execute(
                    "SELECT * FROM director_revisions WHERE story_id = ? AND version = ?",
                    (story_id, source_version),
                ).fetchone()
                if revision is None:
                    raise DirectorDraftNotFound(
                        f"Revision {source_version} for story '{story_id}' was not found."
                    )
                brief_json = revision["brief_json"]
                draft_json = revision["draft_json"]
                selected_version = source_version
            brief = StoryBrief.model_validate_json(brief_json).model_copy(
                update={"story_id": new_story_id}
            )
            draft = StoryDraft.model_validate_json(draft_json).model_copy(
                update={
                    "story_id": new_story_id,
                    "approval_status": "pending_approval",
                }
            )
            try:
                connection.execute(
                    """
                    INSERT INTO director_drafts (
                        story_id, brief_json, draft_json, status, version, created_at, updated_at
                    ) VALUES (?, ?, ?, 'pending_approval', 1, ?, ?)
                    """,
                    (
                        new_story_id,
                        brief.model_dump_json(),
                        draft.model_dump_json(),
                        now,
                        now,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise DirectorDraftConflict(
                    f"Story '{new_story_id}' already exists."
                ) from exc
            if source_version is None:
                source_timeline = connection.execute(
                    "SELECT timeline_json, version, updated_at FROM director_timelines "
                    "WHERE story_id = ?", (story_id,)
                ).fetchone()
                if source_timeline is not None:
                    connection.execute(
                        "INSERT INTO director_timelines "
                        "(story_id, timeline_json, version, updated_at) VALUES (?, ?, ?, ?)",
                        (
                            new_story_id,
                            source_timeline["timeline_json"],
                            source_timeline["version"],
                            source_timeline["updated_at"],
                        ),
                    )
                    connection.execute(
                        "INSERT INTO director_timeline_revisions "
                        "(story_id, version, timeline_json, created_at, actor) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            new_story_id,
                            source_timeline["version"],
                            source_timeline["timeline_json"],
                            source_timeline["updated_at"],
                            actor,
                        ),
                    )
            self._snapshot(
                connection,
                story_id=new_story_id,
                version=1,
                brief_json=brief.model_dump_json(),
                draft_json=draft.model_dump_json(),
                status="pending_approval",
                created_at=now,
            )
            self._event(
                connection,
                story_id=new_story_id,
                event_type="created",
                actor=actor,
                version=1,
                created_at=now,
                details={
                    "operation": "branched",
                    "source_story_id": story_id,
                    "source_version": selected_version,
                },
            )
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?", (new_story_id,)
            ).fetchone()
            return self._record(row)


    def export_package(self, story_id: str) -> dict[str, Any]:
        """Export a project and its immutable revision history as portable JSON."""
        record = self.get(story_id)
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT version, brief_json, draft_json, status, created_at
                FROM director_revisions WHERE story_id = ? ORDER BY version
                """,
                (story_id,),
            ).fetchall()
        if not rows:
            raise DirectorStoreError("Project has no revision history to export.")
        return {
            "format": "storyrig-director-project",
            "schema_version": 1,
            "project": {
                "story_id": record.story_id,
                "brief": record.brief,
                "draft": record.draft,
                "status": record.status,
                "version": record.version,
                "created_at": record.created_at,
                "updated_at": record.updated_at,
            },
            "revisions": [
                {
                    "version": row["version"],
                    "brief": json.loads(row["brief_json"]),
                    "draft": json.loads(row["draft_json"]),
                    "status": row["status"],
                    "created_at": row["created_at"],
                }
                for row in rows
            ],
            "source_events": self.events(story_id),
            "timeline": self.get_timeline(story_id),
        }

    def import_package(
        self,
        package: dict[str, Any],
        *,
        actor: str,
        new_story_id: str | None = None,
    ) -> StoredDirectorDraft:
        """Import an export as pending; imported approval and actor claims are untrusted."""
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if not isinstance(package, dict):
            raise DirectorStoreError("Import package must be a JSON object.")
        if package.get("format") != "storyrig-director-project":
            raise DirectorStoreError("Unsupported director project export format.")
        if package.get("schema_version") != 1:
            raise DirectorStoreError("Unsupported director project schema version.")
        project = package.get("project")
        revisions = package.get("revisions")
        if not isinstance(project, dict) or not isinstance(revisions, list) or not revisions:
            raise DirectorStoreError("Import package must include a project and revisions.")
        if len(revisions) > 10_000:
            raise DirectorStoreError("Import package exceeds the 10,000-revision limit.")
        source_id = project.get("story_id")
        target_id = new_story_id or source_id
        if not isinstance(source_id, str) or not source_id:
            raise DirectorStoreError("Exported project story_id is missing.")
        if not isinstance(target_id, str) or not target_id.strip():
            raise DirectorStoreError("Imported story_id must not be empty.")
        allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
        if len(target_id) > 64 or any(character not in allowed for character in target_id):
            raise DirectorStoreError("Imported story_id contains unsupported characters.")

        timeline_package = package.get("timeline")
        imported_timeline: tuple[str, int, str] | None = None
        if timeline_package is not None:
            if not isinstance(timeline_package, dict):
                raise DirectorStoreError("Exported timeline state must be an object.")
            timeline_version = timeline_package.get("version")
            raw_timeline = timeline_package.get("timeline")
            if (
                not isinstance(timeline_version, int)
                or isinstance(timeline_version, bool)
                or timeline_version < 0
            ):
                raise DirectorStoreError(
                    "Exported timeline version must be a non-negative integer."
                )
            if raw_timeline is None:
                if timeline_version != 0:
                    raise DirectorStoreError("An empty exported timeline must have version zero.")
            else:
                if timeline_version < 1:
                    raise DirectorStoreError(
                        "A saved exported timeline must have a positive version."
                    )
                try:
                    validated_timeline = AnimationTimeline.model_validate(raw_timeline)
                except (TypeError, ValueError) as exc:
                    raise DirectorStoreError(f"Invalid exported timeline: {exc}") from exc
                imported_timeline = (
                    validated_timeline.model_dump_json(),
                    timeline_version,
                    str(timeline_package.get("updated_at") or self._now()),
                )

        imported: list[dict[str, Any]] = []
        versions: set[int] = set()
        try:
            for item in revisions:
                if not isinstance(item, dict):
                    raise DirectorStoreError("Each exported revision must be an object.")
                version = item.get("version")
                if not isinstance(version, int) or isinstance(version, bool) or version < 1:
                    raise DirectorStoreError("Revision versions must be positive integers.")
                if version in versions:
                    raise DirectorStoreError("Export contains duplicate revision versions.")
                versions.add(version)
                brief = StoryBrief.model_validate(item.get("brief"))
                draft = StoryDraft.model_validate(item.get("draft"))
                if brief.story_id != source_id or draft.story_id != source_id:
                    raise DirectorStoreError(
                        "Revision story IDs do not match the exported project."
                    )
                brief = brief.model_copy(update={"story_id": target_id})
                draft = draft.model_copy(
                    update={"story_id": target_id, "approval_status": "pending_approval"}
                )
                imported.append(
                    {
                        "version": version,
                        "brief_json": brief.model_dump_json(),
                        "draft_json": draft.model_dump_json(),
                        "created_at": str(item.get("created_at") or self._now()),
                    }
                )
            project_version = project.get("version")
            if not isinstance(project_version, int) or isinstance(project_version, bool):
                raise DirectorStoreError("Exported project version must be an integer.")
            imported.sort(key=lambda item: item["version"])
            if project_version != len(imported) or any(
                item["version"] != index
                for index, item in enumerate(imported, start=1)
            ):
                raise DirectorStoreError("Exported revision history must be contiguous.")
            project_brief = StoryBrief.model_validate(project.get("brief"))
            project_draft = StoryDraft.model_validate(project.get("draft")).model_copy(
                update={"approval_status": "pending_approval"}
            )
            if project_brief.story_id != source_id or project_draft.story_id != source_id:
                raise DirectorStoreError("Project story IDs do not match the export.")
            latest = imported[-1]
            if latest["version"] != project_version:
                raise DirectorStoreError("Latest revision does not match project version.")
            if (
                StoryBrief.model_validate_json(latest["brief_json"]).model_dump()
                != project_brief.model_copy(update={"story_id": target_id}).model_dump()
                or StoryDraft.model_validate_json(latest["draft_json"]).model_dump()
                != project_draft.model_copy(update={"story_id": target_id}).model_dump()
            ):
                raise DirectorStoreError("Latest revision content does not match project data.")
        except DirectorStoreError:
            raise
        except (TypeError, ValueError) as exc:
            raise DirectorStoreError(f"Invalid director project export: {exc}") from exc

        current_brief = StoryBrief.model_validate_json(latest["brief_json"])
        current_draft = StoryDraft.model_validate_json(latest["draft_json"])
        now = self._now()
        with self._connection() as connection:
            try:
                connection.execute(
                    """
                    INSERT INTO director_drafts (
                        story_id, brief_json, draft_json, status, version,
                        created_at, updated_at, approved_by, approved_at
                    ) VALUES (?, ?, ?, 'pending_approval', ?, ?, ?, NULL, NULL)
                    """,
                    (
                        target_id,
                        current_brief.model_dump_json(),
                        current_draft.model_dump_json(),
                        project_version,
                        str(project.get("created_at") or now),
                        now,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise DirectorDraftConflict(f"Story '{target_id}' already exists.") from exc
            for item in imported:
                self._snapshot(
                    connection,
                    story_id=target_id,
                    version=item["version"],
                    brief_json=item["brief_json"],
                    draft_json=item["draft_json"],
                    status="pending_approval",
                    created_at=item["created_at"],
                )
            if imported_timeline is not None:
                connection.execute(
                    "INSERT INTO director_timelines "
                    "(story_id, timeline_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (
                        target_id,
                        imported_timeline[0],
                        imported_timeline[1],
                        imported_timeline[2],
                    ),
                )
                connection.execute(
                    "INSERT INTO director_timeline_revisions "
                    "(story_id, version, timeline_json, created_at, actor) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        target_id,
                        imported_timeline[1],
                        imported_timeline[0],
                        imported_timeline[2],
                        actor,
                    ),
                )
            source_events = package.get("source_events", [])
            self._event(
                connection,
                story_id=target_id,
                event_type="created",
                actor=actor,
                version=project_version,
                created_at=now,
                details={
                    "operation": "imported",
                    "source_story_id": source_id,
                    "source_schema_version": 1,
                    "source_event_count": (
                        len(source_events) if isinstance(source_events, list) else 0
                    ),
                    "approval_reset": True,
                },
            )
            row = connection.execute(
                "SELECT * FROM director_drafts WHERE story_id = ?", (target_id,)
            ).fetchone()
            return self._record(row)


    def get_timeline(self, story_id: str) -> dict[str, Any]:
        """Read a project's independent, versioned animation timeline."""
        with self._connection() as connection:
            project = connection.execute(
                "SELECT status FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            row = connection.execute(
                "SELECT timeline_json, version, updated_at FROM director_timelines "
                "WHERE story_id = ?", (story_id,)
            ).fetchone()
            if row is None:
                return {"timeline": None, "version": 0, "updated_at": None}
            return {
                "timeline": json.loads(row["timeline_json"]),
                "version": row["version"],
                "updated_at": row["updated_at"],
            }

    def save_timeline(
        self,
        story_id: str,
        timeline: AnimationTimeline,
        *,
        expected_version: int,
        actor: str,
    ) -> dict[str, Any]:
        """Save a timeline using its own optimistic version, separate from draft revisions."""
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if expected_version < 0:
            raise DirectorStoreError("expected_version must not be negative.")
        now = self._now()
        timeline_json = timeline.model_dump_json()
        with self._connection() as connection:
            project = connection.execute(
                "SELECT status FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["status"] != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change their animation timeline."
                )
            current = connection.execute(
                "SELECT version FROM director_timelines WHERE story_id = ?", (story_id,)
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale timeline version; current version is {current_version}."
                )
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_timelines "
                    "(story_id, timeline_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, timeline_json, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_timelines SET timeline_json = ?, version = ?, "
                    "updated_at = ? WHERE story_id = ? AND version = ?",
                    (timeline_json, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Timeline changed during update; reload it."
                    )
            connection.execute(
                "INSERT INTO director_timeline_revisions "
                "(story_id, version, timeline_json, created_at, actor) "
                "VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, timeline_json, now, actor),
            )
            return {
                "timeline": json.loads(timeline_json),
                "version": next_version,
                "updated_at": now,
            }


    def timeline_revisions(self, story_id: str) -> list[dict[str, Any]]:
        """Return immutable timeline revision metadata, newest first."""
        with self._connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if exists is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                """
                SELECT version, created_at, actor
                FROM director_timeline_revisions
                WHERE story_id = ? ORDER BY version DESC
                """,
                (story_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def restore_timeline(
        self,
        story_id: str,
        *,
        source_version: int,
        expected_version: int,
        actor: str,
    ) -> dict[str, Any]:
        """Restore an immutable timeline snapshot as a new optimistic version."""
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if source_version < 1 or expected_version < 0:
            raise DirectorStoreError(
                "Source version must be positive and expected version cannot be negative."
            )
        now = self._now()
        with self._connection() as connection:
            project = connection.execute(
                "SELECT status FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["status"] != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change their animation timeline."
                )
            current = connection.execute(
                "SELECT version FROM director_timelines WHERE story_id = ?", (story_id,)
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale timeline version; current version is {current_version}."
                )
            source = connection.execute(
                "SELECT timeline_json FROM director_timeline_revisions "
                "WHERE story_id = ? AND version = ?",
                (story_id, source_version),
            ).fetchone()
            if source is None:
                raise DirectorDraftNotFound(
                    f"Timeline revision {source_version} for story '{story_id}' was not found."
                )
            restored_json = AnimationTimeline.model_validate_json(
                source["timeline_json"]
            ).model_dump_json()
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_timelines "
                    "(story_id, timeline_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, restored_json, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_timelines SET timeline_json = ?, version = ?, "
                    "updated_at = ? WHERE story_id = ? AND version = ?",
                    (restored_json, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Timeline changed during restore; reload it."
                    )
            connection.execute(
                "INSERT INTO director_timeline_revisions "
                "(story_id, version, timeline_json, created_at, actor) "
                "VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, restored_json, now, actor),
            )
            return {
                "timeline": json.loads(restored_json),
                "version": next_version,
                "updated_at": now,
            }
