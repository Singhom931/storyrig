import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.timeline import AnimationTimeline, TimelineClip
from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import build_default_rig
from storyrig.render.scene_svg import (
    EnvironmentLayer,
    EnvironmentShape,
    SceneFrameRequest,
    ScenePreviewCharacter,
    ScenePreviewRequest,
    render_scene_frame,
    render_scene_svg,
)

client = TestClient(app)
SVG = "{http://www.w3.org/2000/svg}"


def make_character(character_id: str, *, x: float = 160, z_index: int = 0):
    definition = CharacterDefinition(id=character_id, name=f"{character_id} <hero>")
    return ScenePreviewCharacter(
        definition=definition,
        rig=build_default_rig(character_id),
        position=Vec2(x=x, y=180),
        z_index=z_index,
    )


def test_scene_preview_composes_multiple_characters_and_background():
    request = ScenePreviewRequest(
        id="market",
        title="Market scene",
        width=800,
        height=450,
        ground_y=360,
        characters=[make_character("hero", x=180), make_character("vendor", x=540)],
    )

    root = ET.fromstring(render_scene_svg(request))

    assert root.tag == f"{SVG}svg"
    assert len(root.findall(f".//{SVG}svg[@data-character-id]")) == 2
    assert len(root.findall(f".//{SVG}line[@data-ground='true']")) == 1
    assert root.find(f"{SVG}title").text == "Market scene"


def test_scene_preview_positions_characters_in_scene_coordinates():
    request = ScenePreviewRequest(
        id="positions",
        title="Positions",
        characters=[make_character("hero", x=410)],
    )

    root = ET.fromstring(render_scene_svg(request))
    character = root.find(f".//{SVG}svg[@data-character-id='hero']")

    assert character.attrib["x"] == "250.000"


def test_scene_preview_escapes_scene_and_character_names():
    request = ScenePreviewRequest(
        id="safe",
        title="A <scene> & friends",
        characters=[make_character("hero")],
    )

    root = ET.fromstring(render_scene_svg(request))
    assert root.find(f"{SVG}title").text == "A <scene> & friends"
    assert root.find(f".//{SVG}svg[@data-character-id='hero']") is not None


def test_scene_preview_rejects_duplicate_character_ids():
    with pytest.raises(ValidationError, match="unique"):
        ScenePreviewRequest(
            id="duplicate",
            title="Duplicate",
            characters=[make_character("hero"), make_character("hero")],
        )


def test_scene_preview_rejects_mismatched_rig_identity():
    character = make_character("hero")
    character.rig = build_default_rig("villain")

    with pytest.raises(ValidationError, match="must match"):
        ScenePreviewCharacter.model_validate(character.model_dump())


def test_scene_preview_api_returns_svg():
    response = client.post(
        "/api/v1/scenes/preview",
        json=ScenePreviewRequest(
            id="api_scene",
            title="API scene",
            characters=[make_character("hero").model_dump(mode="json")],
        ).model_dump(mode="json"),
    )

    assert response.status_code == 200
    assert response.json()["scene_id"] == "api_scene"
    assert ET.fromstring(response.json()["svg"]).tag == f"{SVG}svg"


def test_scene_preview_api_rejects_duplicate_character_ids():
    character = make_character("hero").model_dump(mode="json")
    response = client.post(
        "/api/v1/scenes/preview",
        json={
            "id": "bad_scene",
            "title": "Bad scene",
            "characters": [character, character],
        },
    )

    assert response.status_code == 422


def test_environment_layers_render_in_depth_order_with_parallax():
    request = ScenePreviewRequest(
        id="parallax",
        title="Parallax",
        camera_x=100,
        environment_layers=[
            EnvironmentLayer(
                id="near",
                z_index=20,
                parallax_factor=1,
                shapes=[
                    EnvironmentShape(
                        kind="rect", x=300, y=0, width=20, height=20, fill="#112233"
                    )
                ],
            ),
            EnvironmentLayer(
                id="far",
                z_index=-20,
                parallax_factor=0.25,
                shapes=[EnvironmentShape(kind="circle", x=100, y=80, radius=30, fill="#445566")],
            ),
        ],
        characters=[make_character("hero", x=500, z_index=10)],
    )

    root = ET.fromstring(render_scene_svg(request))
    groups = root.findall(f".//{SVG}g[@data-environment-layer]")
    character = root.find(f".//{SVG}svg[@data-character-id='hero']")

    assert [group.attrib["data-environment-layer"] for group in groups] == ["far", "near"]
    assert groups[0].attrib["transform"] == "translate(-25.000 0)"
    assert groups[1].attrib["transform"] == "translate(-100.000 0)"
    assert character.attrib["x"] == "240.000"


def test_environment_shape_rejects_unsafe_colors_and_invalid_polygons():
    with pytest.raises(ValidationError, match="six-digit"):
        EnvironmentShape(kind="rect", fill='red" onload="alert(1)')
    with pytest.raises(ValidationError, match="three points"):
        EnvironmentShape(kind="polygon", points=[Vec2(x=0, y=0), Vec2(x=1, y=1)])


def test_scene_rejects_duplicate_environment_layer_ids():
    layer = EnvironmentLayer(
        id="same",
        shapes=[EnvironmentShape(kind="rect", width=10, height=10)],
    )
    with pytest.raises(ValidationError, match="layer IDs"):
        ScenePreviewRequest(id="bad", title="Bad", environment_layers=[layer, layer])


def test_timeline_camera_channel_moves_camera_and_parallax():
    timeline = AnimationTimeline(
        id="camera_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="camera_move",
                clip=MotionClip(
                    id="camera_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="camera.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=80),
                            ],
                        )
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    request = SceneFrameRequest(
        scene=ScenePreviewRequest(
            id="camera_scene",
            title="Camera scene",
            environment_layers=[
                EnvironmentLayer(
                    id="distant",
                    parallax_factor=0.5,
                    shapes=[EnvironmentShape(kind="rect", width=10, height=10)],
                )
            ],
            characters=[make_character("hero", x=300)],
        ),
        timeline=timeline,
        time_seconds=0.5,
    )

    frame = render_scene_frame(request)
    root = ET.fromstring(frame["svg"])

    assert frame["camera_x"] == 40
    layer = root.find(f".//{SVG}g[@data-environment-layer='distant']")
    assert layer.attrib["transform"] == "translate(-20.000 0)"
    assert root.find(f".//{SVG}svg[@data-character-id='hero']").attrib["x"] == "100.000"
