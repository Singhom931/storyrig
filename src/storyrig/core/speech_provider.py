from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest


def normalize_streaming_wav(audio: bytes) -> bytes:
    """Repair the unknown-length data sentinel emitted by streaming WAV writers."""
    if len(audio) < 12 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise ValueError("Audio payload is not a valid RIFF/WAVE file.")
    normalized = bytearray(audio)
    offset = 12
    repaired = False
    while offset + 8 <= len(normalized):
        chunk_id = bytes(normalized[offset : offset + 4])
        chunk_size = int.from_bytes(normalized[offset + 4 : offset + 8], "little")
        data_offset = offset + 8
        # eSpeak NG can emit 0x7FFFF000 (2 GiB minus 4 KiB) as its
        # streaming data-size placeholder, in addition to the conventional
        # 0xFFFFFFFF sentinel. Both mean that the final size must be derived
        # from the bytes actually captured from the completed process.
        if chunk_id == b"data" and chunk_size in {0xFFFFFFFF, 0x7FFFF000}:
            actual_size = len(normalized) - data_offset
            if actual_size > 0xFFFFFFFF:
                raise ValueError("WAV data chunk exceeds the RIFF size limit.")
            normalized[offset + 4 : offset + 8] = actual_size.to_bytes(4, "little")
            repaired = True
            break
        next_offset = data_offset + chunk_size + (chunk_size & 1)
        if next_offset <= offset or next_offset > len(normalized):
            break
        offset = next_offset
    if repaired:
        normalized[4:8] = (len(normalized) - 8).to_bytes(4, "little")
    return bytes(normalized)


def measure_wav_duration(audio: bytes) -> float:
    """Measure WAV duration after repairing streaming writers' unknown data size."""
    normalized = normalize_streaming_wav(audio)
    with wave.open(io.BytesIO(normalized), "rb") as audio_file:
        frames = audio_file.getnframes()
        sample_rate = audio_file.getframerate()
        if frames <= 0 or sample_rate <= 0:
            raise ValueError("WAV audio must contain frames and a valid sample rate.")
        return frames / sample_rate


