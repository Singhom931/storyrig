import xml.etree.ElementTree as ET

import pytest

from storyrig.core.models import CharacterDefinition
from storyrig.core.props import GripPose, PropAttachment, PropDefinition
from storyrig.core.rig import build_default_rig
from storyrig.render.rig_svg import render_rig_svg

SVG = "{http://www.w3.org/2000/svg}"


def test_rig_svg_renders_attached_prop_geometry():
    svg = render_rig_svg(
        CharacterDefinition(id="hero", name="Hero"),
        build_default_rig("hero"),
        prop_attachments=[
            PropAttachment(prop_id="sword", socket_id="right_hand")
        ],
        prop_definitions={
            "sword": PropDefinition(
                id="sword", name="Training Sword", width=42, height=8
            )
        },
    )

    root = ET.fromstring(svg)
    prop = root.find(f".//{SVG}g[@data-prop-id='sword']")
    assert prop is not None
    assert prop.find(f"{SVG}rect") is not None
    assert prop.find(f"{SVG}title").text == "Training Sword"


def test_rig_svg_renders_persistent_character_identity_details():
    definition = CharacterDefinition(
        id="mara",
        name="Mara",
        face_shape="square",
        hair_style="long",
        hair_color="#6A2C70",
        eye_color="#167C80",
        clothing_style="jacket",
        clothing_color="#283D6A",
        clothing_accent_color="#E8B84A",
    )

    root = ET.fromstring(render_rig_svg(definition, build_default_rig("mara")))
    face = root.find(".//*[@data-face-shape='square']")
    hair = root.find(".//*[@data-hair='long']")
    jacket = root.find(".//*[@data-clothing='jacket']")
    eyes = root.findall(".//*[@data-face='eye']")
    torso = root.find(f".//{SVG}polygon")
    assert face is not None
    assert hair is not None and hair.attrib["fill"] == "#6A2C70"
    assert jacket is not None and jacket.attrib["stroke"] == "#E8B84A"
    assert len(eyes) == 2 and all(eye.attrib["fill"] == "#167C80" for eye in eyes)
    assert torso is not None and torso.attrib["fill"] == "#283D6A"


def test_rig_svg_grip_pose_changes_hand_finger_geometry():
    definition = CharacterDefinition(id="hero", name="Hero")
    rig = build_default_rig("hero")
    open_hand = render_rig_svg(
        definition, rig, grip_poses={"right_hand": GripPose(id="open", finger_curl=0)}
    )
    closed_hand = render_rig_svg(
        definition, rig, grip_poses={"right_hand": GripPose(id="closed", finger_curl=1)}
    )

    open_root = ET.fromstring(open_hand)
    closed_root = ET.fromstring(closed_hand)
    open_fingers = open_root.findall(f".//{SVG}line[@data-grip='open']")
    closed_fingers = closed_root.findall(f".//{SVG}line[@data-grip='closed']")
    assert len(open_fingers) == len(closed_fingers) == 3
    assert [item.attrib for item in open_fingers] != [
        item.attrib for item in closed_fingers
    ]


def test_rig_svg_rejects_missing_prop_definition():
    with pytest.raises(ValueError, match="No prop definition"):
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            prop_attachments=[
                PropAttachment(prop_id="unknown", socket_id="right_hand")
            ],
        )


def test_rig_svg_rejects_grip_for_unknown_socket():
    with pytest.raises(ValueError, match="unknown socket"):
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            grip_poses={"missing_hand": GripPose(id="bad")},
        )


def test_rig_svg_renders_asset_backed_prop_at_socket_transform():
    root = ET.fromstring(
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            prop_attachments=[
                PropAttachment(
                    prop_id="lantern",
                    socket_id="right_hand",
                    offset={"x": 3, "y": -2},
                    angle_degrees=15,
                )
            ],
            prop_definitions={
                "lantern": PropDefinition(
                    id="lantern",
                    name="Lantern",
                    width=32,
                    height=48,
                    asset_id="lantern_art",
                )
            },
        )
    )
    prop = root.find(f".//{SVG}g[@data-prop-id='lantern']")
    image = prop.find(f"{SVG}image")
    assert image is not None
    assert image.attrib["href"] == "/api/v1/assets/lantern_art/file"
    assert image.attrib["width"] == "32.000"
    assert prop.attrib["transform"].startswith("translate(")


def test_rig_svg_uses_material_assets_as_clipped_texture_fills():
    from storyrig.core.outfits import MaterialDefinition, OutfitDefinition

    root = ET.fromstring(
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            outfit=OutfitDefinition(
                id="uniform",
                name="Uniform",
                torso_material_id="cloth",
                segment_materials={"upper_arm_l": "sleeve"},
            ),
            materials={
                "cloth": MaterialDefinition(
                    id="cloth", color="#334455", asset_id="cloth_texture"
                ),
                "sleeve": MaterialDefinition(
                    id="sleeve", color="#445566", asset_id="sleeve_texture"
                ),
            },
        )
    )
    patterns = root.findall(f".//{SVG}pattern")
    assert {item.attrib["id"] for item in patterns} == {
        "asset-cloth_texture",
        "asset-sleeve_texture",
    }
    torso = root.find(f".//{SVG}polygon")
    assert torso.attrib["fill"] == "url(#asset-cloth_texture)"
    textured_segment = root.find(f".//{SVG}line[@stroke='url(#asset-sleeve_texture)']")
    assert textured_segment is not None


