from types import SimpleNamespace

from fastapi.testclient import TestClient

from storyrig.api import scene_template_application as application
from storyrig.api.app import app
from storyrig.core.rig import build_default_rig
from storyrig.core.scene_library import SceneTemplateDefinition


def template_definition() -> SceneTemplateDefinition:
    return SceneTemplateDefinition.model_validate(
        {
            "id": "market_template",
            "name": "Market template",
            "description": "Reusable market environment.",
            "scene": {
                "id": "template_scene",
                "title": "Template title",
                "width": 1600,
                "height": 900,
                "background_color": "#DCE8F2",
                "characters": [],
                "environment_layers": [],
                "loose_props": [],
            },
        }
    )


def test_apply_scene_template_preserves_scene_and_character_identity(monkeypatch):
    template = SimpleNamespace(definition=template_definition(), version=1)
    original_character = {
        "definition": {"id": "story_actor_1", "name": "Maya"},
        "rig": build_default_rig("story_actor_1").model_dump(mode="json"),
        "position": {"x": 180, "y": 620},
        "z_index": 3,
    }
    original_scenes = {
        "scene_1": {
            "id": "scene_1",
            "title": "The actual story scene",
            "width": 1280,
            "height": 720,
            "characters": [original_character],
            "environment_layers": [],
            "loose_props": [],
        },
        "scene_2": {
            "id": "scene_2",
            "title": "Untouched scene",
            "width": 1280,
            "height": 720,
            "characters": [],
        },
    }

    class TemplateStore:
        def __init__(self, _path):
            pass

        def get(self, template_id):
            return template if template_id == "market_template" else None

    class DraftStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            return SimpleNamespace(
                status="pending_approval",
                version=1,
                draft=SimpleNamespace(scenes=[SimpleNamespace(id="scene_1")]),
            )

    class CompositionStore:
        def __init__(self, _path):
            self.saved = None

        def get(self, _story_id):
            return {
                "scene_requests": original_scenes,
                "version": 4,
                "updated_at": None,
            }

        def save(
            self,
            _story_id,
            scenes,
            *,
            expected_version,
            expected_project_version,
            actor,
        ):
            assert expected_version == 4
            assert expected_project_version == 1
            assert actor == "test"
            self.saved = scenes
            return {"scene_requests": scenes, "version": 5, "updated_at": "now"}

    composition_store = CompositionStore("unused")
    monkeypatch.setattr(application, "SceneTemplateLibraryStore", TemplateStore)
    monkeypatch.setattr(application, "DirectorDraftStore", DraftStore)
    monkeypatch.setattr(
        application, "SceneCompositionStore", lambda _path: composition_store
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/story_1/scenes/apply-template",
            json={
                "template_id": "market_template",
                "expected_template_version": 1,
                "scene_id": "scene_1",
                "expected_version": 4,
                "expected_project_version": 1,
                "updated_by": "test",
            },
        )

    assert response.status_code == 200
    result = response.json()
    assert result["version"] == 5
    assert result["preserved_character_count"] == 1
    applied = composition_store.saved["scene_1"]
    assert applied["id"] == "scene_1"
    assert applied["title"] == "The actual story scene"
    assert applied["width"] == 1600
    assert applied["characters"] == [original_character]
    assert composition_store.saved["scene_2"] == original_scenes["scene_2"]


def test_apply_scene_template_requires_existing_composition(monkeypatch):
    template = SimpleNamespace(definition=template_definition(), version=1)

    class TemplateStore:
        def __init__(self, _path):
            pass

        def get(self, _template_id):
            return template

    class DraftStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            return SimpleNamespace(
                status="pending_approval",
                version=1,
                draft=SimpleNamespace(scenes=[SimpleNamespace(id="scene_1")]),
            )

    class CompositionStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            return {"scene_requests": {}, "version": 0, "updated_at": None}

    monkeypatch.setattr(application, "SceneTemplateLibraryStore", TemplateStore)
    monkeypatch.setattr(application, "DirectorDraftStore", DraftStore)
    monkeypatch.setattr(application, "SceneCompositionStore", CompositionStore)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/story_1/scenes/apply-template",
            json={
                "template_id": "market_template",
                "expected_template_version": 1,
                "scene_id": "scene_1",
                "expected_version": 0,
                "expected_project_version": 1,
                "updated_by": "test",
            },
        )

    assert response.status_code == 409
    assert "preserve its story character identities" in response.json()["detail"]


def test_apply_scene_template_rejects_stale_project_version(monkeypatch):
    template = SimpleNamespace(definition=template_definition(), version=1)

    class TemplateStore:
        def __init__(self, _path):
            pass

        def get(self, _template_id):
            return template

    class DraftStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            return SimpleNamespace(
                status="pending_approval",
                version=2,
                draft=SimpleNamespace(scenes=[SimpleNamespace(id="scene_1")]),
            )

    class CompositionStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            raise AssertionError("stale project must be rejected before composition reads")

    monkeypatch.setattr(application, "SceneTemplateLibraryStore", TemplateStore)
    monkeypatch.setattr(application, "DirectorDraftStore", DraftStore)
    monkeypatch.setattr(application, "SceneCompositionStore", CompositionStore)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/story_1/scenes/apply-template",
            json={
                "template_id": "market_template",
                "expected_template_version": 1,
                "scene_id": "scene_1",
                "expected_version": 4,
                "expected_project_version": 1,
                "updated_by": "test",
            },
        )

    assert response.status_code == 409
    assert "Stale story project version" in response.json()["detail"]


def test_apply_scene_template_rejects_scene_not_in_story(monkeypatch):
    template = SimpleNamespace(definition=template_definition(), version=1)

    class TemplateStore:
        def __init__(self, _path):
            pass

        def get(self, _template_id):
            return template

    class DraftStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            return SimpleNamespace(
                status="pending_approval",
                version=1,
                draft=SimpleNamespace(scenes=[SimpleNamespace(id="scene_2")]),
            )

    class CompositionStore:
        def __init__(self, _path):
            pass

        def get(self, _story_id):
            raise AssertionError("unknown story scene must be rejected before composition reads")

    monkeypatch.setattr(application, "SceneTemplateLibraryStore", TemplateStore)
    monkeypatch.setattr(application, "DirectorDraftStore", DraftStore)
    monkeypatch.setattr(application, "SceneCompositionStore", CompositionStore)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/story_1/scenes/apply-template",
            json={
                "template_id": "market_template",
                "expected_template_version": 1,
                "scene_id": "scene_1",
                "expected_version": 4,
                "expected_project_version": 1,
                "updated_by": "test",
            },
        )

    assert response.status_code == 404
    assert "Target scene is not part of this story" in response.json()["detail"]
