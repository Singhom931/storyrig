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
from storyrig.render.scene_svg import AudioTrack


class ProductionAudioMixStore:
    """Versioned, project-scoped soundtrack manifest for approved production renders."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        DirectorDraftStore(self.database_path)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_production_audio_mix (
                    story_id TEXT PRIMARY KEY REFERENCES director_drafts(story_id),
                    tracks_json TEXT NOT NULL,
                    version INTEGER NOT NULL CHECK (version >= 1),
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS director_production_audio_mix_revisions (
                    story_id TEXT NOT NULL REFERENCES director_drafts(story_id),
                    version INTEGER NOT NULL CHECK (version >= 1),
                    tracks_json TEXT NOT NULL,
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
                "SELECT tracks_json, version, updated_at "
                "FROM director_production_audio_mix WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            if row is None:
                return {"tracks": [], "version": 0, "updated_at": None}
            return {
                "tracks": json.loads(row["tracks_json"]),
                "version": row["version"],
                "updated_at": row["updated_at"],
            }

    def save(
        self, story_id: str, tracks: list[AudioTrack], *,
        expected_version: int, actor: str,
    ) -> dict[str, Any]:
        actor = actor.strip()
        if not actor:
            raise ValueError("actor must not be empty.")
        if expected_version < 0:
            raise ValueError("expected_version must not be negative.")
        if len(tracks) > 16:
            raise ValueError("Production exports support at most 16 custom audio tracks.")
        serialized = json.dumps(
            [track.model_dump(mode="json") for track in tracks],
            sort_keys=True, separators=(",", ":"),
        )
        now = datetime.now(UTC).isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            project = connection.execute(
                "SELECT status FROM director_drafts WHERE story_id = ?", (story_id,)
            ).fetchone()
            if project is None:
                raise DirectorDraftNotFound(f"Story '{story_id}' was not found.")
            if project["status"] != "pending_approval":
                raise DirectorDraftConflict(
                    "Approved story projects cannot change production audio mixes."
                )
            current = connection.execute(
                "SELECT version FROM director_production_audio_mix WHERE story_id = ?",
                (story_id,),
            ).fetchone()
            current_version = current["version"] if current else 0
            if current_version != expected_version:
                raise DirectorDraftConflict(
                    f"Stale production audio mix version; current version is {current_version}."
                )
            next_version = current_version + 1
            if current is None:
                connection.execute(
                    "INSERT INTO director_production_audio_mix "
                    "(story_id, tracks_json, version, updated_at) VALUES (?, ?, ?, ?)",
                    (story_id, serialized, next_version, now),
                )
            else:
                result = connection.execute(
                    "UPDATE director_production_audio_mix SET tracks_json = ?, "
                    "version = ?, updated_at = ? WHERE story_id = ? AND version = ?",
                    (serialized, next_version, now, story_id, expected_version),
                )
                if result.rowcount != 1:
                    raise DirectorDraftConflict(
                        "Production audio mix changed during update; reload it."
                    )
            connection.execute(
                "INSERT INTO director_production_audio_mix_revisions "
                "(story_id, version, tracks_json, created_at, actor) VALUES (?, ?, ?, ?, ?)",
                (story_id, next_version, serialized, now, actor),
            )
            return {
                "tracks": json.loads(serialized),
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
                "FROM director_production_audio_mix_revisions "
                "WHERE story_id = ? ORDER BY version DESC",
                (story_id,),
            ).fetchall()
            return [dict(row) for row in rows]
