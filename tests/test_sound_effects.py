from __future__ import annotations

import hashlib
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

    assert result["generator"] == "storyrig-procedural-sfx-v1"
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
