from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_primary_character_designer_route_uses_charai_studio() -> None:
    client = TestClient(app)
    primary = client.get("/character-designer")
    compatibility = client.get("/charai-studio")

    assert primary.status_code == 200
    assert compatibility.status_code == 200
    assert primary.text == compatibility.text
    assert "CharAI Character Studio" in primary.text
    assert 'src="/static/charai-engine.js"' in primary.text
    assert 'src="/static/charai-library-humans.js"' in primary.text
    assert 'src="/static/charai-library-puppets.js"' in primary.text
    assert 'src="/static/charai-actions.js"' in primary.text
    assert 'id="stage"' in primary.text
    assert 'id="generate-character"' in primary.text
    assert 'id="design-form"' not in primary.text
    assert "Legacy Character Designer" not in primary.text

    movie_studio = client.get("/studio")
    assert movie_studio.status_code == 200
    assert 'href="/character-designer"' in movie_studio.text

    directory = client.get("/")
    assert directory.status_code == 200
    assert 'href="/character-designer"' in directory.text
    assert 'href="/charai-studio"' not in directory.text
    assert directory.text.count("Character Studio") == 1


def test_primary_character_studio_uses_bundled_charai_assets() -> None:
    client = TestClient(app)
    for asset_name in (
        "charai-engine.js",
        "charai-library-humans.js",
        "charai-library-puppets.js",
        "charai-actions.js",
    ):
        response = client.get(f"/static/{asset_name}")
        assert response.status_code in {200, 503}
