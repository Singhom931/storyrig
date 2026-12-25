import pytest
from fastapi.testclient import TestClient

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
