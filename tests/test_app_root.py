from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_root_serves_workspace_and_route_directory():
    response = TestClient(app).get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "StoryRig" in response.text
    assert 'href="/create"' in response.text
    assert 'href="/projects"' in response.text
    assert 'href="/studio"' in response.text
    assert 'href="/assets"' in response.text
    assert 'href="/docs"' in response.text
    assert 'href="/openapi.json"' in response.text
    assert "/api/v1/scenes/preview" in response.text
    assert "/api/v1/render-jobs/production" in response.text
    assert "POST" in response.text


def test_project_browser_serves_accessible_read_only_project_listing():
    response = TestClient(app).get("/projects")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Search projects" in response.text
    assert "Filter by status" in response.text
    assert "aria-live" in response.text
    assert "Inspect project" in response.text
    assert 'id="project-browser"' in response.text
    assert 'src="/static/project-browser.js"' in response.text
    assert "scene_requests" not in response.text
    assert "/approve" not in response.text.lower()
    assert "/render" not in response.text.lower()
    assert '<button type="button">approve' not in response.text.lower()


def test_root_route_directory_does_not_replace_health_endpoint():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
