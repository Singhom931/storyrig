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
)
from storyrig.core.world import WorldDefinition


class WorldDefinitionStore:
    """Versioned canonical world definitions attached to persisted story projects."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_world_definitions (
                    story_id TEXT PRIMARY KEY REFERENCES director_drafts(story_id),
                    world_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_world_definition_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    world_json TEXT NOT NULL,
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

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()

    def get(self, story_id: str) -> dict[str, Any]:
        with self._connection() as connection:
            project = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            row = connection.execute(
                "SELECT world_json, version, updated_at "
                "FROM director_world_definitions WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                return {"world_definition": None, "version": 0, "updated_at": None}
            return {
                "world_definition": json.loads(row["world_json"]),
                "version": row["version"],
                "updated_at": row["updated_at"],
            }

    def save(
        self,
        story_id: str,
        world: WorldDefinition,
        *,
        expected_version: int,
        actor: str,
    ) -> dict[str, Any]:
        if world.id != story_id:
            raise ValueError("World definition ID must match its story ID.")
        actor = actor.strip()
        if not actor:
            raise ValueError("actor must not be empty.")
        if expected_version < 0:
            raise ValueError("expected_version must not be negative.")
        serialized = world.model_dump_json()
        now = self._now()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            project = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            current = connection.execute(
                "SELECT version, world_json, updated_at FROM director_world_definitions "
                "WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale world definition version; current version is {current_version}."
                )
            if current is not None and current["world_json"] == serialized:
                return {
                    "world_definition": json.loads(serialized),
                    "version": current_version,
                    "updated_at": current["updated_at"],
                }
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_world_definitions "
                    "(story_id, world_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, serialized, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_world_definitions SET world_json = ?, "
                    "version = ?, updated_at = ? WHERE story_id = ? AND version = ?",
                    (serialized, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "World definition changed during update; reload it."
                    )
            connection.execute(
                "INSERT INTO director_world_definition_revisions "
                "(story_id, version, world_json, created_at, actor) "
                "VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, serialized, now, actor),
            )
            return {
                "world_definition": json.loads(serialized),
                "version": next_version,
                "updated_at": now,
            }

    def revisions(self, story_id: str) -> list[dict[str, Any]]:
        with self._connection() as connection:
            project = connection.execute(
                "SELECT 1 FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            rows = connection.execute(
                "SELECT version, created_at, actor "
                "FROM director_world_definition_revisions "
                "WHERE story_id = ? ORDER BY version DESC",
                (story_id,),
            ).fetchall()
            return [dict(row) for row in rows]
