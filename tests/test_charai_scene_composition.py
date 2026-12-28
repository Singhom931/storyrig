from __future__ import annotations

import shutil

import pytest
from fastapi.testclient import TestClient

from storyrig.animation.timeline import AnimationTimeline
from storyrig.api.app import app
from storyrig.render.charai_renderer import CharAIRenderCharacter
from storyrig.render.scene_svg import (
    ScenePreviewRequest,
    SceneRenderRequest,
    render_scene_sequence,
)


client = TestClient(app)


def require_node() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for CharAI scene composition tests.")


def make_charai_scene_request() -> SceneRenderRequest:
    return SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="charai_scene",
            title="CharAI scene",
            width=1280,
            height=720,
            ground_y=560,
            charai_characters=[
                CharAIRenderCharacter(
                    id="scene_kai",
                    form="skin",
                    base_character="kai",
                    x=420,
                ),
                CharAIRenderCharacter(
                    id="scene_dog",
                    form="puppet",
                    base_character="dog",
                    x=860,
                ),
            ],
        ),
        timeline=AnimationTimeline(id="charai_timeline", duration_seconds=1),
        fps=2,
    )


def test_scene_sequence_composites_charai_human_and_animal_layers() -> None:
    require_node()
    result = render_scene_sequence(make_charai_scene_request())

    assert result["frame_count"] == 3
    for frame in result["frames"]:
        assert frame["svg"].count('data-charai-layer="true"') == 1
        assert 'width="1280"' in frame["svg"]
        assert 'height="720"' in frame["svg"]


def test_scene_sequence_api_accepts_saved_charai_render_definitions() -> None:
    require_node()
    response = client.post(
        "/api/v1/scenes/render",
        json=make_charai_scene_request().model_dump(mode="json"),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["frame_count"] == 3
    assert all("data-charai-layer" in frame["svg"] for frame in payload["frames"])
