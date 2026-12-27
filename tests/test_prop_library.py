# ruff: noqa: E501
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.prop_library import PropLibraryConflict, PropLibraryStore
from storyrig.core.props import PropDefinition


def test_prop_library_persists_searches_and_rejects_stale_writes(tmp_path):
    database = tmp_path / "director.sqlite3"
    store = PropLibraryStore(database)
    first = PropDefinition(id="brass_key", name="Brass key", width=18, height=8, material="metal")
    stored = store.save(first)

    reopened = PropLibraryStore(database)
    assert reopened.get("brass_key") == stored
    assert [item.definition.id for item in reopened.list("Brass")] == ["brass_key"]
    updated = first.model_copy(update={"color": "#167C80", "width": 20})
    assert reopened.save(updated, expected_version=1).version == 2

    try:
        reopened.save(first, expected_version=1)
    except PropLibraryConflict as exc:
        assert "current version is 2" in str(exc)
    else:
        raise AssertionError("stale prop updates must conflict")

    assert reopened.delete("brass_key", expected_version=2)
    assert reopened.get("brass_key") is None


def test_in_memory_prop_library_persists_across_operations():
    store = PropLibraryStore(":memory:")
    prop = PropDefinition(id="lantern", name="Lantern", material="glass")

    created = store.save(prop)
    assert store.get("lantern") == created
    assert [item.definition.id for item in store.list()] == ["lantern"]

    updated = prop.model_copy(update={"color": "#167C80"})
    assert store.save(updated, expected_version=1).version == 2
    assert store.get("lantern").definition.color == "#167C80"


def test_prop_library_api_supports_versioned_create_update_search_and_delete(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {
        "id": "brass_key",
        "name": "Brass key",
        "width": 18,
        "height": 8,
        "color": "#A87942",
        "material": "metal",
    }

    with TestClient(app) as client:
        created = client.post("/api/v1/library/props", json=payload)
        assert created.status_code == 201
        assert created.json()["version"] == 1

        listed = client.get("/api/v1/library/props?q=Brass")
        assert listed.status_code == 200
        assert listed.json()["count"] == 1
        assert listed.json()["props"][0]["definition"]["material"] == "metal"

        fetched = client.get("/api/v1/library/props/brass_key")
        assert fetched.status_code == 200
        assert fetched.json()["definition"]["name"] == "Brass key"

        changed = {**payload, "color": "#167C80", "width": 20}
        updated = client.put(
            "/api/v1/library/props/brass_key",
            json={"prop": changed, "expected_version": 1},
        )
        assert updated.status_code == 200
        assert updated.json()["version"] == 2

        mismatch = client.put(
            "/api/v1/library/props/brass_key",
            json={"prop": {**changed, "id": "other_key"}, "expected_version": 2},
        )
        assert mismatch.status_code == 422

        stale = client.request(
            "DELETE", "/api/v1/library/props/brass_key", json={"expected_version": 1}
        )
        assert stale.status_code == 409
        deleted = client.request(
            "DELETE", "/api/v1/library/props/brass_key", json={"expected_version": 2}
        )
        assert deleted.status_code == 204
        assert client.get("/api/v1/library/props/brass_key").status_code == 404
