from __future__ import annotations

import io
import json
import subprocess
import sys
import types
import wave

import pytest

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest
from storyrig.core.speech_provider import (
    EspeakNGProvider,
    KokoroProvider,
    _load_kokoro_runtime,
    measure_wav_duration,
    create_speech_provider_from_env,
)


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



def test_piper_provider_synthesizes_to_private_wav_file(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import PiperProvider

    model = tmp_path / "en_US-test-medium.onnx"
    model.write_bytes(b"model")
    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    instance = PiperProvider(
        str(model), "piper", voice_id="test-en", language="en", max_output_bytes=128
    )

    class Result:
        returncode = 0
        stderr = b""

    def fake_run(command, **kwargs):
        assert command[:3] == ["/usr/bin/piper", "--model", str(model.resolve())]
        assert command[command.index("--length_scale") + 1] == "0.5000"
        assert kwargs["input"] == b"Hello from StoryRig."
        assert kwargs["timeout"] == 60
        output_path = command[command.index("--output_file") + 1]
        with open(output_path, "wb") as output:
            output.write(b"RIFF" + b"\x00" * 4 + b"WAVE" + b"\x00" * 40)
        return Result()

    monkeypatch.setattr("storyrig.core.speech_provider.subprocess.run", fake_run)
    audio = instance.synthesize(request(voice_id="test-en", speaking_rate=2.0))
    assert audio.startswith(b"RIFF")
    assert instance.list_voices()[0]["id"] == "test-en"


def test_piper_provider_rejects_unknown_voice_and_missing_model(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import PiperProvider

    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    with pytest.raises(RuntimeError, match="model.*not found"):
        PiperProvider(str(tmp_path / "missing.onnx"))
    model = tmp_path / "voice.onnx"
    model.write_bytes(b"model")
    instance = PiperProvider(str(model), voice_id="voice")
    with pytest.raises(ValueError, match="does not match configured voice"):
        instance.synthesize(request(voice_id="another-voice"))
    with pytest.raises(ValueError, match="WAV output only"):
        instance.synthesize(request(voice_id="voice", output_format=SpeechAudioFormat.MP3))


def test_piper_provider_rejects_failed_or_oversized_output(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import PiperProvider

    model = tmp_path / "voice.onnx"
    model.write_bytes(b"model")
    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    instance = PiperProvider(str(model), voice_id="voice", max_output_bytes=48)

    class Failed:
        returncode = 1
        stderr = b"model load failed"

    monkeypatch.setattr(
        "storyrig.core.speech_provider.subprocess.run", lambda *args, **kwargs: Failed()
    )
    with pytest.raises(RuntimeError, match="model load failed"):
        instance.synthesize(request(voice_id="voice"))

    class Success:
        returncode = 0
        stderr = b""

    def oversized(command, **kwargs):
        with open(command[command.index("--output_file") + 1], "wb") as output:
            output.write(b"RIFF" + b"\x00" * 4 + b"WAVE" + b"\x00" * 100)
        return Success()

    monkeypatch.setattr("storyrig.core.speech_provider.subprocess.run", oversized)
    with pytest.raises(RuntimeError, match="output limit"):
        instance.synthesize(request(voice_id="voice"))


def _streaming_wav_with_unknown_data_size(sentinel: int = 0xFFFFFFFF) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(8000)
        output.writeframes(b"\x00\x00" * 8000)
    audio = bytearray(buffer.getvalue())
    riff_size = min(sentinel + 36, 0xFFFFFFFF)
    audio[4:8] = riff_size.to_bytes(4, "little")
    data_offset = audio.index(b"data") + 4
    audio[data_offset : data_offset + 4] = sentinel.to_bytes(4, "little")
    return bytes(audio)


def test_espeak_provider_repairs_unknown_streaming_wav_length(monkeypatch):
    from storyrig.core.speech_provider import measure_wav_duration

    instance = provider()
    instance.max_output_bytes = 20_000

    class Result:
        returncode = 0
        stdout = _streaming_wav_with_unknown_data_size()
        stderr = b""

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: Result())
    audio = instance.synthesize(request())

    assert int.from_bytes(audio[4:8], "little") == len(audio) - 8
    assert measure_wav_duration(audio) == pytest.approx(1.0)


@pytest.mark.parametrize("sentinel", [0xFFFFFFFF, 0x7FFFF000])
def test_wav_duration_measurement_repairs_existing_streaming_files(sentinel):
    from storyrig.core.speech_provider import measure_wav_duration

    audio = _streaming_wav_with_unknown_data_size(sentinel)
    assert measure_wav_duration(audio) == pytest.approx(1.0)



def test_multi_voice_piper_routes_each_character_to_its_installed_model(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import MultiVoicePiperProvider

    maya_model = tmp_path / "maya.onnx"
    orin_model = tmp_path / "orin.onnx"
    maya_model.write_bytes(b"maya")
    orin_model.write_bytes(b"orin")
    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    instance = MultiVoicePiperProvider({
        "maya": {"model": str(maya_model), "language": "en", "name": "Maya"},
        "orin": {"model": str(orin_model), "language": "en", "name": "Orin"},
    })
    used_models = []

    class Success:
        returncode = 0
        stderr = b""

    def fake_run(command, **kwargs):
        used_models.append(command[command.index("--model") + 1])
        with open(command[command.index("--output_file") + 1], "wb") as output:
            output.write(b"RIFF" + b"\x00" * 4 + b"WAVE" + b"\x00" * 40)
        return Success()

    monkeypatch.setattr("storyrig.core.speech_provider.subprocess.run", fake_run)
    assert instance.synthesize(request(voice_id="maya")).startswith(b"RIFF")
    assert instance.synthesize(request(voice_id="orin")).startswith(b"RIFF")
    assert used_models == [str(maya_model.resolve()), str(orin_model.resolve())]
    assert [(voice["id"], voice["name"]) for voice in instance.list_voices()] == [
        ("maya", "Maya"), ("orin", "Orin")
    ]


def test_multi_voice_piper_rejects_unknown_and_invalid_registry_entries(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import MultiVoicePiperProvider

    model = tmp_path / "maya.onnx"
    model.write_bytes(b"maya")
    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    instance = MultiVoicePiperProvider({"maya": {"model": str(model)}})
    with pytest.raises(ValueError, match="not configured"):
        instance.synthesize(request(voice_id="unknown"))
    with pytest.raises(ValueError, match="requires a model path"):
        MultiVoicePiperProvider({"maya": {"language": "en"}})
    with pytest.raises(ValueError, match="invalid voice ID"):
        MultiVoicePiperProvider({"../maya": {"model": str(model)}})
    with pytest.raises(RuntimeError, match="model.*not found"):
        MultiVoicePiperProvider({"orin": {"model": str(tmp_path / "missing.onnx")}})


def test_piper_factory_prefers_explicit_multi_voice_registry(tmp_path, monkeypatch):
    from storyrig.core.speech_provider import (
        MultiVoicePiperProvider,
        create_speech_provider_from_env,
    )

    model = tmp_path / "maya.onnx"
    model.write_bytes(b"maya")
    monkeypatch.setattr("storyrig.core.speech_provider.shutil.which", lambda _: "/usr/bin/piper")
    monkeypatch.setenv("STORYRIG_TTS_PROVIDER", "piper")
    monkeypatch.setenv("STORYRIG_PIPER_VOICES", json.dumps({
        "maya": {"model": str(model), "language": "en", "name": "Maya"}
    }))
    monkeypatch.delenv("STORYRIG_PIPER_MODEL", raising=False)
    provider = create_speech_provider_from_env()
    assert isinstance(provider, MultiVoicePiperProvider)
    assert provider.list_voices()[0]["name"] == "Maya"


def test_piper_factory_rejects_malformed_voice_registry(monkeypatch):
    from storyrig.core.speech_provider import create_speech_provider_from_env

    monkeypatch.setenv("STORYRIG_TTS_PROVIDER", "piper")
    monkeypatch.setenv("STORYRIG_PIPER_VOICES", "{not-json")
    with pytest.raises(RuntimeError, match="valid JSON"):
        create_speech_provider_from_env()


def test_kokoro_provider_uses_selected_character_voice_and_returns_valid_wav(
    tmp_path, monkeypatch
):
    model_path = tmp_path / "kokoro.onnx"
    voices_path = tmp_path / "voices.bin"
    model_path.write_bytes(b"model")
    voices_path.write_bytes(b"voices")
    calls = {}

    class FakeKokoro:
        def __init__(self, model, voices):
            calls["files"] = (model, voices)

        def create(self, text, *, voice, speed, lang):
            calls["request"] = (text, voice, speed, lang)
            return [0.0] * 2400, 24000

    def write_wav(target, samples, sample_rate, *, format, subtype):
        assert format == "WAV"
        assert subtype == "PCM_16"
        with wave.open(target, "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(b"\\x00\\x00" * len(samples))

    kokoro_module = types.ModuleType("kokoro_onnx")
    kokoro_module.Kokoro = FakeKokoro
    soundfile_module = types.ModuleType("soundfile")
    soundfile_module.write = write_wav
    monkeypatch.setitem(sys.modules, "kokoro_onnx", kokoro_module)
    monkeypatch.setitem(sys.modules, "soundfile", soundfile_module)
    _load_kokoro_runtime.cache_clear()

    provider = KokoroProvider(str(model_path), str(voices_path))
    audio = provider.synthesize(
        request(text="A natural character line.", voice_id="bf_emma", speaking_rate=0.9)
    )

    assert calls["files"] == (str(model_path.resolve()), str(voices_path.resolve()))
    assert calls["request"] == ("A natural character line.", "bf_emma", 0.9, "en-gb")
    assert audio.startswith(b"RIFF")
    assert measure_wav_duration(audio) == pytest.approx(0.1)
    assert len(provider.list_voices()) == 28


def test_kokoro_provider_requires_model_assets_and_known_voice(tmp_path):
    model_path = tmp_path / "kokoro.onnx"
    voices_path = tmp_path / "voices.bin"
    model_path.write_bytes(b"model")
    voices_path.write_bytes(b"voices")
    provider = KokoroProvider(str(model_path), str(voices_path))

    with pytest.raises(ValueError, match="not available"):
        provider.synthesize(request(voice_id="unknown-voice"))
    with pytest.raises(RuntimeError, match="not found"):
        KokoroProvider(str(tmp_path / "missing.onnx"), str(voices_path))


def test_kokoro_provider_is_selected_from_environment(tmp_path, monkeypatch):
    model_path = tmp_path / "kokoro.onnx"
    voices_path = tmp_path / "voices.bin"
    model_path.write_bytes(b"model")
    voices_path.write_bytes(b"voices")
    monkeypatch.setenv("STORYRIG_TTS_PROVIDER", "kokoro")
    monkeypatch.setenv("STORYRIG_KOKORO_MODEL", str(model_path))
    monkeypatch.setenv("STORYRIG_KOKORO_VOICES", str(voices_path))

    provider = create_speech_provider_from_env()

    assert isinstance(provider, KokoroProvider)
    assert provider.provider_name == "kokoro"


def test_kokoro_provider_requires_both_model_paths(monkeypatch):
    monkeypatch.setenv("STORYRIG_TTS_PROVIDER", "kokoro")
    monkeypatch.delenv("STORYRIG_KOKORO_MODEL", raising=False)
    monkeypatch.delenv("STORYRIG_KOKORO_VOICES", raising=False)

    with pytest.raises(RuntimeError, match="STORYRIG_KOKORO_MODEL"):
        create_speech_provider_from_env()
