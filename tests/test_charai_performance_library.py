from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.charai_library import CharAICharacterDefinition, CharAICharacterLibrary
from storyrig.core.charai_performance_library import (
    CharAIPerformanceConflict,
    CharAIPerformanceDefinition,
    CharAIPerformanceLibrary,
)
from storyrig.render.charai_renderer import CharAIActionKeyframe


def performance(
    performance_id: str = "greeting",
) -> CharAIPerformanceDefinition:
    return CharAIPerformanceDefinition(
        id=performance_id,
        name="Friendly greeting",
        form="skin",
        prompt="The character waves hello.",
        duration_seconds=3,
        interpretation=["Wave"],
        actions=[
            CharAIActionKeyframe(time_seconds=0, action="hi()"),
            CharAIActionKeyframe(time_seconds=1.5, action="stand()"),
        ],
    )


def test_charai_performance_library_persists_searches_and_versions(tmp_path) -> None:
    database = tmp_path / "director.sqlite3"
    library = CharAIPerformanceLibrary(database)
    created = library.save(performance())
    assert created.version == 1

    reopened = CharAIPerformanceLibrary(database)
    assert reopened.get("greeting") == created
    assert [item.definition.id for item in reopened.list("Friendly")] == ["greeting"]

    updated = reopened.save(
        performance().model_copy(update={"name": "Warm greeting"}),
        expected_version=1,
    )
    assert updated.version == 2
    with pytest.raises(CharAIPerformanceConflict, match="current version is 2"):
        reopened.save(performance(), expected_version=1)
    assert reopened.delete("greeting", expected_version=2)
    assert reopened.get("greeting") is None


def test_charai_performance_library_rejects_duplicate_and_invalid_puppet_action() -> None:
    library = CharAIPerformanceLibrary(":memory:")
    library.save(performance())
    with pytest.raises(CharAIPerformanceConflict, match="already exists"):
        library.save(performance())

    with pytest.raises(ValueError, match="species-compatible"):
        CharAIPerformanceDefinition(
            id="puppet_wave",
            name="Puppet wave",
            form="puppet",
            prompt="A puppet waves.",
            duration_seconds=2,
            interpretation=["Wave"],
            actions=[CharAIActionKeyframe(time_seconds=0, action="punchblock()")],
        )


def test_reusable_charai_performance_api_round_trip(tmp_path, monkeypatch) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    CharAICharacterLibrary(database).save(
        CharAICharacterDefinition(
            id="mara",
            name="Mara",
            kind="human",
            form="skin",
            definition={"name": "mara", "look": "v2"},
        )
    )

    with TestClient(app) as client:
        payload = {
            "character_id": "mara",
            "prompt": "The character waves hello.",
            "duration_seconds": 3,
            "performance_id": "friendly_wave",
            "name": "Friendly wave",
        }
        created = client.post("/api/v1/animation/library", json=payload)
        assert created.status_code == 201, created.text
        assert created.json()["version"] == 1
        assert created.json()["definition"]["actions"][0]["action"] == "hi()"

        edited_actions = created.json()["definition"]["actions"]
        edited_actions[0] = {**edited_actions[0], "time_seconds": 0.25, "action": "stand()"}
        updated = client.put(
            "/api/v1/animation/library/friendly_wave",
            json={
                "expected_version": 1,
                "name": "Friendly wave edited",
                "prompt": "The character waves hello.",
                "duration_seconds": 4,
                "interpretation": ["Pause", "Wave"],
                "actions": edited_actions,
            },
        )
        assert updated.status_code == 200, updated.text
        assert updated.json()["version"] == 2
        assert updated.json()["definition"]["actions"][0]["time_seconds"] == 0.25
        assert updated.json()["definition"]["actions"][0]["action"] == "stand()"
        stale = client.put(
            "/api/v1/animation/library/friendly_wave",
            json={
                "expected_version": 1,
                "name": "Stale edit",
                "prompt": "The character waves hello.",
                "duration_seconds": 4,
                "interpretation": ["Wave"],
                "actions": edited_actions,
            },
        )
        assert stale.status_code == 409

        listed = client.get("/api/v1/animation/library?q=Friendly")
        assert listed.status_code == 200
        assert listed.json()["count"] == 1

        fetched = client.get("/api/v1/animation/library/friendly_wave")
        assert fetched.status_code == 200
        assert fetched.json()["definition"]["form"] == "skin"

        duplicate = client.post("/api/v1/animation/library", json=payload)
        assert duplicate.status_code == 409

        deleted = client.request(
            "DELETE",
            "/api/v1/animation/library/friendly_wave",
            json={"expected_version": 2},
        )
        assert deleted.status_code == 204
        assert client.get("/api/v1/animation/library/friendly_wave").status_code == 404



