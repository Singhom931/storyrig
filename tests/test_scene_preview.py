import xml.etree.ElementTree as ET
from math import cos, radians, sin

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

import storyrig.render.scene_svg as scene_svg
from storyrig.animation.choreography import (
    ChoreographyContact,
    ChoreographyParticipant,
    InteractionChoreography,
)
from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.performances import (
    ActionPerformance,
    PerformancePhase,
    PerformancePhaseKind,
)
from storyrig.animation.prop_interactions import PropInteractionEvent, PropInteractionTimeline
from storyrig.animation.timeline import AnimationTimeline, TimelineClip
from storyrig.api.app import app
from storyrig.core.ik import IKConstraint
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.props import PropAttachment, PropDefinition, evaluate_prop_attachment
from storyrig.core.rig import build_default_rig
from storyrig.render.charai_renderer import CharAIRenderCharacter, CharAIRenderProp
from storyrig.render.scene_svg import (
    EnvironmentLayer,
    EnvironmentShape,
    SceneFrameRequest,
    ScenePreviewCharacter,
    ScenePreviewProp,
    ScenePreviewRequest,
    SceneRenderRequest,
    camera_viewport_bounds,
    render_scene_frame,
    render_scene_sequence,
    render_scene_svg,
    resolve_camera_framing,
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


def test_persisted_choreography_drives_actor_channels_and_contact_metadata():
    def performance(performance_id, end_value):
        return ActionPerformance(
            id=performance_id,
            name=performance_id,
            duration_seconds=2,
            tracks=[
                AnimationTrack(
                    channel="root.x",
                    keyframes=[
                        MotionKeyframe(time_seconds=0, value=0),
                        MotionKeyframe(time_seconds=2, value=end_value),
                    ],
                )
            ],
            phases=[
                PerformancePhase(
                    id="execution",
                    kind=PerformancePhaseKind.EXECUTION,
                    start_seconds=0,
                    end_seconds=2,
                    label="Perform",
                )
            ],
        )

    choreography = InteractionChoreography(
        id="handoff",
        name="Synchronized handoff",
        duration_seconds=2,
        participants=[
            ChoreographyParticipant(
                actor_id="giver",
                role="offers",
                performance=performance("offer", 40),
            ),
            ChoreographyParticipant(
                actor_id="receiver",
                role="accepts",
                performance=performance("accept", -20),
            ),
        ],
        contacts=[
            ChoreographyContact(
                id="hands_meet",
                actor_a="giver",
                socket_a="right_hand",
                actor_b="receiver",
                socket_b="left_hand",
                start_seconds=0.5,
                end_seconds=1.5,
                contact_type="hand_touch",
            )
        ],
    )
    scene = ScenePreviewRequest(
        id="handoff_scene",
        title="Handoff",
        characters=[make_character("giver"), make_character("receiver")],
        choreographies=[choreography],
    )
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=AnimationTimeline(id="handoff_timeline", duration_seconds=2),
            time_seconds=1,
        )
    )

    assert frame["channels_by_character"]["giver"]["root.x"] == pytest.approx(20)
    assert frame["channels_by_character"]["receiver"]["root.x"] == pytest.approx(-10)
    assert frame["choreography_samples"][0]["active_contact_ids"] == ["hands_meet"]
    assert frame["choreography_samples"][0]["actors"]["giver"]["phase_id"] == "execution"


def test_scene_rejects_choreography_participants_without_rig_characters():
    choreography = InteractionChoreography(
        id="missing_actor",
        name="Missing actor",
        duration_seconds=2,
        participants=[
            ChoreographyParticipant(
                actor_id="hero",
                role="one",
                performance=ActionPerformance(
                    id="hero_action",
                    name="Hero action",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="root.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=10),
                            ],
                        )
                    ],
                    phases=[
                        PerformancePhase(
                            id="act",
                            kind=PerformancePhaseKind.EXECUTION,
                            start_seconds=0,
                            end_seconds=1,
                            label="Act",
                        )
                    ],
                ),
            ),
            ChoreographyParticipant(
                actor_id="missing",
                role="two",
                performance=ActionPerformance(
                    id="missing_action",
                    name="Missing action",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="root.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=10),
                            ],
                        )
                    ],
                    phases=[
                        PerformancePhase(
                            id="act",
                            kind=PerformancePhaseKind.EXECUTION,
                            start_seconds=0,
                            end_seconds=1,
                            label="Act",
                        )
                    ],
                ),
            ),
        ],
    )
    with pytest.raises(ValidationError, match="rig-rendered scene characters"):
        ScenePreviewRequest(
            id="invalid_choreography",
            title="Invalid",
            characters=[make_character("hero")],
            choreographies=[choreography],
        )


def test_scene_frame_rejects_choreography_longer_than_animation_timeline():
    performance = ActionPerformance(
        id="long_action",
        name="Long action",
        duration_seconds=3,
        tracks=[
            AnimationTrack(
                channel="root.x",
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=3, value=30),
                ],
            )
        ],
        phases=[
            PerformancePhase(
                id="act",
                kind=PerformancePhaseKind.EXECUTION,
                start_seconds=0,
                end_seconds=3,
                label="Act",
            )
        ],
    )
    choreography = InteractionChoreography(
        id="long_choreography",
        name="Long choreography",
        duration_seconds=3,
        participants=[
            ChoreographyParticipant(
                actor_id="hero",
                role="acts",
                performance=performance,
            ),
            ChoreographyParticipant(
                actor_id="partner",
                role="supports",
                performance=performance.model_copy(
                    update={"id": "partner_action", "name": "Partner action"}
                ),
            ),
        ],
    )
    scene = ScenePreviewRequest(
        id="long_choreography_scene",
        title="Long choreography",
        characters=[make_character("hero"), make_character("partner")],
        choreographies=[choreography],
    )

    with pytest.raises(ValidationError, match="Choreography.*exceeds"):
        SceneFrameRequest(
            scene=scene,
            timeline=AnimationTimeline(id="short_timeline", duration_seconds=2),
            time_seconds=1,
        )


def test_persisted_prop_interaction_timeline_attaches_scene_prop_during_render():
    character = make_character("hero").model_copy(
        update={
            "prop_definitions": {
                "brass_key": PropDefinition(
                    id="brass_key",
                    name="Brass key",
                    width=36,
                    height=12,
                    color="#A87942",
                    material="metal",
                )
            }
        }
    )
    interaction = PropInteractionTimeline(
        id="key_interaction",
        prop_id="brass_key",
        duration_seconds=2,
        events=[
            PropInteractionEvent(
                id="pickup",
                time_seconds=0.5,
                action="pickup",
                actor_id="hero",
                socket_id="right_hand",
            )
        ],
    )
    scene = ScenePreviewRequest(
        id="interaction_scene",
        title="Interaction scene",
        characters=[character],
        prop_interactions=[interaction],
    )
    timeline = AnimationTimeline(id="interaction_animation", duration_seconds=2)

    frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=1)
    )
    root = ET.fromstring(frame["svg"])

    assert root.find(f".//{SVG}g[@data-prop-id='brass_key']") is not None
    assert frame["prop_interaction_events"] == [
        {
            "id": "pickup",
            "prop_id": "brass_key",
            "time_seconds": 0.5,
            "action": "pickup",
            "actor_id": "hero",
            "target_actor_id": None,
            "socket_id": "right_hand",
        }
    ]


