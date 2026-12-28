from __future__ import annotations

from fastapi.testclient import TestClient
from PIL import Image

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



def test_asset_catalog_api_exposes_uploaded_image_review_metadata(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    source = tmp_path / "forest.png"
    Image.new("RGB", (320, 160), "green").save(source)

    with TestClient(app) as client:
        upload = client.post(
            "/api/v1/assets",
            files={"file": ("forest.png", source.read_bytes(), "image/png")},
            data={
                "name": "Forest Background",
                "asset_id": "forest",
                "tags": "environment,forest",
                "provenance": (
                    '{"source_kind":"user_upload","creator":"test artist",'
                    '"source_reference":"upload-42"}'
                ),
                "license": (
                    '{"license_name":"CC-BY-4.0","attribution":"Test artist",'
                    '"source_url":"https://example.test/forest"}'
                ),
            },
        )
        assert upload.status_code == 201

        response = client.get("/api/v1/library/assets?kind=image")
        assert response.status_code == 200
        asset = response.json()["assets"][0]

    assert asset["asset_id"] == "image:forest"
    assert asset["provenance"]["creator"] == "test artist"
    assert asset["license"]["license_name"] == "CC-BY-4.0"
    assert asset["license"]["attribution"] == "Test artist"
    assert len(asset["sha256"]) == 64
    assert asset["media_type"] == "image/png"
    assert (asset["width"], asset["height"]) == (320, 160)
