from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from storyrig.core.compat import UTC

from storyrig.core.dialogue import DialogueTrack
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorStoreError,
)


class DialogueTrackStore:
    """Persist dialogue tracks with optimistic versions and immutable snapshots."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_dialogue_tracks (
                    story_id TEXT PRIMARY KEY REFERENCES director_drafts(story_id),
                    track_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_dialogue_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    track_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    PRIMARY KEY (story_id, version)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_director_dialogue_revisions_story "
                "ON director_dialogue_revisions(story_id, version DESC)"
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
    def _require_project(connection: sqlite3.Connection, story_id: str) -> str:
        project = connection.execute(
            "SELECT status FROM director_drafts WHERE story_id = ?", (story_id,)
        ).fetchone()
        if project is None:
            raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
        return project["status"]

    def get(self, story_id: str) -> dict[str, Any]:
        with self._connection() as connection:
            self._require_project(connection, story_id)
            row = connection.execute(
                "SELECT track_json, version, updated_at FROM director_dialogue_tracks "
                "WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                return {"track": None, "version": 0, "updated_at": None}
            return {
                "track": json.loads(row["track_json"]),
                "version": row["version"],
                "updated_at": row["updated_at"],
            }

    def save(
        self,
        story_id: str,
        track: DialogueTrack,
        *,
        expected_version: int,
        actor: str,
    ) -> dict[str, Any]:
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if expected_version < 0:
            raise DirectorStoreError("expected_version must not be negative.")
        now = self._now()
        track_json = track.model_dump_json()
        with self._connection() as connection:
            status = self._require_project(connection, story_id)
            if status != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change their dialogue track."
                )
            current = connection.execute(
                "SELECT version FROM director_dialogue_tracks WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale dialogue version; current version is {current_version}."
                )
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_dialogue_tracks "
                    "(story_id, track_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, track_json, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_dialogue_tracks SET track_json = ?, version = ?, "
                    "updated_at = ? WHERE story_id = ? AND version = ?",
                    (track_json, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Dialogue changed during update; reload it."
                    )
            connection.execute(
                "INSERT INTO director_dialogue_revisions "
                "(story_id, version, track_json, created_at, actor) VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, track_json, now, actor),
            )
            return {
                "track": json.loads(track_json),
                "version": next_version,
                "updated_at": now,
            }

    def revisions(self, story_id: str) -> list[dict[str, Any]]:
        with self._connection() as connection:
            self._require_project(connection, story_id)
            rows = connection.execute(
                "SELECT version, created_at, actor FROM director_dialogue_revisions "
                "WHERE story_id = ? ORDER BY version DESC",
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
    ) -> dict[str, Any]:
        actor = actor.strip()
        if not actor:
            raise DirectorStoreError("actor must not be empty.")
        if source_version < 1 or expected_version < 0:
            raise DirectorStoreError(
                "Source version must be positive and expected version cannot be negative."
            )
        now = self._now()
        with self._connection() as connection:
            status = self._require_project(connection, story_id)
            if status != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change their dialogue track."
                )
            current = connection.execute(
                "SELECT version FROM director_dialogue_tracks WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale dialogue version; current version is {current_version}."
                )
            source = connection.execute(
                "SELECT track_json FROM director_dialogue_revisions "
                "WHERE story_id = ? AND version = ?",
                (story_id, source_version),
            ).fetchone()
            if source is None:
                raise DirectorDraftNotFound(
                    f"Dialogue revision {source_version} for story '{story_id}' was not found."
                )
            restored_json = DialogueTrack.model_validate_json(
                source["track_json"]
            ).model_dump_json()
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_dialogue_tracks "
                    "(story_id, track_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, restored_json, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_dialogue_tracks SET track_json = ?, version = ?, "
                    "updated_at = ? WHERE story_id = ? AND version = ?",
                    (restored_json, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Dialogue changed during restore; reload it."
                    )
            connection.execute(
                "INSERT INTO director_dialogue_revisions "
                "(story_id, version, track_json, created_at, actor) VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, restored_json, now, actor),
            )
            return {
                "track": json.loads(restored_json),
                "version": next_version,
                "updated_at": now,
            }
