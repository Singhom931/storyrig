from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from storyrig.core.compat import UTC

CharAIKind = Literal["human", "animal", "creature"]
CharAIForm = Literal["skin", "puppet"]


class CharAICharacterDefinition(BaseModel):
    """Safe, data-only CharAI character definition; never accepts executable JS."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    kind: CharAIKind
    form: CharAIForm
    prompt: str = Field(default="", max_length=4000)
    base_character: str | None = Field(default=None, max_length=80)
    is_modified: bool = False
    definition: dict[str, Any] = Field(default_factory=dict)
    source: Literal["custom", "charai_library"] = "custom"
    source_reference: str | None = Field(default=None, max_length=500)
    license_name: str = Field(default="User-created", max_length=80)
    attribution: str = Field(default="", max_length=500)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Character name cannot be blank.")
        return value.strip()

    @field_validator("base_character")
    @classmethod
    def validate_base_character(cls, value: str | None) -> str | None:
        if value is not None and not all(char.isalnum() or char in "_-" for char in value):
            raise ValueError("Base character must be a safe CharAI library key.")
        return value

    @model_validator(mode="after")
    def validate_definition(self) -> CharAICharacterDefinition:
        if self.form == "puppet" and self.kind == "human":
            raise ValueError("Humanoid characters must use the skin form.")
        if self.form == "skin" and self.kind == "animal":
            raise ValueError("Animal characters must use the puppet form.")
        if self.source == "charai_library":
            apache_base = (
                self.form == "skin"
                and self.base_character in {"mannequin", "classic-mannequin"}
            )
            if apache_base and self.license_name != "Apache-2.0":
                raise ValueError("CharAI mannequin base designs require Apache-2.0.")
            if not apache_base and (
                self.license_name != "CC BY 4.0" or not self.attribution.strip()
            ):
                raise ValueError(
                    "Ready-made CharAI characters require CC BY 4.0 and an attribution notice."
                )
        try:
            payload = json.dumps(self.definition, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("Character definition must contain JSON-safe data only.") from exc
        if len(payload.encode("utf-8")) > 64 * 1024:
            raise ValueError("Character definition cannot exceed 64 KiB.")
        return self


class CharAICharacterUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    character: CharAICharacterDefinition
    expected_version: int = Field(ge=1)


class CharAICharacterDeleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)


class CharAILibraryConflict(ValueError):
    """A create or optimistic-version update conflicts with the stored library."""


@dataclass(frozen=True, slots=True)
class StoredCharAICharacter:
    definition: CharAICharacterDefinition
    version: int
    updated_at: str


class CharAICharacterLibrary:
    """Versioned SQLite library for reusable human, animal, and creature designs."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        self._uri = self.database_path == ":memory:"
        self._anchor: sqlite3.Connection | None = None
        if self._uri:
            self.database_path = f"file:storyrig-charai-{id(self)}?mode=memory&cache=shared"
            self._anchor = sqlite3.connect(self.database_path, uri=True, timeout=10)
        else:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS charai_character_library (
                    character_id TEXT PRIMARY KEY,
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
    def _stored(row: sqlite3.Row) -> StoredCharAICharacter:
        return StoredCharAICharacter(
            definition=CharAICharacterDefinition.model_validate_json(row["definition_json"]),
            version=row["version"],
            updated_at=row["updated_at"],
        )

    def list(self, query: str | None = None) -> list[StoredCharAICharacter]:
        with self._connection() as connection:
            if query and query.strip():
                pattern = f"%{query.strip()}%"
                rows = connection.execute(
                    """
                    SELECT * FROM charai_character_library
                    WHERE character_id LIKE ? OR json_extract(definition_json, '$.name') LIKE ?
                    OR json_extract(definition_json, '$.kind') LIKE ?
                    ORDER BY lower(json_extract(definition_json, '$.name')), character_id
                    """,
                    (pattern, pattern, pattern),
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM charai_character_library
                    ORDER BY lower(json_extract(definition_json, '$.name')), character_id
                    """
                ).fetchall()
        return [self._stored(row) for row in rows]

    def get(self, character_id: str) -> StoredCharAICharacter | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM charai_character_library WHERE character_id = ?",
                (character_id,),
            ).fetchone()
        return self._stored(row) if row else None

    def save(
        self,
        definition: CharAICharacterDefinition,
        *,
        expected_version: int | None = None,
    ) -> StoredCharAICharacter:
        now = datetime.now(UTC).isoformat()
        payload = definition.model_dump_json()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM charai_character_library WHERE character_id = ?",
                (definition.id,),
            ).fetchone()
            if row is None:
                if expected_version is not None:
                    raise CharAILibraryConflict("Character was removed or does not exist.")
                connection.execute(
                    "INSERT INTO charai_character_library VALUES (?, ?, 1, ?)",
                    (definition.id, payload, now),
                )
                version = 1
            else:
                if expected_version is None:
                    raise CharAILibraryConflict("Character already exists.")
                if row["version"] != expected_version:
                    raise CharAILibraryConflict(
                        f"Character version conflict: expected {expected_version}, "
                        f"current version is {row['version']}."
                    )
                version = row["version"] + 1
                connection.execute(
                    """
                    UPDATE charai_character_library
                    SET definition_json = ?, version = ?, updated_at = ?
                    WHERE character_id = ?
                    """,
                    (payload, version, now, definition.id),
                )
        return StoredCharAICharacter(definition, version, now)

    def delete(self, character_id: str, *, expected_version: int) -> bool:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT version FROM charai_character_library WHERE character_id = ?",
                (character_id,),
            ).fetchone()
            if row is None:
                return False
            if row["version"] != expected_version:
                raise CharAILibraryConflict(
                    f"Character version conflict: expected {expected_version}, "
                    f"current version is {row['version']}."
                )
            connection.execute(
                "DELETE FROM charai_character_library WHERE character_id = ?",
                (character_id,),
            )
        return True
