from __future__ import annotations

import wave

import pytest

from storyrig.api.production_workflows import _retime_dialogue_track_to_audio
from storyrig.core.dialogue import DialogueCue, DialogueTrack
from storyrig.core.director import DirectorSceneDraft


def test_project_duration_overflow_identifies_longest_dialogue_audio(tmp_path, monkeypatch):
    audio_root = tmp_path / "audio"
    audio_file = audio_root / "dialogue" / "unexpectedly-long-line.wav"
    audio_file.parent.mkdir(parents=True)
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    # A tiny 4,000-second WAV: one frame per second keeps the fixture small.
    with wave.open(str(audio_file), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(1)
        output.setframerate(1)
        output.writeframes(b"\\x00" * 4000)
    scenes = [
        DirectorSceneDraft(
            scene_id="opening",
            title="Opening",
            summary="A character begins speaking.",
            dramatic_purpose="Introduce the story.",
            duration_seconds=6,
            character_ids=["hero"],
        ),
        DirectorSceneDraft(
            scene_id="ending",
            title="Ending",
            summary="The story concludes.",
            dramatic_purpose="Resolve the story.",
            duration_seconds=6,
            character_ids=["hero"],
        ),
    ]
    track = DialogueTrack(
        id="dialogue-story",
        duration_seconds=12,
        speakers=[],
        cues=[
            DialogueCue(
                id="unexpectedly-long-line",
                speaker_id="hero",
                text="A short spoken line.",
                start_seconds=0.5,
                end_seconds=5.5,
                audio_file="dialogue/unexpectedly-long-line.wav",
                audio_duration_seconds=4000,
            )
        ],
    )

    with pytest.raises(ValueError) as error:
        _retime_dialogue_track_to_audio(track, scenes)

    message = str(error.value)
    assert "projected duration 4007.0s" in message
    assert "unexpectedly-long-line: 4000.0s" in message
    assert "dialogue/unexpectedly-long-line.wav" in message
    assert "speech is never truncated" in message
