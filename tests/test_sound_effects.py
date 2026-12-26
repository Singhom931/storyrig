from __future__ import annotations

import hashlib
import struct
import wave
from types import SimpleNamespace

import pytest

from storyrig.core.sound_effects import generate_scene_sound_effects


def test_scene_sound_effects_render_deterministic_ambience_and_motion_cues(tmp_path):
    scene = SimpleNamespace(
        scene_id="rainy-arrival",
        title="Arrival in the forest",
        summary="Rain falls through the trees as a traveler runs and jumps.",
        dramatic_purpose="Build urgency.",
        actions=[
            SimpleNamespace(motion="run", duration_seconds=2, prop_action=None),
            SimpleNamespace(motion="jump", duration_seconds=1, prop_action=None),
            SimpleNamespace(motion="punch", duration_seconds=1, prop_action="throw"),
        ],
    )
    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    args = {"scene": scene, "duration_seconds": 5}
    result = generate_scene_sound_effects(**args, output_path=first)
    generate_scene_sound_effects(**args, output_path=second)

    assert result["generator"] == "storyrig-procedural-sfx-v3"
    assert result["ambience"] == "rain"
    assert [cue["kind"] for cue in result["cues"]] == [
        "footsteps", "whoosh", "impact", "throw"
    ]
    assert result["cues"][0]["start_seconds"] == 0
    assert result["cues"][1]["start_seconds"] == 2
    assert result["cues"][2]["start_seconds"] == 3
    assert result["cues"][3]["start_seconds"] == 3.7
    assert hashlib.sha256(first.read_bytes()).digest() == hashlib.sha256(
        second.read_bytes()
    ).digest()
    with wave.open(str(first), "rb") as audio:
        assert audio.getnchannels() == 2
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 22_050
        assert audio.getnframes() == 5 * 22_050
        assert any(audio.readframes(audio.getnframes()))


@pytest.mark.parametrize("duration", [0, -1, 901, float("inf")])
def test_scene_sound_effects_reject_unsupported_duration(tmp_path, duration):
    with pytest.raises(ValueError, match="duration must be between"):
        generate_scene_sound_effects(
            scene=SimpleNamespace(title="Quiet room"),
            duration_seconds=duration,
            output_path=tmp_path / "invalid.wav",
        )


def test_scene_sound_effects_use_a_safe_scene_fallback(tmp_path):
    result = generate_scene_sound_effects(
        scene=SimpleNamespace(scene_id="silent", title="An empty room"),
        duration_seconds=2,
        output_path=tmp_path / "room.wav",
    )
    assert result["ambience"] == "interior"
    assert result["cues"] == []


def test_sound_effects_respect_parallel_character_action_timelines(tmp_path):
    scene = SimpleNamespace(
        scene_id="duel",
        title="A forest clearing",
        actions=[
            SimpleNamespace(actor_id="hero", motion="punch", duration_seconds=1),
            SimpleNamespace(actor_id="villain", motion="fall", duration_seconds=1),
            SimpleNamespace(actor_id="hero", motion="kick", duration_seconds=1),
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=3,
        output_path=tmp_path / "duel.wav",
    )
    assert [cue["start_seconds"] for cue in result["cues"]] == [0, 0, 1]


def test_location_id_contributes_to_ambient_sound_selection(tmp_path):
    scene = SimpleNamespace(
        scene_id="market",
        title="A quiet meeting",
        summary="Two friends speak.",
        location_id="old_city_market",
        actions=[],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "market.wav",
    )
    assert result["ambience"] == "city"



def test_footsteps_use_action_surface_material_and_change_the_audio(tmp_path):
    def render(surface: str, filename: str):
        scene = SimpleNamespace(
            scene_id="surface-test",
            title="A quiet corridor",
            summary="A character walks forward.",
            location_id="castle_hall",
            actions=[
                SimpleNamespace(
                    actor_id="hero",
                    motion="walk",
                    duration_seconds=1,
                    description=f"Walks across a {surface} floor.",
                    target=None,
                )
            ],
        )
        return generate_scene_sound_effects(
            scene=scene,
            duration_seconds=2,
            output_path=tmp_path / filename,
        )

    wood = render("wooden", "wood.wav")
    stone = render("stone", "stone.wav")
    assert wood["cues"][0]["surface"] == "wood"
    assert stone["cues"][0]["surface"] == "stone"
    assert (tmp_path / "wood.wav").read_bytes() != (tmp_path / "stone.wav").read_bytes()


def test_prop_interaction_uses_material_and_reports_spatial_pan(tmp_path):
    scene = SimpleNamespace(
        scene_id="prop-audio",
        title="A character in a stone hall",
        width=1920,
        actions=[
            SimpleNamespace(
                actor_id="hero",
                motion="idle",
                duration_seconds=1,
                prop_action="pickup",
                prop_id="iron_sword",
                description="Picks up an iron sword.",
                target=SimpleNamespace(x=1920, y=360),
            )
        ],
    )
    output = tmp_path / "spatial.wav"
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=output,
    )
    cue = result["cues"][0]
    assert cue["kind"] == "pickup"
    assert cue["material"] == "metal"
    assert cue["pan"] == pytest.approx(0.4)
    assert cue["position_x"] == 1344.0
    with wave.open(str(output), "rb") as audio:
        audio.setpos(int(0.7 * 22_050))
        samples = audio.readframes(2205)
    assert any(left != right for left, right in struct.iter_unpack("<hh", samples))