class EspeakNGProvider:
    """Local WAV speech synthesis and voice discovery backed by eSpeak NG."""

    provider_name = "espeak-ng"

    _VOICE_LINE = re.compile(
        r"^\s*(?P<priority>\d+)\s+(?P<language>\S+)\s+"
        r"(?P<age_gender>\S+)\s+(?P<name>.+?)\s{2,}"
        r"(?P<voice_id>\S+)(?:\s+(?P<other_languages>.*))?$"
    )

    def __init__(self, executable: str = "espeak-ng", *, timeout_seconds: float = 30,
                 max_output_bytes: int = 20 * 1024 * 1024) -> None:
        resolved = shutil.which(executable)
        if resolved is None:
            raise RuntimeError(f"eSpeak NG executable '{executable}' was not found on PATH.")
        if timeout_seconds <= 0 or max_output_bytes < 44:
            raise ValueError("TTS timeout and output limit must be positive.")
        self.executable = resolved
        self.timeout_seconds = timeout_seconds
        self.max_output_bytes = max_output_bytes

    def list_voices(self) -> list[dict[str, str | int]]:
        """Return installed voices with stable eSpeak voice IDs and display metadata."""
        try:
            result = subprocess.run(
                [self.executable, "--voices"], capture_output=True,
                timeout=self.timeout_seconds, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("eSpeak NG voice discovery timed out.") from exc
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", errors="replace").strip()[-1000:]
            raise RuntimeError(detail or "eSpeak NG voice discovery failed.")
        voices: list[dict[str, str | int]] = []
        seen: set[str] = set()
        for line in result.stdout.decode("utf-8", errors="replace").splitlines():
            match = self._VOICE_LINE.match(line)
            if match is None:
                continue
            voice_id = match.group("voice_id").replace("\\", "/").rsplit("/", 1)[-1]
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_+.-]{0,63}", voice_id) or voice_id in seen:
                continue
            seen.add(voice_id)
            voices.append({
                "id": voice_id,
                "language": match.group("language"),
                "name": match.group("name").strip(),
                "age_gender": match.group("age_gender"),
                "priority": int(match.group("priority")),
            })
        return voices

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        if request.output_format != SpeechAudioFormat.WAV:
            raise ValueError("The eSpeak NG adapter currently supports WAV output only.")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_+.-]{0,63}", request.voice_id):
            raise ValueError("Voice ID contains unsupported characters.")
        command = [
            self.executable, "--stdout", "--stdin", "-v", request.voice_id,
            "-s", str(round(175 * request.speaking_rate)), "-z",
        ]
        try:
            result = subprocess.run(
                command, input=request.text.encode("utf-8"), capture_output=True,
                timeout=self.timeout_seconds, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("eSpeak NG speech synthesis timed out.") from exc
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", errors="replace").strip()[-1000:]
            raise RuntimeError(detail or "eSpeak NG speech synthesis failed.")
        audio = result.stdout
        if len(audio) > self.max_output_bytes:
            raise RuntimeError("Generated speech exceeds the configured output limit.")
        if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            raise RuntimeError("eSpeak NG returned an invalid WAV audio payload.")
        return normalize_streaming_wav(audio)


class PiperProvider:
    """Local neural WAV speech synthesis backed by a configured Piper voice model."""

    provider_name = "piper"

    def __init__(
        self,
        model_path: str,
        executable: str = "piper",
        *,
        voice_id: str | None = None,
        language: str = "und",
        timeout_seconds: float = 60,
        max_output_bytes: int = 20 * 1024 * 1024,
    ) -> None:
        resolved = shutil.which(executable)
        if resolved is None:
            raise RuntimeError(f"Piper executable '{executable}' was not found on PATH.")
        model = Path(model_path).expanduser()
        if not model.is_file():
            raise RuntimeError(f"Piper voice model '{model_path}' was not found.")
        if timeout_seconds <= 0 or max_output_bytes < 44:
            raise ValueError("TTS timeout and output limit must be positive.")
        resolved_voice_id = voice_id or model.stem
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_+.-]{0,63}", resolved_voice_id):
            raise ValueError("Piper voice ID contains unsupported characters.")
        if not language or len(language) > 32:
            raise ValueError("Piper voice language must contain 1 to 32 characters.")
        self.executable = resolved
        self.model_path = str(model.resolve())
        self.voice_id = resolved_voice_id
        self.language = language
        self.timeout_seconds = timeout_seconds
        self.max_output_bytes = max_output_bytes

    def list_voices(self) -> list[dict[str, str | int]]:
        """Expose the configured model as the one available Piper voice."""
        return [{
            "id": self.voice_id,
            "language": self.language,
            "name": self.voice_id,
            "age_gender": "unknown",
            "priority": 0,
        }]

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        if request.output_format != SpeechAudioFormat.WAV:
            raise ValueError("The Piper adapter currently supports WAV output only.")
        if request.voice_id != self.voice_id:
            raise ValueError(
                f"Piper voice '{request.voice_id}' does not match configured voice "
                f"'{self.voice_id}'."
            )
        # Piper writes WAV to a file; use a private temporary directory rather than
        # accepting a caller-controlled output path or relying on stdout behavior.
        try:
            with tempfile.TemporaryDirectory(prefix="storyrig-piper-") as directory:
                output_path = Path(directory) / "speech.wav"
                command = [
                    self.executable,
                    "--model", self.model_path,
                    "--output_file", str(output_path),
                    "--length_scale", f"{1.0 / request.speaking_rate:.4f}",
                ]
                try:
                    result = subprocess.run(
                        command,
                        input=request.text.encode("utf-8"),
                        capture_output=True,
                        timeout=self.timeout_seconds,
                        check=False,
                    )
                except subprocess.TimeoutExpired as exc:
                    raise RuntimeError("Piper speech synthesis timed out.") from exc
                if result.returncode != 0:
                    detail = result.stderr.decode("utf-8", errors="replace").strip()[-1000:]
                    raise RuntimeError(detail or "Piper speech synthesis failed.")
                if not output_path.is_file():
                    raise RuntimeError("Piper did not create a WAV output file.")
                if output_path.stat().st_size > self.max_output_bytes:
                    raise RuntimeError("Generated speech exceeds the configured output limit.")
                audio = output_path.read_bytes()
        except OSError as exc:
            raise RuntimeError(f"Piper could not access its temporary output: {exc}") from exc
        if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            raise RuntimeError("Piper returned an invalid WAV audio payload.")
        return audio



@lru_cache(maxsize=2)
def _load_kokoro_runtime(model_path: str, voices_path: str):
    """Load each configured Kokoro model once per process."""
    try:
        from kokoro_onnx import Kokoro
    except ImportError as exc:
        raise RuntimeError(
            "Kokoro is not installed. Install StoryRig with the [kokoro] extra."
        ) from exc
    return Kokoro(model_path, voices_path)


