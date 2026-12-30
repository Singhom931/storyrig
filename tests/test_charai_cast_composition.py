from __future__ import annotations

import shutil

from fastapi.testclient import TestClient

from storyrig.animation.timeline import AnimationTimeline
from storyrig.api.app import app
from storyrig.core.charai_library import (
    CharAICharacterDefinition,
    CharAICharacterLibrary,
)
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.models import SceneAction, Vec2
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.render.scene_svg import (
    ScenePreviewRequest,
    SceneRenderRequest,
    render_scene_sequence,
)


def _create_saved_cast_project(database, *, save_character: bool = True) -> None:
    brief = StoryBrief(
        story_id="saved-cast-film",
        title="Mara's Journey",
        premise="Mara travels from a quiet forest to a distant stone castle.",
        genre="fantasy",
        tone="adventurous",
        target_duration_seconds=12,
        desired_scene_count=2,
        cast_ids=["mara", "dog"],
        location_ids=["forest", "castle"],
        cast_roles={"mara": "the explorer", "dog": "Mara's companion"},
        cast_profiles={
            "mara": "Saved character Mara, an explorer.",
            "dog": "Saved animal character, Mara's dog companion.",
        },
    )
    draft = StoryDraft(
        story_id="saved-cast-film",
        title="Mara's Journey",
        scenes=[
            DirectorSceneDraft(
                scene_id="forest",
                title="Forest path",
                summary="Mara begins her journey through the forest.",
                dramatic_purpose="Introduce the protagonist.",
                duration_seconds=6,
                character_ids=["mara", "dog"],
                dialogue=[
                    {
                        "speaker_id": "mara",
                        "text": "We should keep moving.",
                        "start_seconds": 0.5,
                        "end_seconds": 2.5,
                    }
                ],
                actions=[
                    SceneAction(actor_id="mara", motion="wave", duration_seconds=1),
                    SceneAction(
                        actor_id="mara",
                        motion="clap",
                        start_seconds=2,
                        duration_seconds=1,
                    ),
                    SceneAction(actor_id="mara", motion="shrug", start_seconds=3),
                    SceneAction(actor_id="dog", motion="walk"),
                    SceneAction(
                        actor_id="mara",
                        motion="punch",
                        start_seconds=4,
                        duration_seconds=1,
                        target_actor_id="dog",
                        target_reaction="recoil",
                    ),
                ],
            ),
            DirectorSceneDraft(
                scene_id="castle",
                title="Castle gate",
                summary="Mara reaches the distant castle.",
                dramatic_purpose="Show the journey's destination.",
                duration_seconds=6,
                character_ids=["mara", "dog"],
                actions=[SceneAction(actor_id="mara", motion="walk")],
                starting_positions={"mara": Vec2(x=360, y=560)},
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")
    if save_character:
        library = CharAICharacterLibrary(database)
        library.save(
            CharAICharacterDefinition(
                id="mara",
                name="Mara",
                kind="human",
                form="skin",
                prompt="An explorer with a braided hairstyle and amber eyes.",
                base_character="kai",
                definition={},
            )
        )
        library.save(
            CharAICharacterDefinition(
                id="dog",
                name="Dog",
                kind="animal",
                form="puppet",
                prompt="A loyal four-legged dog companion.",
                base_character="dog",
                definition={},
            )
        )


def test_auto_composition_uses_the_same_saved_charai_character_in_every_scene(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _create_saved_cast_project(database)
    SceneCompositionStore(database).save(
        "saved-cast-film",
        {
            "forest": ScenePreviewRequest(
                id="forest",
                title="Hand-authored forest",
                width=1280,
                height=720,
                background_color="#123456",
            ).model_dump(mode="json")
        },
        expected_version=0,
        actor="manual-editor",
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/saved-cast-film/scenes/auto-compose",
            json={"expected_version": 1, "updated_by": "saved-cast-test"},
        )

    assert response.status_code == 200, response.text
    requests = {
        scene_id: ScenePreviewRequest.model_validate(payload)
        for scene_id, payload in response.json()["scene_requests"].items()
    }
    assert set(requests) == {"forest", "castle"}
    assert requests["forest"].title == "Hand-authored forest"
    assert requests["forest"].background_color == "#123456"
    for scene in requests.values():
        assert scene.characters == []
        assert {item.id for item in scene.charai_characters} == {"mara", "dog"}
        saved = {item.id: item for item in scene.charai_characters}
        assert saved["mara"].base_character == "kai"
        assert saved["mara"].definition == {}
        assert saved["dog"].form == "puppet"
        assert saved["dog"].base_character == "dog"
    forest = {item.id: item for item in requests["forest"].charai_characters}
    castle = {item.id: item for item in requests["castle"].charai_characters}
    assert forest["mara"].x == 80
    assert forest["mara"].facing == "right"
    assert forest["dog"].facing == "left"
    assert any(
        item.action == "backaway()" and item.time_seconds == 4.2
        for item in forest["dog"].actions
    )
    assert any(
        item.action == "swing()" and item.time_seconds == 4
        for item in forest["mara"].actions
    )
    assert [
        (item.start_seconds, item.end_seconds)
        for item in forest["mara"].speech_intervals
    ] == [(0.5, 2.5)]
    assert forest["dog"].speech_intervals == []
    assert castle["mara"].x == 360
    assert forest["mara"].action == "hi()"
    assert [
        (item.time_seconds, item.action) for item in forest["mara"].actions
    ] == [(0, "hi()"), (2, "clap()"), (3, "shrug()")]
    assert forest["dog"].action == "trot(to=1040)"
    assert castle["mara"].action == "walk(to=520)"

    if shutil.which("node") is not None:
        rendered = render_scene_sequence(
            SceneRenderRequest(
                scene=requests["forest"],
                timeline=AnimationTimeline(
                    id="saved-cast-render",
                    duration_seconds=6,
                ),
                fps=1,
            )
        )
        assert rendered["frame_count"] == 7
        assert all(
            frame["svg"].count('data-charai-layer="true"') == 1
            for frame in rendered["frames"]
        )


def test_auto_composition_does_not_replace_a_missing_selected_charai_cast_member(
    tmp_path, monkeypatch
) -> None:
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    _create_saved_cast_project(database, save_character=False)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/saved-cast-film/scenes/auto-compose",
            json={"expected_version": 0, "updated_by": "saved-cast-test"},
        )

    assert response.status_code == 422
    assert "no longer exists" in response.json()["detail"]
