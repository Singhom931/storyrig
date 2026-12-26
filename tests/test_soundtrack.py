from __future__ import annotations

import hashlib
import wave
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

from storyrig.core.soundtrack import generate_story_soundtrack


def _scenes():
    return [
        SimpleNamespace(
            title="The forest gate",
            summary="Two travelers discover a hidden path beneath ancient trees.",
            dramatic_purpose="Build wonder before the reveal.",
        ),
        SimpleNamespace(
            title="A hopeful dawn",
            summary="The travelers step into the light.",
            dramatic_purpose="Resolve the journey with warmth.",
        ),
    ]


def test_story_soundtrack_writes_non_silent_stereo_wav(tmp_path):
    output = tmp_path / "music" / "story.wav"
    result = generate_story_soundtrack(
        title="The Forest Gate",
        tone="hopeful",
        scenes=_scenes(),
        duration_seconds=8,
        output_path=output,
    )

    assert result["mood"] == "major"
    assert result["generator"] == "storyrig-procedural-v4"
    assert output.is_file()
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 2
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 22_050
        assert audio.getnframes() == 8 * 22_050
        frames = audio.readframes(audio.getnframes())
    assert any(frames)


def test_concurrent_story_soundtrack_writes_to_same_destination_are_atomic(tmp_path):
    output = tmp_path / "music" / "shared.wav"

    def render(title):
        return generate_story_soundtrack(
            title=title,
            tone="hopeful",
            scenes=_scenes(),
            duration_seconds=2,
            output_path=output,
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(render, ["The Forest Gate", "The Hidden Path"]))

    assert len(results) == 2
    assert output.is_file()
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 2
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 22_050
        assert audio.getnframes() == 2 * 22_050
        assert any(audio.readframes(audio.getnframes()))
    assert not list(output.parent.glob(".shared.wav.*.tmp"))


def test_story_soundtrack_is_deterministic_for_the_same_story(tmp_path):
    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    args = {
        "title": "The Last Lantern",
        "tone": "mysterious and dark",
        "scenes": _scenes(),
        "duration_seconds": 6,
    }
    first_result = generate_story_soundtrack(**args, output_path=first)
    second_result = generate_story_soundtrack(**args, output_path=second)

    assert first_result["mood"] == "minor"
    assert first_result["key"] == second_result["key"]
    assert first_result["tempo_bpm"] == second_result["tempo_bpm"]
    assert hashlib.sha256(first.read_bytes()).digest() == hashlib.sha256(
        second.read_bytes()
    ).digest()


def test_story_soundtrack_changes_mood_and_intensity_between_scenes(tmp_path):
    scenes = [
        SimpleNamespace(
            scene_id="quiet-dawn",
            title="Hopeful quiet dawn",
            summary="A gentle, hopeful morning settles over the village.",
            dramatic_purpose="Let the heroes reflect on their journey.",
            duration_seconds=4,
        ),
        SimpleNamespace(
            scene_id="dangerous-chase",
            title="The dangerous chase",
            summary="A pursuit erupts as the heroes run from danger.",
            dramatic_purpose="Build urgent action.",
            duration_seconds=4,
        ),
    ]
    result = generate_story_soundtrack(
        title="A journey",
        tone="adventure",
        scenes=scenes,
        duration_seconds=8,
        output_path=tmp_path / "scene-aware.wav",
    )

    assert result["generator"] == "storyrig-procedural-v4"
    assert len(result["sections"]) == 2
    quiet, chase = result["sections"]
    assert quiet["scene_id"] == "quiet-dawn"
    assert quiet["mood"] == "major"
    assert quiet["intensity"] == 0.58
    assert quiet["instruments"] == ["warm_pad", "soft_melody"]
    assert quiet["transition_seconds"] == 0
    assert quiet["start_seconds"] == 0
    assert quiet["end_seconds"] == 4
    assert chase["scene_id"] == "dangerous-chase"
    assert chase["mood"] == "minor"
    assert chase["intensity"] == 1.25
    assert chase["instruments"] == [
        "warm_pad",
        "bass",
        "plucked_arp",
        "melody",
        "rhythmic_arp",
        "low_pulse",
    ]
    assert chase["transition_seconds"] == 1.25
    assert result["transition"] == "linear-crossfade"
    assert chase["start_seconds"] == 4
    assert chase["end_seconds"] == 8


