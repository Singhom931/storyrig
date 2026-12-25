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
