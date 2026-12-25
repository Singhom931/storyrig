from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_creator_workspace_is_served():
    response = TestClient(app).get("/create")

    assert response.status_code == 200
    assert "StoryRig Creator" in response.text
    assert "Describe what you want" in response.text
    assert "/api/v1/ai/generate" in response.text
    assert "/api/v1/director/drafts/generate" in response.text
    assert 'href="/studio"' in response.text


def test_existing_studio_workspace_remains_available():
    response = TestClient(app).get("/studio")

    assert response.status_code == 200
    assert "StoryRig" in response.text
    assert "dialogueLab" in response.text