@pytest.mark.parametrize("duration", [0, -1, 901, float("inf")])
def test_story_soundtrack_rejects_unsupported_duration(tmp_path, duration):
    with pytest.raises(ValueError, match="duration must be between"):
        generate_story_soundtrack(
            title="A short story",
            tone="hopeful",
            scenes=_scenes(),
            duration_seconds=duration,
            output_path=tmp_path / "story.wav",
        )


def test_story_soundtrack_requires_scenes(tmp_path):
    with pytest.raises(ValueError, match="At least one scene"):
        generate_story_soundtrack(
            title="Empty story",
            tone="neutral",
            scenes=[],
            duration_seconds=5,
            output_path=tmp_path / "story.wav",
        )


def test_character_leitmotifs_recur_consistently_across_scenes(tmp_path):
    scenes = [
        SimpleNamespace(
            scene_id="arrival",
            title="A quiet arrival",
            summary="Luna and Milo reach the village.",
            dramatic_purpose="Introduce the companions.",
            duration_seconds=5,
            character_ids=["luna", "milo"],
        ),
        SimpleNamespace(
            scene_id="departure",
            title="The departure",
            summary="Luna leaves the village alone.",
            dramatic_purpose="Begin a new journey.",
            duration_seconds=5,
            character_ids=["luna"],
        ),
    ]
    result = generate_story_soundtrack(
        title="The companions",
        tone="hopeful",
        scenes=scenes,
        duration_seconds=10,
        output_path=tmp_path / "leitmotifs.wav",
    )

    arrival, departure = result["sections"]
    arrival_motifs = {
        item["character_id"]: item["notes"]
        for item in arrival["character_motifs"]
    }
    departure_motifs = {
        item["character_id"]: item["notes"]
        for item in departure["character_motifs"]
    }
    assert arrival_motifs["luna"] == departure_motifs["luna"]
    assert arrival_motifs["luna"] != arrival_motifs["milo"]
    assert "character_leitmotif" in arrival["instruments"]
    assert "character_leitmotif" in departure["instruments"]
    assert "milo" not in departure_motifs


def test_character_leitmotifs_change_the_rendered_audio(tmp_path):
    plain_scene = SimpleNamespace(
        title="The crossing",
        summary="A traveler crosses a quiet bridge.",
        dramatic_purpose="Create anticipation.",
        duration_seconds=5,
    )
    character_scene = SimpleNamespace(
        title="The crossing",
        summary="A traveler crosses a quiet bridge.",
        dramatic_purpose="Create anticipation.",
        duration_seconds=5,
        character_ids=["traveler"],
    )
    args = {
        "title": "The crossing",
        "tone": "mysterious",
        "duration_seconds": 5,
    }
    plain = tmp_path / "plain.wav"
    themed = tmp_path / "themed.wav"
    generate_story_soundtrack(**args, scenes=[plain_scene], output_path=plain)
    generate_story_soundtrack(**args, scenes=[character_scene], output_path=themed)
    assert hashlib.sha256(plain.read_bytes()).digest() != hashlib.sha256(
        themed.read_bytes()
    ).digest()


def test_dialogue_and_action_descriptions_direct_scene_score(tmp_path):
    from types import SimpleNamespace

    scenes = [
        SimpleNamespace(
            scene_id="escape",
            title="The escape",
            summary="The travelers cross a narrow passage.",
            dramatic_purpose="Move the story forward.",
            duration_seconds=5,
            dialogue=[
                SimpleNamespace(
                    text="I'm terrified. Run! They're chasing us!"
                )
            ],
            actions=[],
        ),
        SimpleNamespace(
            scene_id="quiet",
            title="The refuge",
            summary="The travelers reach shelter.",
            dramatic_purpose="Let the travelers recover.",
            duration_seconds=5,
            dialogue=[],
            actions=[
                SimpleNamespace(
                    motion="idle",
                    description="A gentle, quiet moment of relief.",
                    prop_action=None,
                )
            ],
        ),
    ]
    result = generate_story_soundtrack(
        title="The passage",
        tone="adventure",
        scenes=scenes,
        duration_seconds=10,
        output_path=tmp_path / "dialogue-directed.wav",
    )

    escape, refuge = result["sections"]
    assert escape["mood"] == "minor"
    assert escape["intensity"] == 1.25
    assert refuge["intensity"] == 0.58
    assert "low_pulse" in escape["instruments"]
    assert "low_pulse" not in refuge["instruments"]