def test_scene_frame_rejects_interaction_longer_than_animation_timeline():
    interaction = PropInteractionTimeline(
        id="long_interaction",
        prop_id="brass_key",
        duration_seconds=3,
    )
    scene = ScenePreviewRequest(
        id="short_scene",
        title="Short scene",
        characters=[
            make_character("hero").model_copy(
                update={
                    "prop_definitions": {
                        "brass_key": PropDefinition(
                            id="brass_key", name="Brass key", width=20, height=8
                        )
                    }
                }
            )
        ],
        prop_interactions=[interaction],
    )

    with pytest.raises(ValidationError, match="exceeds"):
        SceneFrameRequest(
            scene=scene,
            timeline=AnimationTimeline(id="short_timeline", duration_seconds=2),
            time_seconds=1,
        )


def test_scene_rejects_interaction_timeline_for_unknown_prop():
    interaction = PropInteractionTimeline(
        id="missing_prop_interaction",
        prop_id="missing_prop",
        duration_seconds=2,
    )

    with pytest.raises(ValidationError, match="unknown scene props"):
        ScenePreviewRequest(
            id="invalid_interaction_scene",
            title="Invalid interaction scene",
            prop_interactions=[interaction],
        )



def test_charai_prop_alias_mapping_preserves_logical_interaction_identity():
    interaction = PropInteractionTimeline(
        id="courier_parcel_interaction",
        prop_id="courier_parcel",
        duration_seconds=3,
        events=[
            PropInteractionEvent(
                id="pickup_parcel",
                time_seconds=0.5,
                action="pickup",
                actor_id="arjun",
                socket_id="right_hand",
            ),
            PropInteractionEvent(
                id="drop_parcel",
                time_seconds=2.0,
                action="drop",
                actor_id="arjun",
            ),
        ],
    )
    request = ScenePreviewRequest(
        id="scene_platform_discovery",
        title="Platform discovery",
        charai_characters=[
            CharAIRenderCharacter(id="arjun", form="skin", base_character="kai")
        ],
        charai_props=[
            CharAIRenderProp(id="StoryProp0", x=420, width=48, height=32, color="#8B5A2B")
        ],
        charai_prop_aliases={"courier_parcel": "StoryProp0"},
        prop_interactions=[interaction],
    )

    assert request.charai_prop_aliases["courier_parcel"] == "StoryProp0"


