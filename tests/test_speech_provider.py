from __future__ import annotations

import subprocess

import pytest

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest
from storyrig.core.speech_provider import EspeakNGProvider


def request(**overrides):
    values = {"text": "Hello from StoryRig.", "voice_id": "en",
              "output_format": SpeechAudioFormat.WAV, "speaking_rate": 1.0}
    values.update(overrides)
    return SpeechSynthesisRequest(**values)


def provider():
    instance = EspeakNGProvider.__new__(EspeakNGProvider)
    instance.executable = "/usr/bin/espeak-ng"
    instance.timeout_seconds = 5
    instance.max_output_bytes = 1024
    return instance


def test_espeak_provider_invokes_cli_with_bounded_rate_and_stdin(monkeypatch):
    instance = provider()

    class Result:
        returncode = 0
        stdout = b"RIFF" + b"\x00" * 4 + b"WAVE" + b"\x00" * 40
        stderr = b""

    def fake_run(command, **kwargs):
        assert command[:3] == ["/usr/bin/espeak-ng", "--stdout", "--stdin"]
        assert command[command.index("-s") + 1] == "175"
        assert kwargs["input"] == b"Hello from StoryRig."
        assert kwargs["timeout"] == 5
        return Result()

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert instance.synthesize(request()).startswith(b"RIFF")


def test_espeak_provider_rejects_unsupported_output_and_voice_ids():
    instance = provider()
    with pytest.raises(ValueError, match="WAV output only"):
        instance.synthesize(request(output_format=SpeechAudioFormat.MP3))
    with pytest.raises(ValueError, match="Voice ID"):
        instance.synthesize(request(voice_id="-unsafe"))


def test_espeak_provider_rejects_failed_or_invalid_cli_output(monkeypatch):
    instance = provider()

    class Failed:
        returncode = 1
        stdout = b""
        stderr = b"bad voice"

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Failed())
    with pytest.raises(RuntimeError, match="bad voice"):
        instance.synthesize(request())

    class Invalid:
        returncode = 0
        stdout = b"not wav"
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Invalid())
    with pytest.raises(RuntimeError, match="invalid WAV"):
        instance.synthesize(request())


def test_espeak_provider_parses_voice_catalog_and_ignores_header(monkeypatch):
    instance = provider()

    class Result:
        returncode = 0
        stdout = (
            b"Pty Language Age/Gender VoiceName          File                 Other Languages\n"
            b" 5  en             --/M  English (America)     en-us                (en 4)\n"
            b" 5  en             --/M  English (Caribbean)   en-029               (en 4)\n"
            b" 5  fr             --/F  French                fr                   (fr 5)\n"
            b" 5  af             --/M  afrikaans             gmw\\\\af\n"
        )
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda command, **kwargs: Result())
    voices = instance.list_voices()
    assert [voice["id"] for voice in voices] == ["en-us", "en-029", "fr", "af"]
    assert voices[0]["name"] == "English (America)"
    assert voices[0]["language"] == "en"


def test_espeak_provider_voice_discovery_reports_cli_errors(monkeypatch):
    instance = provider()

    class Failed:
        returncode = 1
        stdout = b""
        stderr = b"voice database unavailable"

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Failed())
    with pytest.raises(RuntimeError, match="voice database unavailable"):
        instance.list_voices()