class KokoroProvider:
    """Higher-quality local neural speech synthesis backed by Kokoro-82M."""

    provider_name = "kokoro"

    _VOICES = (
        ("af_heart", "Heart", "en-us", "F"),
        ("af_bella", "Bella", "en-us", "F"),
        ("af_nicole", "Nicole", "en-us", "F"),
        ("af_aoede", "Aoede", "en-us", "F"),
        ("af_kore", "Kore", "en-us", "F"),
        ("af_sarah", "Sarah", "en-us", "F"),
        ("af_alloy", "Alloy", "en-us", "F"),
        ("af_nova", "Nova", "en-us", "F"),
        ("af_sky", "Sky", "en-us", "F"),
        ("af_jessica", "Jessica", "en-us", "F"),
        ("af_river", "River", "en-us", "F"),
        ("am_fenrir", "Fenrir", "en-us", "M"),
        ("am_michael", "Michael", "en-us", "M"),
        ("am_puck", "Puck", "en-us", "M"),
        ("am_echo", "Echo", "en-us", "M"),
        ("am_eric", "Eric", "en-us", "M"),
        ("am_liam", "Liam", "en-us", "M"),
        ("am_onyx", "Onyx", "en-us", "M"),
        ("am_santa", "Santa", "en-us", "M"),
        ("am_adam", "Adam", "en-us", "M"),
        ("bf_emma", "Emma", "en-gb", "F"),
        ("bf_isabella", "Isabella", "en-gb", "F"),
        ("bf_alice", "Alice", "en-gb", "F"),
        ("bf_lily", "Lily", "en-gb", "F"),
        ("bm_fable", "Fable", "en-gb", "M"),
        ("bm_george", "George", "en-gb", "M"),
        ("bm_lewis", "Lewis", "en-gb", "M"),
        ("bm_daniel", "Daniel", "en-gb", "M"),
    )

    def __init__(
        self,
        model_path: str,
        voices_path: str,
        *,
        timeout_seconds: float = 90,
        max_output_bytes: int = 20 * 1024 * 1024,
    ) -> None:
        model = Path(model_path).expanduser()
        voices = Path(voices_path).expanduser()
        if not model.is_file():
            raise RuntimeError(f"Kokoro model file '{model_path}' was not found.")
        if not voices.is_file():
            raise RuntimeError(f"Kokoro voices file '{voices_path}' was not found.")
        if timeout_seconds <= 0 or max_output_bytes < 44:
            raise ValueError("TTS timeout and output limit must be positive.")
        self.model_path = str(model.resolve())
        self.voices_path = str(voices.resolve())
        self.timeout_seconds = timeout_seconds
        self.max_output_bytes = max_output_bytes

    def list_voices(self) -> list[dict[str, str | int]]:
        """Return the bundled English voice catalog without loading the model."""
        return [
            {
                "id": voice_id,
                "language": language,
                "name": name,
                "age_gender": gender,
                "priority": priority,
            }
            for priority, (voice_id, name, language, gender) in enumerate(self._VOICES)
        ]

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        if request.output_format != SpeechAudioFormat.WAV:
            raise ValueError("The Kokoro adapter currently supports WAV output only.")
        voice = next((item for item in self._VOICES if item[0] == request.voice_id), None)
        if voice is None:
            raise ValueError(f"Kokoro voice '{request.voice_id}' is not available.")
        try:
            import soundfile as sf
        except ImportError as exc:
            raise RuntimeError(
                "Kokoro audio encoding dependency is missing. Install StoryRig with [kokoro]."
            ) from exc
        try:
            runtime = _load_kokoro_runtime(self.model_path, self.voices_path)
            samples, sample_rate = runtime.create(
                request.text,
                voice=request.voice_id,
                speed=request.speaking_rate,
                lang=voice[2],
            )
            output = io.BytesIO()
            sf.write(output, samples, sample_rate, format="WAV", subtype="PCM_16")
            audio = normalize_streaming_wav(output.getvalue())
            measure_wav_duration(audio)
        except (ValueError, RuntimeError):
            raise
        except Exception as exc:
            raise RuntimeError(f"Kokoro speech synthesis failed: {exc}") from exc
        if len(audio) > self.max_output_bytes:
            raise RuntimeError("Generated speech exceeds the configured output limit.")
        return audio


