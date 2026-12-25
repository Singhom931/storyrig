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


def test_espeak_provider_invokes_cli_with_bounded_rate_and_stdin(monkeypatch):
    provider = EspeakNGProvider.__new__(EspeakNGProvider)
    provider.executable = "/usr/bin/espeak-ng"
    provider.timeout_seconds = 5
    provider.max_output_bytes = 1024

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
    assert provider.synthesize(request()).startswith(b"RIFF")


def test_espeak_provider_rejects_unsupported_output_and_voice_ids():
    provider = EspeakNGProvider.__new__(EspeakNGProvider)
    provider.executable = "/usr/bin/espeak-ng"
    provider.timeout_seconds = 5
    provider.max_output_bytes = 1024
    with pytest.raises(ValueError, match="WAV output only"):
        provider.synthesize(request(output_format=SpeechAudioFormat.MP3))
    with pytest.raises(ValueError, match="Voice ID"):
        provider.synthesize(request(voice_id="-unsafe"))


def test_espeak_provider_rejects_failed_or_invalid_cli_output(monkeypatch):
    provider = EspeakNGProvider.__new__(EspeakNGProvider)
    provider.executable = "/usr/bin/espeak-ng"
    provider.timeout_seconds = 5
    provider.max_output_bytes = 1024

    class Failed:
        returncode = 1
        stdout = b""
        stderr = b"bad voice"

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Failed())
    with pytest.raises(RuntimeError, match="bad voice"):
        provider.synthesize(request())

    class Invalid:
        returncode = 0
        stdout = b"not wav"
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Invalid())
    with pytest.raises(RuntimeError, match="invalid WAV"):
        provider.synthesize(request())
