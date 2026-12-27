from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.scene_template_designer import scene_template_designer_page


def test_scene_template_designer_route_is_registered() -> None:
    client = TestClient(app)
    response = client.get("/scene-template-designer")

    assert response.status_code == 200
    assert 'id="template-form"' in response.text
    assert 'id="scene-json"' in response.text
    assert 'id="preview-button"' in response.text
    assert 'href="/prop-designer"' in response.text
    assert 'href="/scene-studio"' in response.text
    assert 'href="/scene-template-designer"' in client.get("/").text


def test_scene_template_designer_page_exposes_versioned_editor_controls() -> None:
    html = scene_template_designer_page().body.decode()

    assert "expected_version" in html
    assert "/api/v1/library/scene-templates" in html
    assert "/api/v1/scenes/preview" in html
    assert "Existing story scenes are unchanged" in html
    assert "Scene composition JSON" in html
