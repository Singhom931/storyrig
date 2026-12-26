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

    assert result["generator"] == "storyrig-procedural-sfx-v2"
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
    assert cue["pan"] == 1.0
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