def test_charai_prop_alias_mapping_rejects_missing_renderer_prop():
    with pytest.raises(ValidationError, match="missing renderer props"):
        ScenePreviewRequest(
            id="scene_platform_discovery",
            title="Platform discovery",
            charai_prop_aliases={"courier_parcel": "StoryProp0"},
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


def test_scene_preview_uses_wider_lower_camera_framing():
    request = ScenePreviewRequest(
        id="camera_framing",
        title="Camera framing",
        width=800,
        height=450,
        characters=[make_character("hero", x=400)],
        camera_mode="manual",
    )

    root = ET.fromstring(render_scene_svg(request))
    camera = root.find(f".//{SVG}g[@data-camera-framing='true']")

    assert camera is not None
    assert camera.attrib["transform"] == "translate(48.000 -232.600) scale(0.8800)"
    assert camera.find(f"{SVG}svg[@data-character-id='hero']") is not None
    assert root.find(f"{SVG}rect").attrib["width"] == "800"



def test_scene_preview_auto_camera_fits_all_characters():
    request = ScenePreviewRequest(
        id="auto_camera",
        title="Wide cast",
        width=800,
        height=450,
        characters=[
            make_character("left", x=100),
            make_character("right", x=1100),
        ],
    )

    root = ET.fromstring(render_scene_svg(request))
    camera = root.find(f".//{SVG}g[@data-camera-framing='true']")

    assert camera is not None
    zoom = float(camera.attrib["transform"].split("scale(")[1][:-1])
    assert 0.4 < zoom < 0.5
    assert camera.attrib["transform"].startswith("translate(216.")
    assert len(root.findall(f".//{SVG}svg[@data-character-id]")) == 2


def test_auto_camera_uses_required_fit_below_preferred_min_zoom():
    request = ScenePreviewRequest(
        id="wide_cast_below_min_zoom",
        title="Wide cast",
        width=800,
        height=450,
        camera_min_zoom=0.5,
        characters=[
            make_character("left", x=100),
            make_character("right", x=3000),
        ],
    )

    viewport = camera_viewport_bounds(request)

    assert viewport["zoom"] < request.camera_min_zoom
    assert viewport["x"] <= 100 - 160
    assert viewport["x"] + viewport["width"] >= 3000 + 160


@pytest.mark.parametrize("angle", [0, 30, 45, 90, 135])
def test_auto_camera_frames_rotated_loose_props(angle: float):
    prop = ScenePreviewProp(
        definition=PropDefinition(
            id="rotated_prop",
            name="Rotated prop",
            width=420,
            height=36,
        ),
        position=Vec2(x=900, y=240),
        angle_degrees=angle,
    )
    request = ScenePreviewRequest(
        id="rotated_loose_prop_camera",
        title="Rotated loose prop camera",
        width=800,
        height=450,
        loose_props=[prop],
    )

    radians_angle = radians(angle)
    half_width = (
        abs(cos(radians_angle)) * prop.definition.width
        + abs(sin(radians_angle)) * prop.definition.height
    ) / 2
    half_height = (
        abs(sin(radians_angle)) * prop.definition.width
        + abs(cos(radians_angle)) * prop.definition.height
    ) / 2
    viewport = camera_viewport_bounds(request)

    assert viewport["x"] <= prop.position.x - half_width
    assert viewport["x"] + viewport["width"] >= prop.position.x + half_width
    assert viewport["y"] <= prop.position.y - half_height
    assert viewport["y"] + viewport["height"] >= prop.position.y + half_height


@pytest.mark.parametrize(("facing", "direction"), [("right", 1), ("left", -1)])
def test_auto_camera_frames_socket_attached_props(facing: str, direction: int):
    character = make_character("hero").model_copy(
        update={
            "facing": facing,
            "prop_attachments": [
                PropAttachment(
                    prop_id="long_prop",
                    socket_id="right_hand",
                    offset=Vec2(x=700, y=-60),
                    angle_degrees=30,
                )
            ],
            "prop_definitions": {
                "long_prop": PropDefinition(
                    id="long_prop",
                    name="Long prop",
                    width=260,
                    height=48,
                )
            },
        }
    )
    request = ScenePreviewRequest(
        id="attached_prop_camera",
        title="Attached prop camera",
        width=800,
        height=450,
        characters=[character],
    )

    attachment = character.prop_attachments[0]
    transform = evaluate_prop_attachment(
        character.rig,
        attachment,
        character.pose,
        character.grip_poses.get(attachment.socket_id),
    )
    center_x = character.position.x + direction * transform.position.x
    center_y = character.position.y + transform.position.y
    angle = radians(transform.angle_degrees)
    half_width = (abs(cos(angle)) * 260 + abs(sin(angle)) * 48) / 2
    half_height = (abs(sin(angle)) * 260 + abs(cos(angle)) * 48) / 2
    viewport = camera_viewport_bounds(request)

    assert viewport["x"] <= center_x - half_width
    assert viewport["x"] + viewport["width"] >= center_x + half_width
    assert viewport["y"] <= center_y - half_height
    assert viewport["y"] + viewport["height"] >= center_y + half_height


def test_scene_preview_manual_camera_preserves_authored_settings():
    request = ScenePreviewRequest(
        id="manual_camera",
        title="Manual camera",
        width=800,
        height=450,
        camera_mode="manual",
        camera_x=120,
        camera_y=300,
        camera_zoom=0.75,
        characters=[make_character("hero", x=900)],
    )

    root = ET.fromstring(render_scene_svg(request))
    camera = root.find(f".//{SVG}g[@data-camera-framing='true']")

    assert camera is not None
    assert camera.attrib["transform"] == "translate(100.000 0.000) scale(0.7500)"


def test_scene_preview_validates_camera_zoom_range():
    with pytest.raises(ValidationError, match="camera_zoom"):
        ScenePreviewRequest(
            id="invalid_camera",
            title="Invalid camera",
            camera_zoom=0.1,
        )


def test_scene_preview_positions_characters_in_scene_coordinates():
    request = ScenePreviewRequest(
        id="positions",
        title="Positions",
        camera_mode="manual",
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


def test_charai_scene_preview_keeps_scene_coordinates_at_draft_resolution(monkeypatch):
    from storyrig.render.scene_svg import resolve_camera_framing

    request = ScenePreviewRequest(
        id="charai_draft_scale",
        title="CharAI draft resolution",
        width=640,
        height=360,
        ground_y=560,
        charai_characters=[
            CharAIRenderCharacter(
                id="kai",
                form="skin",
                base_character="kai",
                x=320,
            )
        ],
    )
    charai_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'viewBox="0 0 1280 720" width="100%" height="100%">'
        '<rect x="0" y="0" width="1280" height="720"/></svg>'
    )
    root = ET.fromstring(render_scene_svg(request, charai_svg=charai_svg))
    embedded = root.find(f".//{SVG}svg[@data-charai-layer='true']")
    assert embedded is not None
    assert embedded.attrib["viewBox"] == "0 0 1280 720"
    assert embedded.attrib["preserveAspectRatio"] == "xMidYMid meet"
    ground = root.find(f".//{SVG}line[@data-ground='true']")
    assert ground is not None
    assert float(ground.attrib["y1"]) == pytest.approx(280.0)
    camera_x, camera_y, zoom = resolve_camera_framing(request)
    assert camera_x == pytest.approx(0.0)
    assert camera_y == pytest.approx(180.0)
    assert zoom > 1.0


def test_charai_layer_tracks_horizontal_camera_offset():
    request = ScenePreviewRequest(
        id="charai_camera_offset",
        title="CharAI camera offset",
        width=1280,
        height=720,
        camera_mode="manual",
        camera_x=360,
        camera_y=360,
        camera_zoom=0.75,
        charai_characters=[
            CharAIRenderCharacter(
                id="knight",
                form="skin",
                base_character="knight",
                x=900,
            )
        ],
    )
    charai_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'viewBox="0 0 1280 720" width="100%" height="100%">'
        '<rect x="0" y="0" width="1280" height="720"/></svg>'
    )

    root = ET.fromstring(render_scene_svg(request, charai_svg=charai_svg))
    embedded = root.find(f".//{SVG}svg[@data-charai-layer='true']")
    assert embedded is not None
    # The outer camera scales scene coordinates, while every other drawable
    # subtracts camera_x before that transform. CharAI must do the same.
    assert float(embedded.attrib["x"]) == pytest.approx(-360.0)


def test_charai_auto_camera_centers_and_fits_full_cast_envelopes():
    request = ScenePreviewRequest(
        id="charai_full_cast",
        title="CharAI full cast",
        width=1280,
        height=720,
        ground_y=620,
        charai_characters=[
            CharAIRenderCharacter(id="knight", form="skin", base_character="knight", x=350),
            CharAIRenderCharacter(id="medusa", form="skin", base_character="medusa", x=640),
            CharAIRenderCharacter(id="dragon", form="puppet", base_character="dragon", x=990),
        ],
    )

    viewport = camera_viewport_bounds(request)
    left = 350 - 200
    right = 990 + 260
    top = 620 - 440
    bottom = 620

    assert viewport["x"] <= left
    assert viewport["x"] + viewport["width"] >= right
    assert viewport["y"] <= top
    assert viewport["y"] + viewport["height"] >= bottom
    assert viewport["zoom"] < 1.0
    camera_x, camera_y, _ = resolve_camera_framing(request)
    assert camera_x + request.width / 2 == pytest.approx((left + right) / 2)
    assert camera_y == pytest.approx((top + bottom) / 2)


def test_charai_auto_camera_includes_walk_destination_in_cast_bounds():
    request = ScenePreviewRequest(
        id="charai_walk_destination",
        title="CharAI moving cast",
        width=1280,
        height=720,
        ground_y=620,
        charai_characters=[
            CharAIRenderCharacter(
                id="knight",
                form="skin",
                base_character="knight",
                x=420,
                actions=[
                    {"time_seconds": 0, "action": "stand()"},
                    {"time_seconds": 1, "action": "walk(to=1500)"},
                ],
            ),
            CharAIRenderCharacter(id="medusa", form="skin", base_character="medusa", x=790),
        ],
    )

    viewport = camera_viewport_bounds(request)

    assert viewport["x"] <= 420 - 200
    assert viewport["x"] + viewport["width"] >= 1500 + 200
    assert viewport["x"] + viewport["width"] >= 790 + 200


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
    assert response.json()["camera_viewport"]["zoom"] == pytest.approx(1.35)
    assert response.json()["camera_viewport"]["width"] == pytest.approx(1280 / 1.35)
    assert ET.fromstring(response.json()["svg"]).tag == f"{SVG}svg"


