import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import build_default_rig
from storyrig.render.scene_svg import (
    ScenePreviewCharacter,
    ScenePreviewRequest,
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

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.timeline import AnimationTimeline, TimelineClip, TimelineEvent
from storyrig.render.scene_svg import SceneFrameRequest, render_scene_frame


def test_timeline_channels_drive_only_the_target_scene_character():
    timeline = AnimationTimeline(
        id="actor_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="hero_pose",
                clip=MotionClip(
                    id="hero_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.joint.upper_arm_l",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=60),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.hero.root.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=20),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
        events=[TimelineEvent(id="cue", time_seconds=0.5, name="gesture")],
    )
    request = SceneFrameRequest(
        scene=ScenePreviewRequest(
            id="animated",
            title="Animated scene",
            characters=[make_character("hero"), make_character("vendor", x=400)],
        ),
        timeline=timeline,
        time_seconds=0.5,
        previous_time_seconds=0,
    )

    frame = render_scene_frame(request)

    assert frame["channels_by_character"]["hero"] == {
        "joint.upper_arm_l": 30,
        "root.x": 10,
    }
    assert frame["channels_by_character"]["vendor"] == {}
    assert frame["events"][0]["name"] == "gesture"
    assert ET.fromstring(frame["svg"]).tag == f"{SVG}svg"


def test_scene_frame_api_samples_timeline_and_returns_svg():
    character = make_character("hero").model_dump(mode="json")
    response = client.post(
        "/api/v1/scenes/frame",
        json={
            "scene": {
                "id": "animated_api",
                "title": "Animated API",
                "characters": [character],
            },
            "timeline": {
                "id": "api_timeline",
                "duration_seconds": 1,
                "clips": [
                    {
                        "id": "arm",
                        "clip": {
                            "id": "arm_motion",
                            "duration_seconds": 1,
                            "tracks": [
                                {
                                    "channel": "actor.hero.joint.upper_arm_l",
                                    "keyframes": [
                                        {"time_seconds": 0, "value": 0},
                                        {"time_seconds": 1, "value": 90},
                                    ],
                                }
                            ],
                        },
                        "start_seconds": 0,
                    }
                ],
            },
            "time_seconds": 0.5,
        },
    )

    assert response.status_code == 200
    assert response.json()["channels_by_character"]["hero"] == {
        "joint.upper_arm_l": 45
    }
    assert ET.fromstring(response.json()["svg"]).tag == f"{SVG}svg"