def test_missing_prompt_performance_is_compiled_and_cached_for_reuse(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    CharAICharacterLibrary(database).save(
        CharAICharacterDefinition(
            id="mara",
            name="Mara",
            kind="human",
            form="skin",
            definition={"name": "mara"},
        )
    )

    request = {
        "character_id": "mara",
        "prompt": (
            "The character smiles, nods, sighs, gasps, beckons, points, "
            "picks up the lantern, sits down, and puts down the lantern."
        ),
        "duration_seconds": 8,
    }
    with TestClient(app) as client:
        first = client.post("/api/v1/animation/library/resolve", json=request)
        assert first.status_code == 200, first.text
        first_payload = first.json()
        assert first_payload["reused"] is False
        assert first_payload["version"] == 1
        assert first_payload["definition"]["interpretation"] == [
            "Smile",
            "Nod",
            "Sigh",
            "Gasp",
            "Beckon",
            "Point",
            "Pickup",
            "Sit",
            "Putdown",
        ]
        assert [item["action"] for item in first_payload["definition"]["actions"]] == [
            "face(mood=happy)",
            "nod()",
            "sigh()",
            "gasp()",
            "beckon()",
            "point()",
            "pickup(prop=StoryProp0)",
            "sit(on=chair)",
            "putdown()",
        ]

        second = client.post("/api/v1/animation/library/resolve", json=request)
        assert second.status_code == 200, second.text
        assert second.json()["reused"] is True
        assert second.json()["performance_id"] == first_payload["performance_id"]
        assert second.json()["definition"] == first_payload["definition"]

        saved = CharAIPerformanceLibrary(database).get(
            first_payload["performance_id"]
        )
        assert saved is not None
        assert saved.version == 1



def test_unknown_action_prompt_uses_configured_specialist_and_persists_result(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    CharAICharacterLibrary(database).save(
        CharAICharacterDefinition(
            id="mara",
            name="Mara",
            kind="human",
            form="skin",
            definition={"name": "mara"},
        )
    )
    captured = {}

    class FakeActionProvider:
        def generate_structured(
            self, *, system_prompt, user_prompt, output_schema, schema_name
        ):
            captured["system_prompt"] = system_prompt
            captured["user_prompt"] = user_prompt
            captured["schema_name"] = schema_name
            return {
                "interpretation": ["Moonwalk", "Dance"],
                "actions": [
                    {
                        "time_seconds": 0,
                        "action": "walk(to=900, speed=1.2, gait=stroll)",
                    },
                    {"time_seconds": 2, "action": "dance(times=2)"},
                ],
            }

    monkeypatch.setattr(
        "storyrig.api.animation.create_director_provider_from_env",
        lambda: FakeActionProvider(),
    )
    request = {
        "character_id": "mara",
        "prompt": "Perform a moonwalk while juggling glowing lanterns.",
        "duration_seconds": 6,
    }
    with TestClient(app) as client:
        response = client.post("/api/v1/animation/library/resolve", json=request)

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["reused"] is False
    assert payload["definition"]["interpretation"] == ["Moonwalk", "Dance"]
    assert [item["action"] for item in payload["definition"]["actions"]] == [
        "walk(to=900, speed=1.2, gait=stroll)",
        "dance(times=2)",
    ]
    assert captured["schema_name"] == "storyrig_action_performance"
    assert "installed safe action names" in captured["system_prompt"].lower()
    assert "moonwalk" in captured["user_prompt"].lower()
    assert CharAIPerformanceLibrary(database).get(payload["performance_id"]) is not None
