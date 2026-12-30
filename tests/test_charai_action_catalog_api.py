from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.render.charai_renderer import charai_action_catalog_details


def test_charai_action_catalog_exposes_validated_metadata() -> None:
    actions = charai_action_catalog_details()
    by_name = {item["name"]: item for item in actions}

    assert "bow" in by_name
    assert by_name["bow"]["category"] == "social"
    assert by_name["bow"]["example"] == "bow(deep=1.4)"
    assert by_name["bow"]["forms"] == ["skin", "puppet"]
    assert by_name["face"]["forms"] == ["skin"]
    assert by_name["bow"]["parameters"] == [
        {"name": "deep", "type": "number", "min": 0.5, "max": 2}
    ]
    assert by_name["walk"]["channel"] == "body"
    assert by_name["face"]["channel"] == "face"


def test_charai_action_catalog_api_lists_actions_and_categories() -> None:
    response = TestClient(app).get("/api/v1/library/charai-characters/actions")

    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] > 50
    assert {"movement", "social", "combat", "pose", "emotion"} <= set(
        payload["categories"]
    )
    assert any(item["name"] == "bow" for item in payload["actions"])


def test_charai_action_catalog_api_filters_by_query_and_category() -> None:
    client = TestClient(app)
    response = client.get(
        "/api/v1/library/charai-characters/actions",
        params={"q": "walk", "category": "movement"},
    )

    assert response.status_code == 200
    actions = response.json()["actions"]
    assert actions
    assert all(item["category"] == "movement" for item in actions)
    assert any(item["name"] == "walk" for item in actions)


def test_choreography_templates_are_valid_for_their_declared_rig_forms() -> None:
    from storyrig.render.charai_renderer import (
        CharAIActionKeyframe,
        CharAIRenderCharacter,
        charai_choreography_templates,
    )

    templates = charai_choreography_templates()
    assert len(templates) >= 8
    for template in templates:
        assert template["duration_seconds"] > 0
        assert template["actions"]
        for form in template["forms"]:
            CharAIRenderCharacter(
                id=f"template_{template['id']}_{form}",
                form=form,
                base_character="kai" if form == "skin" else "dog",
                actions=[
                    CharAIActionKeyframe.model_validate(action)
                    for action in template["actions"]
                ],
            )


def test_choreography_template_api_filters_by_character_form() -> None:
    from fastapi.testclient import TestClient

    from storyrig.api.app import app

    client = TestClient(app)
    skin_response = client.get(
        "/api/v1/library/charai-characters/actions/templates",
        params={"form": "skin"},
    )
    puppet_response = client.get(
        "/api/v1/library/charai-characters/actions/templates",
        params={"form": "puppet"},
    )

    assert skin_response.status_code == 200
    assert puppet_response.status_code == 200
    skin = skin_response.json()["templates"]
    puppet = puppet_response.json()["templates"]
    assert skin and puppet
    assert all("skin" in item["forms"] for item in skin)
    assert all("puppet" in item["forms"] for item in puppet)
    assert any(item["id"] == "combat_exchange" for item in skin)
    assert any(item["id"] == "playful_puppet" for item in puppet)
