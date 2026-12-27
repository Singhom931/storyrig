# ruff: noqa: E501
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.scene_library import (
    SceneTemplateDefinition,
    SceneTemplateLibraryConflict,
    SceneTemplateLibraryStore,
)
from storyrig.render.scene_svg import ScenePreviewRequest


def scene_template_payload() -> dict[str, object]:
    return {
        "id": "market_square",
        "name": "Market Square",
        "description": "A bright outdoor market with a prop stall.",
        "scene": {
            "id": "market_scene",
            "title": "Market Square",
            "width": 1600,
            "height": 900,
            "background_color": "#DCE8F2",
            "environment_layers": [
                {
                    "id": "market_backdrop",
                    "z_index": -10,
                    "parallax_factor": 0.4,
                    "shapes": [
                        {
                            "kind": "rect",
                            "x": 0,
                            "y": 0,
                            "width": 1600,
                            "height": 900,
                            "fill": "#DCE8F2",
                        }
                    ],
                }
            ],
            "loose_props": [
                {
                    "definition": {
                        "id": "market_lantern",
                        "name": "Market lantern",
                        "width": 20,
                        "height": 36,
                        "color": "#D49A38",
                        "material": "metal",
                    },
                    "position": {"x": 320, "y": 60},
                }
            ],
            "characters": [],
        },
    }


def test_scene_template_library_persists_searches_and_rejects_stale_writes(tmp_path):
    database = tmp_path / "director.sqlite3"
    definition = SceneTemplateDefinition.model_validate(scene_template_payload())
    store = SceneTemplateLibraryStore(database)
    stored = store.save(definition)

    reopened = SceneTemplateLibraryStore(database)
    assert reopened.get("market_square") == stored
    assert [item.definition.id for item in reopened.list("outdoor market")] == [
        "market_square"
    ]
    changed = definition.model_copy(update={"description": "Updated market set"})
    assert reopened.save(changed, expected_version=1).version == 2

    try:
        reopened.save(definition, expected_version=1)
    except SceneTemplateLibraryConflict as exc:
        assert "current version is 2" in str(exc)
    else:
        raise AssertionError("stale scene-template updates must conflict")

    assert reopened.delete("market_square", expected_version=2)
    assert reopened.get("market_square") is None


def test_in_memory_scene_template_library_persists_across_operations():
    store = SceneTemplateLibraryStore(":memory:")
    definition = SceneTemplateDefinition.model_validate(scene_template_payload())
    created = store.save(definition)

    assert store.get("market_square") == created
    assert [item.definition.id for item in store.list()] == ["market_square"]


def test_scene_template_library_api_supports_versioned_crud(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = scene_template_payload()

    with TestClient(app) as client:
        created = client.post("/api/v1/library/scene-templates", json=payload)
        assert created.status_code == 201
        assert created.json()["version"] == 1

        listed = client.get("/api/v1/library/scene-templates?q=Market")
        assert listed.status_code == 200
        assert listed.json()["count"] == 1
        assert listed.json()["templates"][0]["definition"]["scene"]["width"] == 1600

        fetched = client.get("/api/v1/library/scene-templates/market_square")
        assert fetched.status_code == 200
        assert fetched.json()["definition"]["scene"]["environment_layers"][0]["id"] == (
            "market_backdrop"
        )

        changed = {
            **payload,
            "description": "A revised outdoor market.",
            "scene": {**payload["scene"], "background_color": "#E8F0D8"},
        }
        updated = client.put(
            "/api/v1/library/scene-templates/market_square",
            json={"template": changed, "expected_version": 1},
        )
        assert updated.status_code == 200
        assert updated.json()["version"] == 2

        mismatch = client.put(
            "/api/v1/library/scene-templates/market_square",
            json={
                "template": {**changed, "id": "another_template"},
                "expected_version": 2,
            },
        )
        assert mismatch.status_code == 422

        stale = client.request(
            "DELETE",
            "/api/v1/library/scene-templates/market_square",
            json={"expected_version": 1},
        )
        assert stale.status_code == 409
        deleted = client.request(
            "DELETE",
            "/api/v1/library/scene-templates/market_square",
            json={"expected_version": 2},
        )
        assert deleted.status_code == 204
        assert client.get(
            "/api/v1/library/scene-templates/market_square"
        ).status_code == 404
