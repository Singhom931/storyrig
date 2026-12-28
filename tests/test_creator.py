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



def test_asset_library_workspace_is_served():
    response = TestClient(app).get("/assets")

    assert response.status_code == 200
    assert "StoryRig Asset Library" in response.text
    assert "/api/v1/assets" in response.text
    assert "Import asset" in response.text
    assert "Copy asset ID" in response.text
    assert "Use as scene background" in response.text
    assert "Attach to scene" in response.text
    assert "Generate with AI" in response.text
    assert "/api/v1/ai/images/generate" in response.text
    assert 'href="/create"' in response.text


def test_creator_video_flow_checks_brief_and_reports_api_connectivity_errors():
    response = TestClient(app).get("/create")

    assert response.status_code == 200
    assert "uniqueItems:true" in response.text
    assert "new Set(items).size===items.length" in response.text
    assert "validIds(brief.cast_ids)" in response.text
    assert "validIds(brief.location_ids)" in response.text
    assert "Could not reach the StoryRig API" in response.text
    assert "story_" in response.text
    assert "Copy JSON" in response.text
    assert "Download JSON" in response.text
    assert "navigator.clipboard.writeText" in response.text
    assert "View full generated JSON" in response.text
    assert "saved_in" in response.text
    assert ".storyrig/director.sqlite3" in response.text


def test_creator_can_generate_and_persist_original_charai_cast() -> None:
    page = TestClient(app).get("/create")
    assert page.status_code == 200
    assert '/static/charai-library-humans.js' in page.text
    assert (
        'value="include_generated">Use selected characters and generate the remaining cast'
        in page.text
    )
    assert "generateAndSaveOriginalCast" in page.text
    assert "/api/v1/library/charai-characters" in page.text
    assert "brief.cast_profiles={...brief.cast_profiles,...generatedProfiles}" in page.text
    assert "Select at least one saved CharAI character" in page.text