def test_scene_preview_png_api_rasterizes_and_caches(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    scene = ScenePreviewRequest(
        id="raster_scene",
        title="Raster scene",
        width=320,
        height=180,
    ).model_dump(mode="json")

    first = client.post("/api/v1/scenes/preview.png", json=scene)
    second = client.post("/api/v1/scenes/preview.png", json=scene)

    assert first.status_code == 200
    assert first.headers["content-type"] == "image/png"
    assert first.content.startswith(b"\x89PNG\r\n\x1a\n")
    assert first.headers["x-storyrig-cache"] == "miss"
    assert second.status_code == 200
    assert second.headers["x-storyrig-cache"] == "hit"
    assert first.headers["etag"] == second.headers["etag"]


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
        camera_mode="manual",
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



def test_timeline_environment_channels_animate_layer_transform_and_opacity():
    timeline = AnimationTimeline(
        id="environment_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="environment_motion",
                clip=MotionClip(
                    id="environment_clip",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="environment.backdrop.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=40),
                            ],
                        ),
                        AnimationTrack(
                            channel="environment.backdrop.y",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=20),
                            ],
                        ),
                        AnimationTrack(
                            channel="environment.backdrop.opacity",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=1),
                                MotionKeyframe(time_seconds=1, value=0.2),
                            ],
                        ),
                        AnimationTrack(
                            channel="environment.backdrop.scale",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=1),
                                MotionKeyframe(time_seconds=1, value=2),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=ScenePreviewRequest(
                id="environment_scene",
                title="Environment scene",
                environment_layers=[
                    EnvironmentLayer(
                        id="backdrop",
                        parallax_factor=0,
                        shapes=[EnvironmentShape(kind="rect", width=10, height=10)],
                    )
                ],
            ),
            timeline=timeline,
            time_seconds=0.5,
        )
    )
    root = ET.fromstring(frame["svg"])
    layer = root.find(f".//{SVG}g[@data-environment-layer='backdrop']")
    assert layer.attrib["opacity"] == "0.600"
    assert layer.attrib["transform"] == "translate(20.000 10.000) scale(1.500)"


def test_timeline_environment_channels_reject_invalid_opacity_and_scale():
    scene = ScenePreviewRequest(
        id="environment_scene",
        title="Environment scene",
        environment_layers=[
            EnvironmentLayer(
                id="backdrop",
                shapes=[EnvironmentShape(kind="rect", width=10, height=10)],
            )
        ],
    )
    with pytest.raises(ValueError, match="opacity must be between 0 and 1"):
        render_scene_svg(scene, environment_channels={"environment.backdrop.opacity": 1.5})
    with pytest.raises(ValueError, match="scale must be between 0.01 and 100"):
        render_scene_svg(scene, environment_channels={"environment.backdrop.scale": 0})



def test_actor_scoped_root_motion_channels_are_applied_to_one_character():
    timeline = AnimationTimeline(
        id="root_motion_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="root_motion",
                clip=MotionClip(
                    id="root_motion_clip",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.root.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=80),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.hero.root.y",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=1, value=-24),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    request = SceneFrameRequest(
        scene=ScenePreviewRequest(
            id="root_motion_scene",
            title="Root motion scene",
            characters=[make_character("hero"), make_character("vendor", x=500)],
        ),
        timeline=timeline,
        time_seconds=0.5,
    )

    frame = render_scene_frame(request)

    assert frame["channels_by_character"]["hero"] == {
        "root.x": 40,
        "root.y": -12,
    }
    assert frame["channels_by_character"]["vendor"] == {}




def test_actor_scoped_ik_target_channels_animate_constraint_targets():
    hero = make_character("hero")
    hero.ik_constraints = [
        IKConstraint(
            id="left_hand",
            root_segment_id="upper_arm_l",
            mid_segment_id="forearm_l",
            target=Vec2(x=20, y=30),
        )
    ]
    vendor = make_character("vendor", x=500)
    timeline = AnimationTimeline(
        id="ik_target_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="ik_target",
                clip=MotionClip(
                    id="ik_target_clip",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.ik.left_hand.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=20),
                                MotionKeyframe(time_seconds=1, value=100),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.hero.ik.left_hand.y",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=30),
                                MotionKeyframe(time_seconds=1, value=70),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=ScenePreviewRequest(
                id="ik_target_scene",
                title="IK target scene",
                characters=[hero, vendor],
            ),
            timeline=timeline,
            time_seconds=0.5,
        )
    )

    assert frame["channels_by_character"]["hero"]["ik.left_hand.x"] == 60
    assert frame["channels_by_character"]["hero"]["ik.left_hand.y"] == 50
    assert frame["channels_by_character"]["vendor"] == {}



def test_scene_asset_references_are_checked_against_registry(tmp_path, monkeypatch):
    from PIL import Image

    from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset
    from storyrig.core.outfits import MaterialDefinition, OutfitDefinition
    from storyrig.core.props import PropDefinition

    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    source = tmp_path / "scene.png"
    Image.new("RGB", (64, 64), "blue").save(source)
    import_image_asset(
        source,
        asset_root,
        asset_id="scene_asset",
        name="Scene asset",
        provenance=AssetProvenance(source_kind="user_upload"),
        license=AssetLicense(license_name="CC0-1.0"),
    )
    character = make_character("hero").model_copy(
        update={
            "definition": CharacterDefinition(
                id="hero", name="Hero", asset_id="scene_asset"
            ),
            "outfit": OutfitDefinition(
                id="traveler", name="Traveler", asset_id="scene_asset"
            ),
            "materials": {
                "fabric": MaterialDefinition(
                    id="fabric", color="#445566", asset_id="scene_asset"
                )
            },
            "prop_definitions": {
                "lantern": PropDefinition(
                    id="lantern", name="Lantern", asset_id="scene_asset"
                )
            },
        }
    )
    scene = ScenePreviewRequest(
        id="asset_scene",
        title="Asset scene",
        environment_layers=[
            EnvironmentLayer(
                id="background",
                shapes=[
                    EnvironmentShape(
                        kind="image",
                        asset_id="scene_asset",
                        width=640,
                        height=360,
                    )
                ],
            )
        ],
        characters=[character],
    )
    response = client.post("/api/v1/scenes/preview", json=scene.model_dump(mode="json"))
    assert response.status_code == 200
    root = ET.fromstring(response.json()["svg"])
    image = root.find(f".//{SVG}image")
    assert image is not None
    assert image.attrib["href"] == "/api/v1/assets/scene_asset/file"
    character_svg = root.find(f".//{SVG}svg[@data-character-id='hero']")
    assert character_svg.attrib["data-asset-id"] == "scene_asset"
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    png_response = client.post(
        "/api/v1/scenes/preview.png", json=scene.model_dump(mode="json")
    )
    assert png_response.status_code == 200
    assert png_response.content.startswith(b"\x89PNG\r\n\x1a\n")


