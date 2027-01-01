from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.charai_library import (
    CharAICharacterDefinition,
    CharAICharacterLibrary,
    CharAILibraryConflict,
)


def human(character_id: str = "mara") -> CharAICharacterDefinition:
    return CharAICharacterDefinition(
        id=character_id,
        name="Mara",
        kind="human",
        form="skin",
        prompt="An original explorer with a distinct face and layered clothing.",
        definition={
            "body": {"height": 1.72, "weight": 0.35},
            "face": {"eyes": {"color": "amber", "w": 0.22}, "jaw": 0.62},
            "hair": {"style": "braid", "color": "#34251C"},
            "wear": {"top": {"color": "#376B52"}, "scarf": {"color": "#D8A33A"}},
        },
    )


def test_charai_library_persists_and_versions_designs(tmp_path) -> None:
    path = tmp_path / "charai.sqlite3"
    library = CharAICharacterLibrary(path)
    created = library.save(human())
    assert created.version == 1

    reloaded = CharAICharacterLibrary(path)
    assert reloaded.get("mara") == created
    updated = reloaded.save(
        human().model_copy(update={"name": "Mara the Explorer"}),
        expected_version=1,
    )
    assert updated.version == 2
    assert reloaded.list("Explorer") == [updated]


def test_charai_library_rejects_duplicate_and_stale_writes() -> None:
    library = CharAICharacterLibrary(":memory:")
    library.save(human())
    with pytest.raises(CharAILibraryConflict, match="already exists"):
        library.save(human())
    with pytest.raises(CharAILibraryConflict, match="version conflict"):
        library.save(human(), expected_version=4)


def test_charai_schema_rejects_executable_source_and_invalid_anatomy() -> None:
    with pytest.raises(ValueError, match="extra"):
        CharAICharacterDefinition(
            id="unsafe", name="Unsafe", kind="human", form="skin", javascript="alert(1)"
        )
    with pytest.raises(ValueError, match="must use the puppet"):
        CharAICharacterDefinition(id="dog", name="Dog", kind="animal", form="skin")




def test_charai_library_accepts_apache_mannequin_bases() -> None:
    mannequin = CharAICharacterDefinition(
        id="blank_mannequin",
        name="Blank Mannequin",
        kind="human",
        form="skin",
        base_character="mannequin",
        source="charai_library",
        license_name="Apache-2.0",
        definition={"name": "blank_mannequin", "look": "v2"},
    )
    assert mannequin.license_name == "Apache-2.0"
    invalid = mannequin.model_dump()
    invalid["license_name"] = "CC BY 4.0"
    with pytest.raises(ValueError, match="Apache-2.0"):
        CharAICharacterDefinition.model_validate(invalid)


def test_charai_library_api_accepts_apache_mannequin_base(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "mannequin.sqlite3"))
    payload = {
        "id": "blank_mannequin",
        "name": "Blank Mannequin",
        "kind": "human",
        "form": "skin",
        "base_character": "classic-mannequin",
        "source": "charai_library",
        "license_name": "Apache-2.0",
        "definition": {"name": "blank_mannequin", "look": "classic"},
    }
    response = TestClient(app).post("/api/v1/library/charai-characters", json=payload)
    assert response.status_code == 201, response.text
    assert response.json()["definition"]["license_name"] == "Apache-2.0"


def test_charai_library_api_round_trip_and_conflict(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "api.sqlite3"))
    client = TestClient(app)
    payload = human().model_dump(mode="json")

    created = client.post("/api/v1/library/charai-characters", json=payload)
    assert created.status_code == 201
    assert created.json()["version"] == 1

    listed = client.get("/api/v1/library/charai-characters?q=Mara")
    assert listed.status_code == 200
    assert listed.json()["count"] == 1

    duplicate_payload = {**payload, "name": "Generated duplicate"}
    reused = client.post("/api/v1/library/charai-characters", json=duplicate_payload)
    assert reused.status_code == 200
    assert reused.json()["version"] == 1
    assert reused.json()["definition"] == payload
    assert client.get("/api/v1/library/charai-characters/mara").json()["definition"] == payload

    updated = client.put(
        "/api/v1/library/charai-characters/mara",
        json={"character": {**payload, "name": "Mara Updated"}, "expected_version": 1},
    )
    assert updated.status_code == 200
    assert updated.json()["version"] == 2
