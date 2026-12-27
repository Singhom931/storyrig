from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from storyrig.core.compat import UTC
from storyrig.core.props import PropDefinition


class PropLibraryError(ValueError):
    """Base error for reusable prop library operations."""


class PropLibraryConflict(PropLibraryError):
    """Raised when a prop already exists or has a stale version."""


@dataclass(frozen=True, slots=True)
class StoredProp:
    definition: PropDefinition
    version: int
    updated_at: str


class PropLibraryStore:
    """SQLite persistence for reusable, versioned prop definitions."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        self._uri = self.database_path == ":memory:"
        self._anchor_connection: sqlite3.Connection | None = None
        if self._uri:
            self.database_path = (
                f"file:storyrig-prop-library-{id(self)}?mode=memory&cache=shared"
            )
            self._anchor_connection = sqlite3.connect(
                self.database_path, uri=True, timeout=10
            )
        else:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS prop_library (
                    prop_id TEXT PRIMARY KEY,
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
    def _stored(row: sqlite3.Row) -> StoredProp:
        return StoredProp(
            definition=PropDefinition.model_validate_json(row["definition_json"]),
            version=row["version"],
            updated_at=row["updated_at"],
        )

    def list(self, query: str | None = None) -> list[StoredProp]:
        with self._connection() as connection:
            if query and query.strip():
                pattern = f"%{query.strip()}%"
                rows = connection.execute(
                    "SELECT * FROM prop_library WHERE prop_id LIKE ? "
                    "OR json_extract(definition_json, '$.name') LIKE ? "
                    "ORDER BY lower(json_extract(definition_json, '$.name')), prop_id",
                    (pattern, pattern),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM prop_library "
                    "ORDER BY lower(json_extract(definition_json, '$.name')), prop_id"
                ).fetchall()
        return [self._stored(row) for row in rows]

    def get(self, prop_id: str) -> StoredProp | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM prop_library WHERE prop_id = ?", (prop_id,)
            ).fetchone()
        return self._stored(row) if row else None

    def save(
        self,
        definition: PropDefinition,
        *,
        expected_version: int | None = None,
    ) -> StoredProp:
        now = datetime.now(UTC).isoformat()
        payload = definition.model_dump_json()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM prop_library WHERE prop_id = ?",
                (definition.id,),
            ).fetchone()
            if row is None:
                if expected_version is not None:
                    raise PropLibraryConflict("Prop was removed or does not exist.")
                connection.execute(
                    "INSERT INTO prop_library VALUES (?, ?, 1, ?)",
                    (definition.id, payload, now),
                )
                version = 1
            else:
                current_version = row["version"]
                if expected_version is None:
                    raise PropLibraryConflict("Prop already exists.")
                if expected_version != current_version:
                    raise PropLibraryConflict(
                        f"Prop version conflict: expected {expected_version}, "
                        f"current version is {current_version}."
                    )
                version = current_version + 1
                connection.execute(
                    "UPDATE prop_library SET definition_json = ?, version = ?, "
                    "updated_at = ? WHERE prop_id = ?",
                    (payload, version, now, definition.id),
                )
        return StoredProp(definition=definition, version=version, updated_at=now)

    def delete(self, prop_id: str, *, expected_version: int) -> bool:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM prop_library WHERE prop_id = ?", (prop_id,)
            ).fetchone()
            if row is None:
                return False
            if row["version"] != expected_version:
                raise PropLibraryConflict(
                    f"Prop version conflict: expected {expected_version}, "
                    f"current version is {row['version']}."
                )
            connection.execute(
                "DELETE FROM prop_library WHERE prop_id = ?", (prop_id,)
            )
        return True
