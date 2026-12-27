from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field

from storyrig.core.compat import UTC
from storyrig.render.scene_svg import ScenePreviewRequest


class SceneTemplateDefinition(BaseModel):
    """A reusable, self-contained scene composition with its environment and cast."""

    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=1000)
    scene: ScenePreviewRequest


class SceneTemplateLibraryError(ValueError):
    """Base error for reusable scene-template library operations."""


class SceneTemplateLibraryConflict(SceneTemplateLibraryError):
    """Raised when a template already exists or has a stale version."""


@dataclass(frozen=True, slots=True)
class StoredSceneTemplate:
    definition: SceneTemplateDefinition
    version: int
    updated_at: str


class SceneTemplateLibraryStore:
    """SQLite persistence for reusable, versioned scene templates."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        self._uri = self.database_path == ":memory:"
        self._anchor_connection: sqlite3.Connection | None = None
        if self._uri:
            self.database_path = (
                f"file:storyrig-scene-template-library-{id(self)}?mode=memory&cache=shared"
            )
            self._anchor_connection = sqlite3.connect(
                self.database_path, uri=True, timeout=10
            )
        else:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS scene_template_library (
                    template_id TEXT PRIMARY KEY,
                    definition_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=10, uri=self._uri)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _stored(row: sqlite3.Row) -> StoredSceneTemplate:
        return StoredSceneTemplate(
            definition=SceneTemplateDefinition.model_validate_json(
                row["definition_json"]
            ),
            version=row["version"],
            updated_at=row["updated_at"],
        )

    def list(self, query: str | None = None) -> list[StoredSceneTemplate]:
        with self._connection() as connection:
            if query and query.strip():
                pattern = f"%{query.strip()}%"
                rows = connection.execute(
                    "SELECT * FROM scene_template_library WHERE template_id LIKE ? "
                    "OR json_extract(definition_json, '$.name') LIKE ? "
                    "OR json_extract(definition_json, '$.description') LIKE ? "
                    "ORDER BY lower(json_extract(definition_json, '$.name')), template_id",
                    (pattern, pattern, pattern),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM scene_template_library "
                    "ORDER BY lower(json_extract(definition_json, '$.name')), template_id"
                ).fetchall()
        return [self._stored(row) for row in rows]

    def get(self, template_id: str) -> StoredSceneTemplate | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM scene_template_library WHERE template_id = ?",
                (template_id,),
            ).fetchone()
        return self._stored(row) if row else None

    def save(
        self,
        definition: SceneTemplateDefinition,
        *,
        expected_version: int | None = None,
    ) -> StoredSceneTemplate:
        now = datetime.now(UTC).isoformat()
        payload = definition.model_dump_json()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM scene_template_library WHERE template_id = ?",
                (definition.id,),
            ).fetchone()
            if row is None:
                if expected_version is not None:
                    raise SceneTemplateLibraryConflict(
                        "Scene template was removed or does not exist."
                    )
                connection.execute(
                    "INSERT INTO scene_template_library VALUES (?, ?, 1, ?)",
                    (definition.id, payload, now),
                )
                version = 1
            else:
                current_version = row["version"]
                if expected_version is None:
                    raise SceneTemplateLibraryConflict("Scene template already exists.")
                if expected_version != current_version:
                    raise SceneTemplateLibraryConflict(
                        f"Scene template version conflict: expected {expected_version}, "
                        f"current version is {current_version}."
                    )
                version = current_version + 1
                connection.execute(
                    "UPDATE scene_template_library SET definition_json = ?, "
                    "version = ?, updated_at = ? WHERE template_id = ?",
                    (payload, version, now, definition.id),
                )
        return StoredSceneTemplate(
            definition=definition, version=version, updated_at=now
        )

    def delete(self, template_id: str, *, expected_version: int) -> bool:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM scene_template_library WHERE template_id = ?",
                (template_id,),
            ).fetchone()
            if row is None:
                return False
            if row["version"] != expected_version:
                raise SceneTemplateLibraryConflict(
                    f"Scene template version conflict: expected {expected_version}, "
                    f"current version is {row['version']}."
                )
            connection.execute(
                "DELETE FROM scene_template_library WHERE template_id = ?",
                (template_id,),
            )
        return True
