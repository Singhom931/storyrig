from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from storyrig.core.compat import UTC
from storyrig.render.charai_renderer import CharAIActionKeyframe

_PUPPET_ACTIONS = frozenset(
    {"hi", "stand", "walk", "run", "jump", "trot", "slither", "fly",
     "dance", "clap", "bow", "hug", "handshake"}
)


class CharAIPerformanceDefinition(BaseModel):
    """Reusable, data-only CharAI performance independent of a particular actor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    form: Literal["skin", "puppet"]
    prompt: str = Field(min_length=3, max_length=2000)
    duration_seconds: float = Field(gt=0, le=120)
    interpretation: list[str] = Field(min_length=1, max_length=20)
    actions: list[CharAIActionKeyframe] = Field(min_length=1, max_length=40)

    @field_validator("name")
    @classmethod
    def name_is_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Performance name cannot be blank.")
        return value.strip()

    @model_validator(mode="after")
    def validate_performance(self) -> CharAIPerformanceDefinition:
        times = [item.time_seconds for item in self.actions]
        if times != sorted(times) or len(times) != len(set(times)):
            raise ValueError("Performance action times must be unique and ordered.")
        if times[-1] > self.duration_seconds:
            raise ValueError("Performance action exceeds its duration.")
        if self.form == "puppet":
            for item in self.actions:
                action_name = item.action.split("(", 1)[0]
                if action_name not in _PUPPET_ACTIONS:
                    raise ValueError(
                        "Puppet performances may only contain species-compatible actions."
                    )
        return self


class CharAIPerformanceDeleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)


class CharAIPerformanceConflict(ValueError):
    """Raised when a performance create, update, or delete conflicts."""


@dataclass(frozen=True, slots=True)
class StoredCharAIPerformance:
    definition: CharAIPerformanceDefinition
    version: int
    updated_at: str


class CharAIPerformanceLibrary:
    """Versioned SQLite storage for performances reusable across compatible actors."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        self._uri = self.database_path == ":memory:"
        self._anchor: sqlite3.Connection | None = None
        if self._uri:
            self.database_path = (
                f"file:storyrig-charai-performances-{id(self)}?mode=memory&cache=shared"
            )
            self._anchor = sqlite3.connect(self.database_path, uri=True, timeout=10)
        else:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS charai_performance_library (
                    performance_id TEXT PRIMARY KEY,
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
    def _stored(row: sqlite3.Row) -> StoredCharAIPerformance:
        return StoredCharAIPerformance(
            definition=CharAIPerformanceDefinition.model_validate_json(
                row["definition_json"]
            ),
            version=row["version"],
            updated_at=row["updated_at"],
        )

    def list(self, query: str | None = None) -> list[StoredCharAIPerformance]:
        with self._connection() as connection:
            if query and query.strip():
                pattern = f"%{query.strip()}%"
                rows = connection.execute(
                    """
                    SELECT * FROM charai_performance_library
                    WHERE performance_id LIKE ?
                    OR json_extract(definition_json, '$.name') LIKE ?
                    OR json_extract(definition_json, '$.prompt') LIKE ?
                    ORDER BY lower(json_extract(definition_json, '$.name')), performance_id
                    """,
                    (pattern, pattern, pattern),
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM charai_performance_library
                    ORDER BY lower(json_extract(definition_json, '$.name')), performance_id
                    """
                ).fetchall()
        return [self._stored(row) for row in rows]

    def get(self, performance_id: str) -> StoredCharAIPerformance | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM charai_performance_library WHERE performance_id = ?",
                (performance_id,),
            ).fetchone()
        return self._stored(row) if row else None

    def save(
        self,
        definition: CharAIPerformanceDefinition,
        *,
        expected_version: int | None = None,
    ) -> StoredCharAIPerformance:
        now = datetime.now(UTC).isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM charai_performance_library WHERE performance_id = ?",
                (definition.id,),
            ).fetchone()
            if row is None:
                if expected_version is not None:
                    raise CharAIPerformanceConflict(
                        "Performance was removed or does not exist."
                    )
                version = 1
                connection.execute(
                    "INSERT INTO charai_performance_library VALUES (?, ?, 1, ?)",
                    (definition.id, definition.model_dump_json(), now),
                )
            else:
                if expected_version is None:
                    raise CharAIPerformanceConflict("Performance already exists.")
                if row["version"] != expected_version:
                    raise CharAIPerformanceConflict(
                        f"Performance version conflict: expected {expected_version}, "
                        f"current version is {row['version']}."
                    )
                version = row["version"] + 1
                connection.execute(
                    """
                    UPDATE charai_performance_library
                    SET definition_json = ?, version = ?, updated_at = ?
                    WHERE performance_id = ?
                    """,
                    (definition.model_dump_json(), version, now, definition.id),
                )
        return StoredCharAIPerformance(definition, version, now)

    def delete(self, performance_id: str, *, expected_version: int) -> bool:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM charai_performance_library WHERE performance_id = ?",
                (performance_id,),
            ).fetchone()
            if row is None:
                return False
            if row["version"] != expected_version:
                raise CharAIPerformanceConflict(
                    f"Performance version conflict: expected {expected_version}, "
                    f"current version is {row['version']}."
                )
            connection.execute(
                "DELETE FROM charai_performance_library WHERE performance_id = ?",
                (performance_id,),
            )
        return True


def performance_id_from_name(name: str) -> str:
    """Create a stable, URL-safe suggestion; callers still resolve collisions."""
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip().lower()).strip("-_")
    return value[:64] or "performance"
