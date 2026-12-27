from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from storyrig.core.compat import UTC
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
)


class SceneCompositionStore:
    """Versioned per-scene render compositions attached to director projects."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        DirectorDraftStore(self.database_path)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_scene_compositions (
                    story_id TEXT PRIMARY KEY REFERENCES director_drafts(story_id),
                    scene_requests_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_scene_composition_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    scene_requests_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    PRIMARY KEY (story_id, version)
                )
                """
            )

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def get(self, story_id: str) -> dict[str, Any]:
        with self._connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if exists is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            row = connection.execute(
                "SELECT scene_requests_json, version, updated_at "
                "FROM director_scene_compositions WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                return {"scene_requests": {}, "version": 0, "updated_at": None}
            return {
                "scene_requests": json.loads(row["scene_requests_json"]),
                "version": row["version"],
                "updated_at": row["updated_at"],
            }

    def save(
        self,
        story_id: str,
        scene_requests: dict[str, dict[str, Any]],
        *,
        expected_version: int,
        actor: str,
        expected_project_version: int | None = None,
    ) -> dict[str, Any]:
        actor = actor.strip()
        if not actor:
            raise ValueError("actor must not be empty.")
        if expected_version < 0:
            raise ValueError("expected_version must not be negative.")
        if not scene_requests:
            raise ValueError("At least one scene composition is required.")
        for scene_id, request in scene_requests.items():
            if not scene_id or request.get("id") != scene_id:
                raise ValueError("Scene composition keys must match their scene IDs.")
        serialized = json.dumps(scene_requests, sort_keys=True, separators=(",", ":"))
        now = datetime.now(UTC).isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            project = connection.execute(
                "SELECT status, version FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["status"] != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change scene compositions."
                )
            if (
                expected_project_version is not None
                and project["version"] != expected_project_version
            ):
                raise DirectorDraftConflict(
                    "Stale story project version; reload the project before "
                    "saving scene compositions."
                )
            current = connection.execute(
                "SELECT version FROM director_scene_compositions WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale scene composition version; current version is {current_version}."
                )
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_scene_compositions "
                    "(story_id, scene_requests_json, version, updated_at) "
                    "VALUES (?, ?, ?, ?)",
                    (story_id, serialized, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_scene_compositions SET scene_requests_json = ?, "
                    "version = ?, updated_at = ? WHERE story_id = ? AND version = ?",
                    (serialized, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Scene compositions changed during update; reload them."
                    )
            connection.execute(
                "INSERT INTO director_scene_composition_revisions "
                "(story_id, version, scene_requests_json, created_at, actor) "
                "VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, serialized, now, actor),
            )
            return {
                "scene_requests": json.loads(serialized),
                "version": next_version,
                "updated_at": now,
            }

    def revisions(self, story_id: str) -> list[dict[str, Any]]:
        with self._connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if exists is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                "SELECT version, created_at, actor "
                "FROM director_scene_composition_revisions "
                "WHERE story_id = ? ORDER BY version DESC",
                (story_id,),
            ).fetchall()
            return [dict(row) for row in rows]