class MultiVoicePiperProvider:
    """Local Piper adapter that routes stable voice IDs to separately installed models."""

    provider_name = "piper"

    def __init__(
        self,
        voices: dict[str, dict[str, str]],
        executable: str = "piper",
        *,
        timeout_seconds: float = 60,
        max_output_bytes: int = 20 * 1024 * 1024,
    ) -> None:
        if not isinstance(voices, dict) or not voices or len(voices) > 100:
            raise ValueError("Piper voice registry must contain between 1 and 100 voices.")
        self.providers: dict[str, PiperProvider] = {}
        self.display_names: dict[str, str] = {}
        for voice_id, config in voices.items():
            if not isinstance(voice_id, str) or not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_+.-]{0,63}", voice_id
            ):
                raise ValueError("Piper voice registry contains an invalid voice ID.")
            if not isinstance(config, dict) or set(config) - {"model", "language", "name"}:
                raise ValueError(
                    f"Piper voice '{voice_id}' must contain only model, language, and name."
                )
            model_path = config.get("model")
            if not isinstance(model_path, str) or not model_path.strip():
                raise ValueError(f"Piper voice '{voice_id}' requires a model path.")
            language = config.get("language", "und")
            name = config.get("name", voice_id)
            if not isinstance(language, str) or not isinstance(name, str) or not name.strip():
                raise ValueError(f"Piper voice '{voice_id}' has invalid display metadata.")
            self.providers[voice_id] = PiperProvider(
                model_path,
                executable,
                voice_id=voice_id,
                language=language,
                timeout_seconds=timeout_seconds,
                max_output_bytes=max_output_bytes,
            )
            self.display_names[voice_id] = name.strip()

    def list_voices(self) -> list[dict[str, str | int]]:
        """Return every explicitly configured local model in stable registry order."""
        voices = []
        for voice_id, provider in self.providers.items():
            voice = provider.list_voices()[0]
            voice["name"] = self.display_names[voice_id]
            voices.append(voice)
        return voices

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        """Route synthesis to the model assigned to the requested character voice."""
        provider = self.providers.get(request.voice_id)
        if provider is None:
            raise ValueError(f"Piper voice '{request.voice_id}' is not configured.")
        return provider.synthesize(request)


def _piper_voice_registry_from_env() -> dict[str, dict[str, str]]:
    raw = os.environ.get("STORYRIG_PIPER_VOICES", "").strip()
    try:
        voices = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("STORYRIG_PIPER_VOICES must contain a valid JSON object.") from exc
    if not isinstance(voices, dict):
        raise RuntimeError("STORYRIG_PIPER_VOICES must contain a JSON object.")
    return voices


def create_speech_provider_from_env() -> (
    EspeakNGProvider | PiperProvider | MultiVoicePiperProvider | KokoroProvider
):
    """Build the explicitly selected local speech provider."""
    provider = os.environ.get("STORYRIG_TTS_PROVIDER", "espeak-ng").strip().lower()
    if provider == "kokoro":
        model_path = os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
        voices_path = os.environ.get("STORYRIG_KOKORO_VOICES", "").strip()
        if not model_path or not voices_path:
            raise RuntimeError(
                "Set STORYRIG_KOKORO_MODEL and STORYRIG_KOKORO_VOICES to local "
                "Kokoro model and voice files."
            )
        return KokoroProvider(model_path, voices_path)
    if provider == "espeak-ng":
        return EspeakNGProvider(os.environ.get("STORYRIG_ESPEAK_NG_PATH", "espeak-ng"))
    if provider == "piper":
        executable = os.environ.get("STORYRIG_PIPER_PATH", "piper")
        registry = os.environ.get("STORYRIG_PIPER_VOICES", "").strip()
        if registry:
            try:
                return MultiVoicePiperProvider(_piper_voice_registry_from_env(), executable)
            except (TypeError, ValueError) as exc:
                raise RuntimeError(f"Invalid STORYRIG_PIPER_VOICES registry: {exc}") from exc
        model_path = os.environ.get("STORYRIG_PIPER_MODEL", "").strip()
        if not model_path:
            raise RuntimeError(
                "Set STORYRIG_PIPER_VOICES to a JSON voice registry or "
                "STORYRIG_PIPER_MODEL to one downloaded Piper .onnx model."
            )
        return PiperProvider(
            model_path,
            executable,
            voice_id=os.environ.get("STORYRIG_PIPER_VOICE_ID") or None,
            language=os.environ.get("STORYRIG_PIPER_LANGUAGE", "und"),
        )
    raise RuntimeError(
        f"Unsupported STORYRIG_TTS_PROVIDER '{provider}'; supported providers: "
        "espeak-ng, piper, kokoro."
    )