def test_scene_preview_rejects_unknown_asset_references(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    scene = ScenePreviewRequest(
        id="missing_asset_scene",
        title="Missing asset",
        characters=[
            make_character("hero").model_copy(
                update={
                    "definition": CharacterDefinition(
                        id="hero", name="Hero", asset_id="not_registered"
                    )
                }
            )
        ],
    )
    response = client.post("/api/v1/scenes/preview", json=scene.model_dump(mode="json"))
    assert response.status_code == 422
    assert response.json()["detail"]["unknown_asset_ids"] == ["not_registered"]


def test_image_environment_shape_requires_asset_and_dimensions():
    with pytest.raises(ValidationError, match="asset_id"):
        EnvironmentShape(kind="image", width=10, height=10)
    with pytest.raises(ValidationError, match="width and height"):
        EnvironmentShape(kind="image", asset_id="scene_bg", width=0, height=10)


def test_scene_preview_rejects_unregistered_rig_segment_sprite(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    character = make_character("hero")
    rig = character.rig.model_copy(
        update={
            "segments": [
                segment.model_copy(update={"asset_id": "missing_sprite"})
                if segment.id == "upper_arm_l" else segment
                for segment in character.rig.segments
            ]
        }
    )
    character = character.model_copy(update={"rig": rig})
    response = client.post(
        "/api/v1/scenes/preview",
        json=ScenePreviewRequest(
            id="missing_rig_sprite",
            title="Missing rig sprite",
            characters=[character],
        ).model_dump(mode="json"),
    )
    assert response.status_code == 422
    assert response.json()["detail"]["unknown_asset_ids"] == ["missing_sprite"]


def test_scene_rejects_atlas_region_dimensions_that_disagree_with_asset(
    tmp_path, monkeypatch
):
    from PIL import Image

    from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset

    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    source = tmp_path / "atlas.png"
    Image.new("RGB", (64, 64), "purple").save(source)
    import_image_asset(
        source,
        asset_root,
        asset_id="hero_atlas",
        name="Hero atlas",
        provenance=AssetProvenance(source_kind="user_upload"),
        license=AssetLicense(license_name="CC0-1.0"),
    )
    character = make_character("hero")
    rig = character.rig.model_copy(
        update={
            "segments": [
                segment.model_copy(
                    update={
                        "asset_id": "hero_atlas",
                        "sprite": {
                            "region": {
                                "source_width": 128,
                                "source_height": 64,
                                "x": 0,
                                "y": 0,
                                "width": 32,
                                "height": 32,
                            }
                        },
                    }
                ) if segment.id == "upper_arm_l" else segment
                for segment in character.rig.segments
            ]
        }
    )
    scene = ScenePreviewRequest(
        id="invalid_atlas",
        title="Invalid atlas",
        characters=[character.model_copy(update={"rig": rig})],
    )
    response = client.post(
        "/api/v1/scenes/preview", json=scene.model_dump(mode="json")
    )
    assert response.status_code == 422
    assert "invalid_asset_regions" in response.json()["detail"]


def test_studio_starter_scene_exposes_hand_and_foot_ik_targets():
    response = client.get("/api/v1/studio/scenes/starter")

    assert response.status_code == 200
    scene = response.json()["scene"]
    assert len(scene["characters"]) == 2
    for character in scene["characters"]:
        constraints = {item["id"]: item for item in character["ik_constraints"]}
        assert set(constraints) == {"left_hand", "right_hand", "left_foot", "right_foot"}
        assert constraints["left_foot"]["root_segment_id"] == "thigh_l"
        assert constraints["left_foot"]["mid_segment_id"] == "shin_l"
        assert constraints["right_foot"]["root_segment_id"] == "thigh_r"
        assert constraints["right_foot"]["mid_segment_id"] == "shin_r"

    preview = client.post("/api/v1/scenes/preview", json=scene)
    assert preview.status_code == 200



def test_dialogue_viseme_channels_animate_character_mouth_in_scene_frames():
    timeline = AnimationTimeline(
        id="viseme_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="hero_visemes",
                clip=MotionClip(
                    id="hero_visemes_clip",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.face.mouth_open",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0.2),
                                MotionKeyframe(time_seconds=1, value=0.8),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.hero.face.mouth_round",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0.1),
                                MotionKeyframe(time_seconds=1, value=0.9),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.hero.face.mouth_width",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0.7),
                                MotionKeyframe(time_seconds=1, value=0.4),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=ScenePreviewRequest(
                id="viseme_scene",
                title="Viseme scene",
                characters=[make_character("hero")],
            ),
            timeline=timeline,
            time_seconds=0.5,
        )
    )
    root = ET.fromstring(frame["svg"])
    mouth = root.find(
        f".//{SVG}svg[@data-character-id='hero']/{SVG}ellipse[@data-face='mouth']"
    )

    assert mouth is not None
    assert mouth.attrib["data-mouth-open"] == "0.500"
    assert mouth.attrib["data-mouth-round"] == "0.500"



def test_camera_viewport_bounds_reports_world_space_rectangle():
    request = ScenePreviewRequest(
        id="camera_overview",
        title="Camera overview",
        width=800,
        height=450,
        camera_mode="manual",
        camera_x=20,
        camera_y=200,
        camera_zoom=0.5,
    )

    viewport = camera_viewport_bounds(request)

    assert viewport == {
        "x": -380,
        "y": -250,
        "width": 1600,
        "height": 900,
        "zoom": 0.5,
    }


def test_scene_frame_can_optionally_include_collision_diagnostics():
    scene = ScenePreviewRequest(
        id="collision_frame",
        title="Collision frame",
        characters=[make_character("hero"), make_character("vendor")],
    )
    timeline = AnimationTimeline(
        id="collision_frame_timeline",
        duration_seconds=1,
    )

    ordinary = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=0)
    )
    performance = ActionPerformance(
        id="contact_hold",
        name="Contact hold",
        duration_seconds=1,
        tracks=[
            AnimationTrack(
                channel="root.x",
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=1, value=0),
                ],
            )
        ],
        phases=[
            PerformancePhase(
                id="hold",
                kind=PerformancePhaseKind.HOLD,
                start_seconds=0,
                end_seconds=1,
                label="Hold",
            )
        ],
    )
    choreography = InteractionChoreography(
        id="frame_contact",
        name="Frame contact",
        duration_seconds=1,
        participants=[
            ChoreographyParticipant(
                actor_id="hero", role="Hero", performance=performance
            ),
            ChoreographyParticipant(
                actor_id="vendor", role="Vendor", performance=performance
            ),
        ],
        contacts=[
            ChoreographyContact(
                id="hand_touch",
                actor_a="hero",
                socket_a="right_hand",
                actor_b="vendor",
                socket_b="left_hand",
                start_seconds=0.2,
                end_seconds=0.8,
                contact_type="hand_touch",
            )
        ],
    )
    checked = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=0.5,
            include_collision_report=True,
            choreography=choreography,
        )
    )

    assert "collision_report" not in ordinary
    report = checked["collision_report"]
    assert report["collision_free"] is False
    assert report["total_collision_count"] > 0
    assert report["collisions"]
    assert all(
        not (
            item["actor_a"] == "hero"
            and item["segment_a"] == "hand_r"
            and item["actor_b"] == "vendor"
            and item["segment_b"] == "hand_l"
        )
        for item in report["collisions"]
    )