def test_spatial_sound_effects_are_deterministic(tmp_path):
    scene = SimpleNamespace(
        scene_id="spatial-repeat",
        title="A forest path",
        actions=[
            SimpleNamespace(
                actor_id="runner",
                motion="run",
                duration_seconds=1,
                description="Runs over gravel.",
                target=SimpleNamespace(x=0, y=0),
            )
        ],
    )
    first = tmp_path / "first-spatial.wav"
    second = tmp_path / "second-spatial.wav"
    generate_scene_sound_effects(
        scene=scene, duration_seconds=2, output_path=first
    )
    generate_scene_sound_effects(
        scene=scene, duration_seconds=2, output_path=second
    )
    assert hashlib.sha256(first.read_bytes()).digest() == hashlib.sha256(
        second.read_bytes()
    ).digest()



def test_footsteps_pan_continuously_along_authored_character_path(tmp_path):
    scene = SimpleNamespace(
        scene_id="moving-runner",
        title="A runner crosses the bridge",
        summary="The runner sprints from left to right.",
        width=1920,
        actions=[
            SimpleNamespace(
                actor_id="runner",
                motion="run",
                duration_seconds=1.2,
                target=SimpleNamespace(x=1920, y=540),
                description="Runs over wooden floorboards.",
            )
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "moving-runner.wav",
    )
    footsteps = [cue for cue in result["cues"] if cue["kind"] == "footsteps"]
    assert len(footsteps) == 4
    pans = [cue["pan"] for cue in footsteps]
    assert pans == sorted(pans)
    assert pans[0] < 0
    assert pans[-1] > 0
    assert [cue["position_x"] for cue in footsteps] == sorted(
        cue["position_x"] for cue in footsteps
    )
    assert all(cue["surface"] == "wood" for cue in footsteps)


def test_next_action_continues_from_previous_actor_position(tmp_path):
    scene = SimpleNamespace(
        scene_id="two-moves",
        title="A character crosses the room",
        summary="The character walks to the door and then runs back.",
        width=1920,
        actions=[
            SimpleNamespace(
                actor_id="hero",
                motion="walk",
                duration_seconds=1,
                target=SimpleNamespace(x=1500, y=500),
                description="Walks over stone.",
            ),
            SimpleNamespace(
                actor_id="hero",
                motion="run",
                duration_seconds=1,
                target=SimpleNamespace(x=0, y=500),
                description="Runs over stone.",
            ),
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "two-moves.wav",
    )
    footsteps = [cue for cue in result["cues"] if cue["kind"] == "footsteps"]
    assert footsteps[0]["position_x"] < footsteps[2]["position_x"]
    assert footsteps[3]["position_x"] > footsteps[-1]["position_x"]
    assert footsteps[3]["pan"] > footsteps[-1]["pan"]



def test_registered_prop_material_overrides_name_heuristics(tmp_path):
    from storyrig.core.props import PropDefinition

    scene = SimpleNamespace(
        scene_id="registered-prop",
        title="A character picks up an iron sword.",
        width=1920,
        height=1080,
        actions=[
            SimpleNamespace(
                actor_id="hero",
                motion="idle",
                duration_seconds=1,
                prop_action="pickup",
                prop_id="heirloom",
                description="Picks up the heirloom.",
                target=SimpleNamespace(x=960, y=540),
            )
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "registered.wav",
        prop_definitions={
            "heirloom": PropDefinition(
                id="heirloom", name="Heirloom", material="glass"
            )
        },
    )
    cue = next(item for item in result["cues"] if item["kind"] == "pickup")
    assert cue["material"] == "glass"


def test_distance_attenuation_reduces_gain_away_from_listener(tmp_path):
    scene = SimpleNamespace(
        scene_id="distance",
        title="A character makes two impacts",
        width=1920,
        height=1080,
        listener_position=SimpleNamespace(x=960, y=540),
        actions=[
            SimpleNamespace(
                actor_id="near",
                motion="punch",
                duration_seconds=1,
                target=SimpleNamespace(x=960, y=540),
            ),
            SimpleNamespace(
                actor_id="far",
                motion="punch",
                duration_seconds=1,
                target=SimpleNamespace(x=0, y=0),
            ),
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "distance.wav",
    )
    near, far = result["cues"]
    assert near["distance_gain"] == pytest.approx(1.0)
    assert far["distance_gain"] < near["distance_gain"]
    assert result["listener_position"] == {"x": 960.0, "y": 540.0}


def test_cave_reverb_is_stronger_than_open_air_reverb(tmp_path):
    def render(location: str, name: str):
        return generate_scene_sound_effects(
            scene=SimpleNamespace(
                scene_id="acoustic-space",
                title="A character punches.",
                location_id=location,
                actions=[
                    SimpleNamespace(
                        actor_id="hero",
                        motion="punch",
                        duration_seconds=1,
                        target=SimpleNamespace(x=960, y=540),
                    )
                ],
            ),
            duration_seconds=2,
            output_path=tmp_path / name,
        )

    cave = render("cave", "cave.wav")
    forest = render("forest", "forest.wav")
    assert cave["reverb"]["wet"] > forest["reverb"]["wet"]
    assert cave["reverb"]["feedback"] > forest["reverb"]["feedback"]
    assert (tmp_path / "cave.wav").read_bytes() != (
        tmp_path / "forest.wav"
    ).read_bytes()


def test_dialogue_can_direct_ambience_when_scene_description_is_generic(tmp_path):
    scene = SimpleNamespace(
        scene_id="river-crossing",
        title="A quiet encounter",
        summary="Two travelers pause and speak.",
        dramatic_purpose="Create a moment of reflection.",
        dialogue=[SimpleNamespace(text="Listen to the river flowing nearby.")],
        actions=[],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "dialogue-river.wav",
    )
    assert result["ambience"] == "water"
    assert result["ambience_source"] == "dialogue"


def test_action_description_can_direct_ambience_but_location_wins(tmp_path):
    scene = SimpleNamespace(
        scene_id="rainy-market",
        title="A quiet meeting",
        summary="Two friends wait.",
        location_id="old_city_market",
        dialogue=[],
        actions=[
            SimpleNamespace(
                motion="idle",
                description="Rain falls steadily around them.",
                prop_action=None,
            )
        ],
    )
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "market-rain.wav",
    )
    assert result["ambience"] == "city"
    assert result["ambience_source"] == "location"

    scene.location_id = ""
    action_result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=tmp_path / "action-rain.wav",
    )
    assert action_result["ambience"] == "rain"
    assert action_result["ambience_source"] == "action"


def test_scene_ambience_layers_combine_location_and_weather_without_duplicates(tmp_path):
    scene = SimpleNamespace(
        scene_id="rainy-forest",
        title="A rainy forest clearing",
        summary="Rain falls through the trees.",
        location_id="forest",
        dialogue=[],
        actions=[],
    )
    output = tmp_path / "layered-ambience.wav"
    result = generate_scene_sound_effects(
        scene=scene,
        duration_seconds=2,
        output_path=output,
    )

    assert result["ambience"] == "forest"
    assert result["ambience_source"] == "location"
    assert result["ambience_layers"] == [
        {"ambience": "forest", "source": "location"},
        {"ambience": "rain", "source": "scene"},
    ]
    assert output.is_file()


def test_scene_ambience_layers_are_bounded_and_deterministic(tmp_path):
    scene = SimpleNamespace(
        scene_id="stormy-waterfront",
        title="A stormy forest beside a river in a village",
        summary="Wind and rain sweep across the shore.",
        location_id="",
        dialogue=[],
        actions=[],
    )
    first = tmp_path / "layered-first.wav"
    second = tmp_path / "layered-second.wav"
    result = generate_scene_sound_effects(
        scene=scene, duration_seconds=2, output_path=first
    )
    repeated = generate_scene_sound_effects(
        scene=scene, duration_seconds=2, output_path=second
    )

    assert 1 <= len(result["ambience_layers"]) <= 3
    assert result["ambience_layers"] == repeated["ambience_layers"]
    assert first.read_bytes() == second.read_bytes()
