import pytest
from pydantic import ValidationError

from storyrig.core.dialogue import (
    DialogueCue,
    DialogueTrack,
    SpeechAudioFormat,
    SpeechSynthesisProvider,
    SpeechSynthesisRequest,
)


def cue(**overrides):
    values = {
        "id": "line-1",
        "speaker_id": "courier",
        "text": "The lantern is fading.",
        "start_seconds": 1.0,
        "end_seconds": 3.5,
        "voice_id": "courier-neutral",
    }
    values.update(overrides)
    return DialogueCue(**values)


def test_dialogue_track_accepts_timed_lines_and_audio_assets():
    track = DialogueTrack(
        id="scene-dialogue",
        duration_seconds=10,
        cues=[
            cue(audio_file="dialogue/courier/line-1.wav"),
            cue(
                id="line-2",
                speaker_id="keeper",
                start_seconds=4,
                end_seconds=6,
                text="Then we must hurry.",
            ),
        ],
    )
    assert len(track.cues) == 2
    assert track.cues[0].audio_file == "dialogue/courier/line-1.wav"


@pytest.mark.parametrize(
    "audio_file",
    ["../outside.wav", "/absolute.wav", "C:outside.wav", "voice.exe", "folder\\voice.wav"],
)
def test_dialogue_rejects_unsafe_or_unsupported_audio_paths(audio_file):
    with pytest.raises(ValidationError):
        cue(audio_file=audio_file)


def test_dialogue_cue_requires_positive_duration_and_nonblank_text():
    with pytest.raises(ValidationError, match="after start_seconds"):
        cue(start_seconds=2, end_seconds=2)
    with pytest.raises(ValidationError, match="must not be blank"):
        cue(text="   ")


def test_dialogue_track_rejects_duplicate_ids_and_out_of_bounds_cues():
    with pytest.raises(ValidationError, match="IDs must be unique"):
        DialogueTrack(id="track", duration_seconds=10, cues=[cue(), cue()])
    with pytest.raises(ValidationError, match="exceeds dialogue track duration"):
        DialogueTrack(id="track", duration_seconds=2, cues=[cue()])


def test_speech_synthesis_request_is_bounded_and_provider_neutral():
    request = SpeechSynthesisRequest(
        text="Welcome home.",
        voice_id="keeper-warm",
        output_format=SpeechAudioFormat.WAV,
        speaking_rate=1.1,
    )

    class FakeSpeechProvider:
        def synthesize(self, request):
            assert request.voice_id == "keeper-warm"
            return b"RIFF-test-audio"

    provider: SpeechSynthesisProvider = FakeSpeechProvider()
    assert provider.synthesize(request).startswith(b"RIFF")
    with pytest.raises(ValidationError):
        SpeechSynthesisRequest(text="Hello", voice_id="voice", speaking_rate=3)