def test_scene_frame_includes_camera_viewport_after_timeline_camera_changes():
    timeline = AnimationTimeline(
        id="camera_overview_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="camera_overview_clip",
                clip=MotionClip(
                    id="camera_overview_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="camera.zoom",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0.5),
                                MotionKeyframe(time_seconds=1, value=1),
                            ],
                        )
                    ],
                ),
                start_seconds=0,
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=ScenePreviewRequest(
                id="camera_overview_scene",
                title="Camera overview",
                width=800,
                height=450,
                camera_mode="manual",
            ),
            timeline=timeline,
            time_seconds=0,
        )
    )

    assert frame["camera_viewport"]["zoom"] == pytest.approx(0.5)
    assert frame["camera_viewport"]["width"] == pytest.approx(1600)
    assert frame["camera_viewport"]["height"] == pytest.approx(900)


def test_scene_frame_smooths_auto_camera_follow_and_respects_dead_zone():
    scene = ScenePreviewRequest(
        id="smooth_camera",
        title="Smooth camera",
        width=800,
        height=450,
        characters=[make_character("hero", x=160)],
    )
    timeline = AnimationTimeline(
        id="smooth_camera_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="smooth_camera_clip",
                clip=MotionClip(
                    id="smooth_camera_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=160),
                                MotionKeyframe(time_seconds=1, value=560),
                            ],
                        )
                    ],
                ),
                start_seconds=0,
            )
        ],
    )

    initial = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=0)
    )
    smoothed = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=1,
            previous_time_seconds=0,
            previous_camera=initial["camera_state"],
            camera_smoothing_seconds=1,
            camera_dead_zone=0,
        )
    )

    start_x = initial["camera_state"]["x"]
    target_scene = scene.model_copy(
        update={
            "characters": [
                scene.characters[0].model_copy(
                    update={"position": Vec2(x=560, y=180)}
                )
            ]
        }
    )
    target_x = resolve_camera_framing(target_scene)[0]
    smoothed_x = smoothed["camera_state"]["x"]
    assert min(start_x, target_x) < smoothed_x < max(start_x, target_x)

    nearby = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=0.01,
            previous_time_seconds=0,
            previous_camera=initial["camera_state"],
            camera_smoothing_seconds=1,
            camera_dead_zone=0.1,
        )
    )
    assert nearby["camera_state"]["x"] == pytest.approx(start_x)


def test_manual_camera_override_ignores_previous_auto_camera_state():
    scene = ScenePreviewRequest(
        id="manual_camera_override",
        title="Manual camera override",
        width=800,
        height=450,
        camera_mode="manual",
        camera_x=40,
        camera_y=210,
        camera_zoom=0.8,
        characters=[make_character("hero", x=160)],
    )
    timeline = AnimationTimeline(id="manual_camera_timeline", duration_seconds=1)

    frame = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=0.5,
            previous_time_seconds=0,
            previous_camera={"x": -500, "y": 900, "zoom": 0.5},
        )
    )

    assert frame["camera_state"] == {"x": 40, "y": 210, "zoom": 0.8}



def test_auto_camera_smoothing_is_invariant_to_preview_frame_cadence():
    scene = ScenePreviewRequest(
        id="camera_cadence",
        title="Camera cadence",
        width=800,
        height=450,
        characters=[make_character("hero", x=560), make_character("friend", x=620)],
    )
    timeline = AnimationTimeline(id="camera_cadence_timeline", duration_seconds=1)
    initial_camera = {"x": -200.0, "y": -100.0, "zoom": 0.5}

    single_step = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=1,
            previous_time_seconds=0,
            previous_camera=initial_camera,
            camera_smoothing_seconds=0.7,
            camera_dead_zone=0,
        )
    )["camera_state"]

    camera = initial_camera
    for index in range(1, 11):
        sample_time = index / 10
        frame = render_scene_frame(
            SceneFrameRequest(
                scene=scene,
                timeline=timeline,
                time_seconds=sample_time,
                previous_time_seconds=(index - 1) / 10,
                previous_camera=camera,
                camera_smoothing_seconds=0.7,
                camera_dead_zone=0,
            )
        )
        camera = frame["camera_state"]

    assert camera["x"] == pytest.approx(single_step["x"])
    assert camera["y"] == pytest.approx(single_step["y"])
    assert camera["zoom"] == pytest.approx(single_step["zoom"])


def test_auto_camera_seek_reset_ignores_stale_camera_state():
    scene = ScenePreviewRequest(
        id="camera_seek_reset",
        title="Camera seek reset",
        width=800,
        height=450,
        characters=[make_character("hero", x=560), make_character("friend", x=620)],
    )
    timeline = AnimationTimeline(id="camera_seek_timeline", duration_seconds=1)

    frame = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=0.5,
            previous_time_seconds=-1,
            previous_camera={"x": -900, "y": 1200, "zoom": 0.25},
            camera_smoothing_seconds=0.35,
            camera_dead_zone=0,
        )
    )

    target_x, target_y, target_zoom = resolve_camera_framing(scene)
    assert frame["camera_state"]["x"] == pytest.approx(target_x)
    assert frame["camera_state"]["y"] == pytest.approx(target_y)
    assert frame["camera_state"]["zoom"] == pytest.approx(target_zoom)


