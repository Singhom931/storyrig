from __future__ import annotations

from types import SimpleNamespace

from storyrig.api import animation as animation_api
from storyrig.render.charai_renderer import CharAIRenderCharacter
from storyrig.render.scene_svg import ScenePreviewRequest


class _FakeDirectorStore:
    def __init__(self, _path: str) -> None:
        self.draft = {"scenes": [{"scene_id": "scene_a", "duration_seconds": 12}]}

    def get(self, _story_id: str):
        return SimpleNamespace(draft=self.draft)


class _FakeCompositionStore:
    def __init__(self, _path: str) -> None:
        actor = CharAIRenderCharacter(
            id="hero",
            form="skin",
            name="Hero",
            base_character="human",
        )
        scene = ScenePreviewRequest(
            id="scene_a",
            title="Opening",
            charai_characters=[actor],
        )
        self.scene_requests = {"scene_a": scene.model_dump(mode="json")}
        self.saved = None

    def get(self, _story_id: str):
        return {
            "scene_requests": self.scene_requests,
            "version": 3,
            "updated_at": None,
        }

    def save(self, _story_id, scene_requests, *, expected_version, actor):
        assert expected_version == 3
        assert actor == "animation-studio"
        self.saved = scene_requests
        return {"scene_requests": scene_requests, "version": 4, "updated_at": "now"}


def test_attach_prompt_animation_appends_actions_to_saved_scene_actor(monkeypatch) -> None:
    compositions = _FakeCompositionStore(":memory:")
    monkeypatch.setattr(animation_api, "_director_database_path", lambda: ":memory:")
    monkeypatch.setattr(animation_api, "DirectorDraftStore", _FakeDirectorStore)
    monkeypatch.setattr(animation_api, "SceneCompositionStore", lambda _path: compositions)
    monkeypatch.setattr(
        animation_api,
        "_library",
        lambda: SimpleNamespace(
            get=lambda _character_id: SimpleNamespace(
                definition=SimpleNamespace(id="hero", name="Hero", form="skin")
            )
        ),
    )

    result = animation_api.attach_prompt_animation_to_scene(
        "story_a",
        "scene_a",
        "hero",
        animation_api.AttachPromptAnimationRequest(
            character_id="hero",
            prompt="The hero runs, then waves.",
            duration_seconds=4,
            start_seconds=2,
            expected_version=3,
        ),
    )

    saved_scene = ScenePreviewRequest.model_validate(compositions.saved["scene_a"])
    actor = saved_scene.charai_characters[0]
    assert [item.action for item in actor.actions] == ["run(to=800)", "hi()"]
    assert [item.time_seconds for item in actor.actions] == [2, 4]
    assert result["scene_composition_version"] == 4
    assert result["total_actor_actions"] == 2
