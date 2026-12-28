from __future__ import annotations

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.models import CharacterDefinition
from storyrig.core.prop_library import PropLibraryStore
from storyrig.core.props import PropDefinition


def test_asset_catalog_api_lists_searches_and_filters_reusable_assets(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))

    CharacterLibraryStore(database).save(
        CharacterDefinition(id="hero", name="Hero", hair_style="curly")
    )
    PropLibraryStore(database).save(
        PropDefinition(id="lantern", name="Brass Lantern", material="metal")
    )

    with TestClient(app) as client:
        all_assets = client.get("/api/v1/library/assets")
        assert all_assets.status_code == 200
        assert all_assets.json()["count"] == 2

        character = client.get("/api/v1/library/assets?kind=character")
        assert character.status_code == 200
        assert [item["asset_id"] for item in character.json()["assets"]] == [
            "character:hero"
        ]

        prop = client.get("/api/v1/library/assets?q=brass&tags=metal")
        assert prop.status_code == 200
        assert [item["asset_id"] for item in prop.json()["assets"]] == [
            "prop:lantern"
        ]

        invalid = client.get("/api/v1/library/assets?kind=unknown")
        assert invalid.status_code == 422


def test_asset_catalog_api_accepts_multiple_kinds(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    CharacterLibraryStore(database).save(
        CharacterDefinition(id="hero", name="Hero")
    )
    PropLibraryStore(database).save(
        PropDefinition(id="lantern", name="Lantern")
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/library/assets?kind=character,prop")
    assert response.status_code == 200
    assert response.json()["count"] == 2