def test_auto_camera_zooms_out_immediately_but_eases_back_in():
    compact_scene = ScenePreviewRequest(
        id="camera_zoom_compact",
        title="Camera zoom compact",
        width=800,
        height=450,
        characters=[make_character("hero", x=300), make_character("friend", x=360)],
    )
    spread_scene = compact_scene.model_copy(
        update={
            "id": "camera_zoom_spread",
            "title": "Camera zoom spread",
            "characters": [
                make_character("hero", x=-300),
                make_character("friend", x=1000),
            ],
        }
    )
    timeline = AnimationTimeline(id="camera_zoom_timeline", duration_seconds=1)
    compact_x, compact_y, compact_zoom = resolve_camera_framing(compact_scene)
    spread_zoom = resolve_camera_framing(spread_scene)[2]
    assert spread_zoom < compact_zoom

    spread_frame = render_scene_frame(
        SceneFrameRequest(
            scene=spread_scene,
            timeline=timeline,
            time_seconds=0.1,
            previous_time_seconds=0,
            previous_camera={"x": compact_x, "y": compact_y, "zoom": compact_zoom},
            camera_smoothing_seconds=1,
            camera_dead_zone=0,
        )
    )
    assert spread_frame["camera_state"]["zoom"] == pytest.approx(spread_zoom)

    regrouped_frame = render_scene_frame(
        SceneFrameRequest(
            scene=compact_scene,
            timeline=timeline,
            time_seconds=0.2,
            previous_time_seconds=0.1,
            previous_camera=spread_frame["camera_state"],
            camera_smoothing_seconds=1,
            camera_dead_zone=0,
        )
    )
    regrouped_zoom = regrouped_frame["camera_state"]["zoom"]
    assert spread_zoom < regrouped_zoom < compact_zoom


def test_auto_camera_recenters_immediately_when_cast_expansion_requires_zoom_out():
    compact_scene = ScenePreviewRequest(
        id="camera_center_compact",
        title="Camera center compact",
        width=800,
        height=450,
        characters=[make_character("hero", x=300), make_character("friend", x=360)],
    )
    spread_scene = compact_scene.model_copy(
        update={
            "id": "camera_center_spread",
            "title": "Camera center spread",
            "characters": [
                make_character("hero", x=-300),
                make_character("friend", x=1000),
            ],
        }
    )
    timeline = AnimationTimeline(id="camera_center_timeline", duration_seconds=1)
    compact_x, compact_y, compact_zoom = resolve_camera_framing(compact_scene)
    target_x, target_y, target_zoom = resolve_camera_framing(spread_scene)
    assert target_zoom < compact_zoom

    frame = render_scene_frame(
        SceneFrameRequest(
            scene=spread_scene,
            timeline=timeline,
            time_seconds=0.1,
            previous_time_seconds=0,
            previous_camera={
                "x": compact_x,
                "y": compact_y,
                "zoom": compact_zoom,
            },
            camera_smoothing_seconds=1,
            camera_dead_zone=0.1,
        )
    )

    assert frame["camera_state"]["x"] == pytest.approx(target_x)
    assert frame["camera_state"]["y"] == pytest.approx(target_y)
    assert frame["camera_state"]["zoom"] == pytest.approx(target_zoom)


def test_auto_camera_contains_cast_during_rapid_multi_character_crossings():
    scene = ScenePreviewRequest(
        id="camera_rapid_crossings",
        title="Camera rapid crossings",
        width=800,
        height=450,
        characters=[
            make_character("hero", x=100),
            make_character("friend", x=900),
        ],
    )
    timeline = AnimationTimeline(
        id="camera_rapid_crossings_timeline",
        duration_seconds=1,
        clips=[
            TimelineClip(
                id="camera_rapid_crossings_clip",
                clip=MotionClip(
                    id="camera_rapid_crossings_motion",
                    duration_seconds=1,
                    tracks=[
                        AnimationTrack(
                            channel="actor.hero.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=100),
                                MotionKeyframe(time_seconds=1, value=900),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.friend.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=900),
                                MotionKeyframe(time_seconds=1, value=100),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )

    previous_camera = None
    previous_time = -1
    for sample_time in (0, 0.25, 0.5, 0.75, 1):
        frame = render_scene_frame(
            SceneFrameRequest(
                scene=scene,
                timeline=timeline,
                time_seconds=sample_time,
                previous_time_seconds=previous_time,
                previous_camera=previous_camera,
                camera_smoothing_seconds=0.35,
                camera_dead_zone=0.06,
            )
        )
        camera = frame["camera_state"]
        viewport = camera_viewport_bounds(
            scene.model_copy(
                update={
                    "camera_mode": "manual",
                    "camera_x": camera["x"],
                    "camera_y": camera["y"],
                    "camera_zoom": camera["zoom"],
                }
            )
        )

        for position in frame["character_positions"].values():
            assert position["x"] - 160 >= viewport["x"] - 1e-6
            assert position["x"] + 160 <= viewport["x"] + viewport["width"] + 1e-6
            assert position["y"] - 180 >= viewport["y"] - 1e-6
            assert position["y"] + 180 <= viewport["y"] + viewport["height"] + 1e-6

        previous_camera = camera
        previous_time = sample_time


def test_auto_camera_zoom_out_is_immediate_and_zoom_in_is_smoothed():
    scene = ScenePreviewRequest(
        id="adaptive_camera_zoom",
        title="Adaptive camera zoom",
        width=800,
        height=450,
        characters=[make_character("left", x=400), make_character("right", x=600)],
    )
    timeline = AnimationTimeline(
        id="adaptive_camera_zoom_timeline",
        duration_seconds=2,
        clips=[
            TimelineClip(
                id="adaptive_camera_zoom_clip",
                clip=MotionClip(
                    id="adaptive_camera_zoom_motion",
                    duration_seconds=2,
                    tracks=[
                        AnimationTrack(
                            channel="actor.left.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=400),
                                MotionKeyframe(time_seconds=1, value=100),
                                MotionKeyframe(time_seconds=2, value=450),
                            ],
                        ),
                        AnimationTrack(
                            channel="actor.right.position.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=600),
                                MotionKeyframe(time_seconds=1, value=1100),
                                MotionKeyframe(time_seconds=2, value=650),
                            ],
                        ),
                    ],
                ),
                start_seconds=0,
            )
        ],
    )

    initial = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=0)
    )
    spread = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=1,
            previous_time_seconds=0,
            previous_camera=initial["camera_state"],
            camera_smoothing_seconds=1,
            camera_dead_zone=0,
        )
    )
    regrouped = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=2,
            previous_time_seconds=1,
            previous_camera=spread["camera_state"],
            camera_smoothing_seconds=1,
            camera_dead_zone=0,
        )
    )

    initial_zoom = initial["camera_state"]["zoom"]
    spread_zoom = spread["camera_state"]["zoom"]
    regrouped_zoom = regrouped["camera_state"]["zoom"]

    assert spread_zoom < initial_zoom
    assert spread_zoom == pytest.approx(
        resolve_camera_framing(
            scene.model_copy(
                update={
                    "characters": [
                        scene.characters[0].model_copy(
                            update={"position": Vec2(x=100, y=180)}
                        ),
                        scene.characters[1].model_copy(
                            update={"position": Vec2(x=1100, y=180)}
                        ),
                    ]
                }
            )
        )[2]
    )
    assert spread_zoom < regrouped_zoom < initial_zoom