def test_rig_svg_renders_segment_sprite_in_evaluated_bone_transform():
    from storyrig.core.rig import RigPose

    definition = CharacterDefinition(id="hero", name="Hero")
    rig = build_default_rig("hero")
    rig = rig.model_copy(
        update={
            "segments": [
                segment.model_copy(
                    update={"asset_id": "arm_sprite"}
                ) if segment.id == "upper_arm_l" else segment
                for segment in rig.segments
            ]
        }
    )
    base = ET.fromstring(render_rig_svg(definition, rig))
    animated = ET.fromstring(
        render_rig_svg(
            definition,
            rig,
            RigPose(angle_overrides={"upper_arm_l": 35}),
        )
    )
    base_sprite = base.find(f".//{SVG}g[@data-rig-segment='upper_arm_l']")
    animated_sprite = animated.find(f".//{SVG}g[@data-rig-segment='upper_arm_l']")
    assert base_sprite is not None and animated_sprite is not None
    assert base_sprite.find(f"{SVG}image").attrib["href"] == (
        "/api/v1/assets/arm_sprite/file"
    )
    assert base_sprite.attrib["transform"] != animated_sprite.attrib["transform"]
    assert animated_sprite.find(f"{SVG}image").attrib["width"] == "30.000"


def test_rig_svg_renders_torso_sprite_instead_of_geometric_polygon():
    rig = build_default_rig("hero")
    rig = rig.model_copy(
        update={
            "segments": [
                segment.model_copy(update={"asset_id": "torso_sprite"})
                if segment.id == "torso" else segment
                for segment in rig.segments
            ]
        }
    )
    root = ET.fromstring(
        render_rig_svg(CharacterDefinition(id="hero", name="Hero"), rig)
    )
    torso = root.find(f".//{SVG}g[@data-rig-segment='torso']")
    assert torso is not None
    assert torso.find(f"{SVG}image").attrib["href"] == (
        "/api/v1/assets/torso_sprite/file"
    )
    assert root.find(f".//{SVG}polygon") is None


def test_rig_sprite_uses_atlas_crop_and_normalized_pivot():
    rig = build_default_rig("hero")
    rig = rig.model_copy(
        update={
            "segments": [
                segment.model_copy(
                    update={
                        "asset_id": "hero_atlas",
                        "sprite": {
                            "region": {
                                "source_width": 512,
                                "source_height": 256,
                                "x": 128,
                                "y": 32,
                                "width": 64,
                                "height": 96,
                            },
                            "pivot_x": 0.25,
                            "pivot_y": 0.75,
                        },
                    },
                ) if segment.id == "upper_arm_l" else segment
                for segment in rig.segments
            ]
        }
    )
    root = ET.fromstring(
        render_rig_svg(CharacterDefinition(id="hero", name="Hero"), rig)
    )
    crop = root.find(f".//{SVG}g[@data-rig-segment='upper_arm_l']/{SVG}svg")
    assert crop is not None
    assert crop.attrib["viewBox"] == "128 32 64 96"
    assert crop.attrib["x"] == "-7.500"
    assert crop.attrib["y"] == "-6.750"
    source_image = crop.find(f"{SVG}image")
    assert source_image.attrib["width"] == "512"
    assert source_image.attrib["height"] == "256"


def test_sprite_region_rejects_crop_outside_source_image():
    from pydantic import ValidationError

    from storyrig.core.sprites import SpriteRegion

    with pytest.raises(ValidationError, match="exceeds source image width"):
        SpriteRegion(
            source_width=64,
            source_height=64,
            x=48,
            y=0,
            width=32,
            height=32,
        )


def test_prop_sprite_supports_atlas_crop_and_custom_pivot():
    root = ET.fromstring(
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            prop_attachments=[PropAttachment(prop_id="badge", socket_id="right_hand")],
            prop_definitions={
                "badge": PropDefinition(
                    id="badge",
                    name="Badge",
                    width=20,
                    height=30,
                    asset_id="props_atlas",
                    sprite={
                        "region": {
                            "source_width": 256,
                            "source_height": 128,
                            "x": 16,
                            "y": 24,
                            "width": 40,
                            "height": 60,
                        },
                        "pivot_x": 0.25,
                        "pivot_y": 0.5,
                    },
                )
            },
        )
    )
    crop = root.find(f".//{SVG}g[@data-prop-id='badge']/{SVG}svg")
    assert crop is not None
    assert crop.attrib["viewBox"] == "16 24 40 60"
    assert crop.attrib["width"] == "20.000"
    assert crop.attrib["height"] == "30.000"
    assert crop.attrib["x"] == "-5.000"
    assert crop.attrib["y"] == "-15.000"



def test_rig_svg_renders_animated_geometric_face_and_viseme_values():
    root = ET.fromstring(
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            mouth_open=0.8,
            mouth_round=0.9,
            mouth_width=0.6,
        )
    )
    eyes = root.findall(f".//{SVG}circle[@data-face='eye']")
    mouth = root.find(f".//{SVG}ellipse[@data-face='mouth']")
    assert len(eyes) == 2
    assert mouth is not None
    assert mouth.attrib["data-mouth-open"] == "0.800"
    assert mouth.attrib["data-mouth-round"] == "0.900"
    assert float(mouth.attrib["ry"]) > 0


def test_rig_svg_rejects_out_of_range_facial_viseme_values():
    with pytest.raises(ValueError, match="between zero and one"):
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            mouth_open=1.1,
        )
