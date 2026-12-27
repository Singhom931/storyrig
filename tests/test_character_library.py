from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.character_library import (
    CharacterLibraryConflict,
    CharacterLibraryStore,
)
from storyrig.core.models import CharacterDefinition


def test_character_library_persists_searches_and_rejects_stale_writes(tmp_path):
    database = tmp_path / "library.sqlite3"
    store = CharacterLibraryStore(database)
    first = CharacterDefinition(id="mara", name="Mara", hair_style="long", clothing_style="jacket")
    stored = store.save(first)

    reopened = CharacterLibraryStore(database)
    assert reopened.get("mara") == stored
    assert [item.definition.id for item in reopened.list("Mara")] == ["mara"]
    updated = first.model_copy(update={"eye_color": "#167C80"})
    assert reopened.save(updated, expected_version=1).version == 2

    try:
        reopened.save(first, expected_version=1)
    except CharacterLibraryConflict as exc:
        assert "current version is 2" in str(exc)
    else:
        raise AssertionError("stale character updates must conflict")

    assert reopened.delete("mara", expected_version=2)
    assert reopened.get("mara") is None


def test_in_memory_character_library_persists_across_operations():
    store = CharacterLibraryStore(":memory:")
    character = CharacterDefinition(id="mara", name="Mara")

    created = store.save(character)
    assert store.get("mara") == created
    assert [item.definition.id for item in store.list()] == ["mara"]

    updated = character.model_copy(update={"eye_color": "#167C80"})
    assert store.save(updated, expected_version=1).version == 2
    assert store.get("mara").definition.eye_color == "#167C80"


def test_character_library_api_supports_reuse_and_safe_versioned_delete(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {
        "id": "mara",
        "name": "Mara",
        "hair_style": "long",
        "hair_color": "#6A2C70",
        "face_shape": "square",
        "clothing_style": "jacket",
    }

    with TestClient(app) as client:
        created = client.post("/api/v1/library/characters", json=payload)
        assert created.status_code == 201
        assert created.json()["version"] == 1

        listed = client.get("/api/v1/library/characters?q=Mara")
        assert listed.status_code == 200
        assert listed.json()["count"] == 1
        assert listed.json()["characters"][0]["definition"]["hair_style"] == "long"

        changed = {**payload, "eye_color": "#167C80"}
        updated = client.put(
            "/api/v1/library/characters/mara",
            json={"character": changed, "expected_version": 1},
        )
        assert updated.status_code == 200
        assert updated.json()["version"] == 2

        stale = client.request(
            "DELETE", "/api/v1/library/characters/mara", json={"expected_version": 1}
        )
        assert stale.status_code == 409
        deleted = client.request(
            "DELETE", "/api/v1/library/characters/mara", json={"expected_version": 2}
        )
        assert deleted.status_code == 204
        assert client.get("/api/v1/library/characters/mara").status_code == 404
