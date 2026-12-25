import xml.etree.ElementTree as ET

import pytest
from pydantic import ValidationError

from storyrig.core.models import CharacterDefinition
from storyrig.core.outfits import MaterialDefinition, OutfitDefinition
from storyrig.core.rig import build_default_rig
from storyrig.render.rig_svg import render_rig_svg


SVG = "{http://www.w3.org/2000/svg}"


def test_outfit_materials_style_torso_and_selected_segments():
    definition = CharacterDefinition(id="hero", name="Hero")
    outfit = OutfitDefinition(
        id="traveler",
        name="Traveler",
        torso_material_id="linen",
        segment_materials={"upper_arm_l": "leather"},
    )
    materials = {
        "linen": MaterialDefinition(
            id="linen", color="#D9C7A1", outline_color="#514638"
        ),
        "leather": MaterialDefinition(
            id="leather", color="#75452B", thickness_scale=1.4
        ),
    }

    root = ET.fromstring(
        render_rig_svg(
            definition, build_default_rig("hero"), outfit=outfit, materials=materials
        )
    )
    torso = root.find(f"{SVG}polygon")
    arm = root.findall(f"{SVG}line")[0]
    assert torso.attrib["fill"] == "#D9C7A1"
    assert torso.attrib["stroke"] == "#514638"
    assert arm.attrib["stroke"] == "#75452B"
    assert float(arm.attrib["stroke-width"]) > 9


def test_outfit_rejects_invalid_material_color_and_scale():
    with pytest.raises(ValidationError, match="six-digit hex"):
        MaterialDefinition(id="bad", color="purple")
    with pytest.raises(ValidationError):
        MaterialDefinition(id="bad", color="#FFFFFF", thickness_scale=0)


def test_renderer_rejects_outfit_material_reference_that_is_missing():
    with pytest.raises(ValueError, match="unknown materials"):
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
            outfit=OutfitDefinition(
                id="uniform",
                name="Uniform",
                torso_material_id="missing",
            ),
        )


def test_default_renderer_remains_unchanged_without_outfit():
    root = ET.fromstring(
        render_rig_svg(
            CharacterDefinition(id="hero", name="Hero"),
            build_default_rig("hero"),
        )
    )
    assert root.find(f"{SVG}polygon").attrib["fill"] == "#477DB8"
