from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.charai_library import CharAICharacterDefinition, CharAICharacterLibrary


def _save_character(database) -> None:
    CharAICharacterLibrary(database).save(
        CharAICharacterDefinition(
            id="mara",
            name="Mara",
            kind="human",
            form="skin",
            definition={"name": "mara", "look": "v2"},
        )
    )


def test_manual_charai_action_preview_renders_validated_timeline(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _save_character(database)
    captured = {}

    def fake_render(characters, times, *, duration_seconds):
        captured["character"] = characters[0]
        captured["times"] = times
        captured["duration"] = duration_seconds
        return ["<svg/>" for _ in times]

    monkeypatch.setattr("storyrig.api.animation.render_charai_svg_frames", fake_render)

    response = TestClient(app).post(
        "/api/v1/animation/actions/preview",
        json={
            "character_id": "mara",
            "duration_seconds": 4,
            "actions": [
                {"time_seconds": 0, "action": "walk(to=900, speed=1.2, gait=stroll)"},
                {"time_seconds": 2, "action": "wave(hand=both)"},
            ],
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["mode"] == "manual_action_timeline"
    assert [item["action"] for item in payload["actions"]] == [
        "walk(to=900, speed=1.2, gait=stroll)",
        "wave(hand=both)",
    ]
    assert captured["duration"] == 4
    assert len(captured["times"]) >= 3
    assert [item.time_seconds for item in captured["character"].actions] == [0, 2]


def test_manual_charai_action_preview_rejects_unsafe_actions(tmp_path, monkeypatch) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _save_character(database)

    response = TestClient(app).post(
        "/api/v1/animation/actions/preview",
        json={
            "character_id": "mara",
            "duration_seconds": 4,
            "actions": [{"time_seconds": 0, "action": "execute(command=rm)"}],
        },
    )

    assert response.status_code == 422


def test_manual_charai_action_preview_rejects_actions_after_duration(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _save_character(database)

    response = TestClient(app).post(
        "/api/v1/animation/actions/preview",
        json={
            "character_id": "mara",
            "duration_seconds": 2,
            "actions": [{"time_seconds": 2.1, "action": "wave()"}],
        },
    )

    assert response.status_code == 422


def test_manual_charai_action_timeline_can_be_saved_and_reused(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _save_character(database)
    client = TestClient(app)
    response = client.post(
        "/api/v1/animation/library/actions",
        json={
            "character_id": "mara",
            "duration_seconds": 4,
            "performance_id": "manual_greeting",
            "name": "Manual greeting",
            "actions": [
                {"time_seconds": 0, "action": "bow(deep=1.2)"},
                {"time_seconds": 1.5, "action": "wave(hand=both)"},
            ],
        },
    )

    assert response.status_code == 201, response.text
    payload = response.json()
    assert payload["definition"]["id"] == "manual_greeting"
    assert payload["definition"]["form"] == "skin"
    assert [item["action"] for item in payload["definition"]["actions"]] == [
        "bow(deep=1.2)",
        "wave(hand=both)",
    ]
    listed = client.get("/api/v1/animation/library")
    assert listed.status_code == 200
    assert listed.json()["count"] == 1
    assert listed.json()["performances"][0]["definition"]["id"] == "manual_greeting"


def test_manual_charai_action_timeline_save_rejects_invalid_calls(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _save_character(database)
    response = TestClient(app).post(
        "/api/v1/animation/library/actions",
        json={
            "character_id": "mara",
            "duration_seconds": 4,
            "performance_id": "unsafe_timeline",
            "name": "Unsafe timeline",
            "actions": [
                {"time_seconds": 0, "action": "execute(command=rm)"}
            ],
        },
    )

    assert response.status_code == 422


def test_manual_action_preview_endpoint_uses_real_charai_renderer(
    tmp_path, monkeypatch
) -> None:
    import shutil

    import pytest

    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    CharAICharacterLibrary(database).save(
        CharAICharacterDefinition(
            id="real_mara",
            name="Mara",
            kind="human",
            form="skin",
            base_character="kai",
        )
    )

    response = TestClient(app).post(
        "/api/v1/animation/actions/preview",
        json={
            "character_id": "real_mara",
            "duration_seconds": 2,
            "actions": [
                {"time_seconds": 0, "action": "bow(deep=1.2)"},
                {"time_seconds": 1, "action": "wave(hand=both)"},
            ],
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["engine"] == "CharAI"
    assert len(payload["frames"]) >= 3
    assert all(frame.startswith("<svg") for frame in payload["frames"])
    assert all('viewBox="0 0 1280 720"' in frame for frame in payload["frames"])
