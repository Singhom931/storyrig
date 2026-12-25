import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftConflict, DirectorDraftStore
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.render.scene_svg import ScenePreviewRequest


def _project(store: DirectorDraftStore) -> None:
    brief = StoryBrief(
        story_id="scene-save",
        title="Scene save",
        premise="A small story prepared for scene composition tests.",
        genre="adventure",
        tone="hopeful",
        desired_scene_count=1,
        cast_ids=["hero"],
    )
    draft = StoryDraft(
        story_id="scene-save",
        title="Scene save",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="The story begins.",
                dramatic_purpose="Introduce the hero.",
                duration_seconds=2,
                character_ids=["hero"],
            )
        ],
    )
    store.create(brief, draft, actor="test")


def _composition() -> dict:
    return ScenePreviewRequest(
        id="opening", title="Opening", width=320, height=180
    ).model_dump(mode="json")


def test_scene_compositions_persist_with_optimistic_versions(tmp_path):
    database = tmp_path / "director.sqlite3"
    projects = DirectorDraftStore(database)
    _project(projects)
    store = SceneCompositionStore(database)

    assert store.get("scene-save") == {
        "scene_requests": {}, "version": 0, "updated_at": None
    }
    saved = store.save(
        "scene-save", {"opening": _composition()},
        expected_version=0, actor="studio",
    )
    assert saved["version"] == 1
    assert saved["scene_requests"]["opening"]["id"] == "opening"
    assert SceneCompositionStore(database).get("scene-save") == saved
    assert store.revisions("scene-save")[0]["actor"] == "studio"

    with pytest.raises(DirectorDraftConflict, match="Stale scene composition version"):
        store.save(
            "scene-save", {"opening": _composition()},
            expected_version=0, actor="stale-tab",
        )


def test_scene_compositions_are_locked_after_project_approval(tmp_path):
    database = tmp_path / "director.sqlite3"
    projects = DirectorDraftStore(database)
    _project(projects)
    projects.approve("scene-save", expected_version=1, approved_by="reviewer")

    with pytest.raises(DirectorDraftConflict, match="cannot change scene compositions"):
        SceneCompositionStore(database).save(
            "scene-save", {"opening": _composition()},
            expected_version=0, actor="studio",
        )


def test_scene_composition_api_saves_reads_and_rejects_stale_version(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _project(DirectorDraftStore(database))

    with TestClient(app) as client:
        payload = {
            "scene_requests": {"opening": _composition()},
            "expected_version": 0,
            "updated_by": "studio",
        }
        saved = client.put("/api/v1/director/projects/scene-save/scenes", json=payload)
        assert saved.status_code == 200
        assert saved.json()["version"] == 1

        loaded = client.get("/api/v1/director/projects/scene-save/scenes")
        assert loaded.status_code == 200
        assert loaded.json()["scene_requests"]["opening"]["id"] == "opening"

        stale = client.put("/api/v1/director/projects/scene-save/scenes", json=payload)
        assert stale.status_code == 409

        revisions = client.get(
            "/api/v1/director/projects/scene-save/scenes/revisions"
        )
        assert revisions.status_code == 200
        assert revisions.json()["revisions"][0]["version"] == 1



def test_attach_library_asset_to_scene_background(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    _project(DirectorDraftStore(database))
    image_path = tmp_path / "background.png"
    Image.new("RGB", (640, 360), "navy").save(image_path)

    with TestClient(app) as client:
        uploaded = client.post(
            "/api/v1/assets",
            files={"file": ("background.png", image_path.read_bytes(), "image/png")},
            data={
                "name": "Night sky",
                "provenance": json.dumps({"source_kind": "user_upload"}),
                "license": json.dumps({"license_name": "CC0-1.0"}),
            },
        )
        assert uploaded.status_code == 201
        asset_id = uploaded.json()["id"]

        attached = client.post(
            "/api/v1/director/projects/scene-save/scenes/opening/assets/background",
            json={
                "asset_id": asset_id,
                "expected_version": 0,
                "updated_by": "asset-library",
            },
        )
        assert attached.status_code == 200
        result = attached.json()
        assert result["version"] == 1
        assert result["attached_asset_id"] == asset_id
        assert result["scene_id"] == "opening"
        composition = result["scene_requests"]["opening"]
        layer = composition["environment_layers"][0]
        assert layer["id"] == f"image_{asset_id}"
        assert layer["z_index"] == -100
        assert layer["shapes"][0]["kind"] == "image"
        assert layer["shapes"][0]["asset_id"] == asset_id
        assert layer["shapes"][0]["width"] == 1280
        assert layer["shapes"][0]["height"] == 720

        preview = client.post("/api/v1/scenes/preview", json=composition)
        assert preview.status_code == 200
        assert f"/api/v1/assets/{asset_id}/file" in preview.json()["svg"]


def test_attach_library_asset_rejects_stale_version_and_unknown_scene(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _project(DirectorDraftStore(database))

    with TestClient(app) as client:
        stale = client.post(
            "/api/v1/director/projects/scene-save/scenes/opening/assets/background",
            json={
                "asset_id": "not_registered",
                "expected_version": 1,
                "updated_by": "test",
            },
        )
        assert stale.status_code == 404
        assert stale.json()["detail"] == "Image asset not found."

        missing_scene = client.post(
            "/api/v1/director/projects/scene-save/scenes/not-a-scene/assets/background",
            json={
                "asset_id": "not_registered",
                "expected_version": 0,
                "updated_by": "test",
            },
        )
        assert missing_scene.status_code == 404