def test_scene_sequence_carries_camera_state_between_exported_frames(monkeypatch):
    previous_cameras = []

    def fake_render_scene_frame(request, *, charai_svg=None, caption_time_seconds=None):
        previous_cameras.append(request.previous_camera)
        return {
            "camera_state": {
                "x": request.time_seconds * 10,
                "y": request.time_seconds * 5,
                "zoom": 1.0,
            },
            "events": [],
            "svg": "<svg/>",
        }

    monkeypatch.setattr(scene_svg, "render_scene_frame", fake_render_scene_frame)
    request = SceneRenderRequest(
        scene=ScenePreviewRequest(id="camera_sequence", title="Camera sequence"),
        timeline=AnimationTimeline(id="camera_sequence_timeline", duration_seconds=1),
        fps=1,
    )

    result = render_scene_sequence(request)

    assert len(result["frames"]) == 2
    assert previous_cameras[0] is None
    assert previous_cameras[1] is not None
    assert previous_cameras[1].x == 0
    assert previous_cameras[1].y == 0
    assert previous_cameras[1].zoom == 1
    assert result["frames"][1]["camera_state"]["x"] == 10




def test_camera_disabled_uses_identity_transform_and_keeps_scene_coordinates(monkeypatch):
    monkeypatch.setenv("STORYRIG_CAMERA_DISABLED", "1")
    request = ScenePreviewRequest(
        id="camera_disabled",
        title="Camera disabled",
        width=800,
        height=450,
        ground_y=360,
        characters=[make_character("hero", x=400)],
        loose_props=[
            ScenePreviewProp(
                definition=PropDefinition(id="crate", name="Crate", width=40, height=30),
                position=Vec2(x=620, y=330),
            )
        ],
        environment_layers=[
            EnvironmentLayer(
                id="backdrop",
                parallax_factor=1,
                shapes=[EnvironmentShape(kind="rect", x=0, y=0, width=800, height=450)],
            )
        ],
    )
    root = ET.fromstring(render_scene_svg(request))
    camera = root.find(f".//{SVG}g[@data-camera-framing='true']")
    actor = root.find(f".//{SVG}svg[@data-character-id='hero']")
    prop = root.find(f".//{SVG}g[@data-prop-id='crate']")
    layer = root.find(f".//{SVG}g[@data-environment-layer='backdrop']")
    ground = root.find(f".//{SVG}line[@data-ground='true']")

    assert camera is not None
    assert camera.attrib["transform"] == "translate(0.000 0.000) scale(1.0000)"
    assert actor is not None and float(actor.attrib["x"]) == pytest.approx(240)
    assert prop is not None and prop.attrib["transform"].startswith("translate(620.000 ")
    assert layer is not None and layer.attrib["transform"] == "translate(0.000 0)"
    assert ground is not None
    # The ground line deliberately extends beyond the viewport; disabling the
    # camera must preserve that authored baseline geometry.
    assert float(ground.attrib["x1"]) == pytest.approx(-800)
    assert float(ground.attrib["x2"]) == pytest.approx(800)


def test_camera_disabled_ignores_camera_timeline_and_previous_camera(monkeypatch):
    monkeypatch.setenv("STORYRIG_CAMERA_DISABLED", "true")
    scene = ScenePreviewRequest(
        id="camera_disabled_frame",
        title="Camera disabled frame",
        width=800,
        height=450,
        characters=[make_character("hero", x=400)],
    )
    timeline = AnimationTimeline(id="camera_disabled_timeline", duration_seconds=1)
    frame = render_scene_frame(
        SceneFrameRequest(
            scene=scene,
            timeline=timeline,
            time_seconds=0.5,
            previous_time_seconds=0,
            previous_camera={"x": 900, "y": 1200, "zoom": 0.2},
            camera_smoothing_seconds=1,
            camera_dead_zone=0.2,
        )
    )
    assert frame["camera_state"] == {"x": 0.0, "y": 225.0, "zoom": 1.0}
    assert frame["camera_viewport"] == {
        "x": 0.0, "y": 0.0, "width": 800.0, "height": 450.0, "zoom": 1.0
    }
    root = ET.fromstring(frame["svg"])
    camera = root.find(f".//{SVG}g[@data-camera-framing='true']")
    assert camera is not None
    assert camera.attrib["transform"] == "translate(0.000 0.000) scale(1.0000)"


def test_charai_camera_offset_survives_svg_rasterization(tmp_path, monkeypatch):
    """A CharAI actor outside the viewport before camera translation stays visible."""
    from PIL import Image

    from storyrig.render.raster import rasterize_svg

    request = ScenePreviewRequest(
        id="charai_camera_raster",
        title="CharAI camera raster",
        width=1280,
        height=720,
        camera_mode="manual",
        camera_x=900,
        camera_y=360,
        camera_zoom=0.75,
        charai_characters=[
            CharAIRenderCharacter(
                id="knight",
                form="skin",
                base_character="knight",
                x=900,
            )
        ],
    )
    charai_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'viewBox="0 0 1280 720" width="100%" height="100%">'
        '<rect x="880" y="300" width="80" height="120" fill="#ff0000"/>'
        '</svg>'
    )

    svg = render_scene_svg(request, charai_svg=charai_svg)
    rendered = rasterize_svg(svg, tmp_path / "raster-cache", width=1280, height=720)
    with Image.open(rendered.path) as frame:
        frame.load()
        # Camera x=900 should bring the actor rectangle from world x=880..960
        # into the visible viewport. Without the nested SVG x offset it is
        # translated beyond the right edge and this pixel remains background.
        assert frame.getpixel((175, 360))[:3] == (255, 0, 0)



def test_auto_camera_frames_charai_native_props():
    prop = CharAIRenderProp(
        id="srp0",
        x=1510,
        width=220,
        height=90,
        color="#A87942",
        material="wood",
    )
    request = ScenePreviewRequest(
        id="charai_prop_camera",
        title="CharAI native prop camera",
        width=800,
        height=450,
        charai_props=[prop],
    )

    viewport = camera_viewport_bounds(request)

    assert viewport["x"] <= prop.x - prop.width / 2
    assert viewport["x"] + viewport["width"] >= prop.x + prop.width / 2
    ground_y = (request.ground_y or 560) * request.height / 720
    assert viewport["y"] <= ground_y - prop.height
    assert viewport["y"] + viewport["height"] >= ground_y
