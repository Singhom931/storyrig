from __future__ import annotations

from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_project_browser_serves_only_built_frontend_modules() -> None:
    with TestClient(app) as client:
        api_asset = client.get("/static/api.js")
        browser_asset = client.get("/static/project-browser.js")
        unknown_asset = client.get("/static/unlisted.js")

    assert api_asset.status_code == 200
    assert "class StoryRigApi" in api_asset.text
    assert browser_asset.status_code == 200
    assert 'new StoryRigApi()' in browser_asset.text
    assert unknown_asset.status_code == 404
