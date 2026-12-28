from __future__ import annotations

from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_charai_studio_serves_pinned_engine_and_character_libraries() -> None:
    client = TestClient(app)
    page = client.get("/charai-studio")
    assert page.status_code == 200
    assert "/static/charai-engine.js" in page.text
    assert "/static/charai-library-humans.js" in page.text
    assert "/static/charai-library-puppets.js" in page.text
    assert "/static/charai-actions.js" in page.text

    engine = client.get("/static/charai-engine.js")
    assert engine.status_code == 200
    assert len(engine.content) > 1_000_000
    assert "Char.mount" in engine.text

    for asset in (
        "charai-library-humans.js",
        "charai-library-puppets.js",
        "charai-actions.js",
    ):
        response = client.get(f"/static/{asset}")
        assert response.status_code == 200
        assert "CharAI" in response.text


def test_charai_library_defaults_original_designs_to_user_created_license() -> None:
    from storyrig.core.charai_library import CharAICharacterDefinition

    definition = CharAICharacterDefinition(
        id="custom_cat",
        name="Custom Cat",
        kind="creature",
        form="puppet",
        definition={"name": "custom_cat", "body": {"length": 80}},
    )
    assert definition.license_name == "User-created"
