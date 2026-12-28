from __future__ import annotations

import io
import json
import math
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


def configured_kokoro_voice_ids() -> list[str]:
    """Read the voice names from a local Kokoro NPZ voice pack without loading the model."""
    voices_path = os.environ.get("STORYRIG_KOKORO_VOICES", "").strip()
    if not voices_path:
        raise RuntimeError("STORYRIG_KOKORO_VOICES is required for Kokoro voice assignment.")
    try:
        import numpy as np

        with np.load(Path(voices_path).expanduser(), allow_pickle=False) as voice_pack:
            names = list(getattr(voice_pack, "files", []))
    except Exception as exc:
        raise RuntimeError(f"Could not read Kokoro voice pack '{voices_path}': {exc}") from exc
    voice_ids = sorted({
        name for name in names
        if isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name)
    })
    if not voice_ids:
        raise RuntimeError("Kokoro voice pack contains no usable voice IDs.")
    return voice_ids


@lru_cache(maxsize=2)
def _load_kokoro_engine(
    model_path: str,
    voices_path: str,
    model_mtime_ns: int,
    voices_mtime_ns: int,
):
    """Reuse the loaded ONNX session across voice auditions and cue synthesis."""
    try:
        import onnxruntime
        from kokoro_onnx import Kokoro
    except ImportError as exc:
        raise RuntimeError(
            "Kokoro support requires the optional dependency; install StoryRig with "
            "the [kokoro] or [kokoro-gpu] extra."
        ) from exc
    # ONNX Runtime can preload CUDA/cuDNN DLLs from installed Python packages
    # (including PyTorch wheels) before constructing its inference session.
    preload_dlls = getattr(onnxruntime, "preload_dlls", None)
    if callable(preload_dlls):
        try:
            preload_dlls()
        except Exception:
            # Provider discovery below remains authoritative; CPU fallback is
            # reported in the voice catalog if CUDA cannot be initialized.
            pass
    try:
        return Kokoro(model_path, voices_path)
    except Exception as exc:
        raise RuntimeError(f"Kokoro could not load its model and voices: {exc}") from exc


class KokoroONNXProvider:
    """Natural multi-voice WAV synthesis backed by the Kokoro ONNX runtime."""

    provider_name = "kokoro-onnx"

    _LANGUAGES = {
        "a": "en-us",
        "b": "en-gb",
        "e": "es",
        "f": "fr-fr",
        "h": "hi",
        "i": "it",
        "j": "ja",
        "p": "pt-br",
        "z": "zh",
    }

    def __init__(
        self,
        model_path: str,
        voices_path: str,
        *,
        language: str = "en-us",
        max_output_bytes: int = 20 * 1024 * 1024,
    ) -> None:
        model = Path(model_path).expanduser()
        voices = Path(voices_path).expanduser()
        if not model.is_file():
            raise RuntimeError(f"Kokoro ONNX model '{model_path}' was not found.")
        if not voices.is_file():
            raise RuntimeError(f"Kokoro voices file '{voices_path}' was not found.")
        if not language or len(language) > 32 or max_output_bytes < 44:
            raise ValueError("Kokoro language and output limit are invalid.")
        self.engine = _load_kokoro_engine(
            str(model.resolve()),
            str(voices.resolve()),
            model.stat().st_mtime_ns,
            voices.stat().st_mtime_ns,
        )
        self.model_path = str(model.resolve())
        self.voices_path = str(voices.resolve())
        self.default_language = language
        self.max_output_bytes = max_output_bytes
        session = getattr(self.engine, "sess", None)
        get_providers = getattr(session, "get_providers", None)
        self.execution_providers = (
            list(get_providers()) if callable(get_providers) else []
        )
        self._voice_ids = self._read_voice_ids()

    def runtime_info(self) -> dict[str, object]:
        """Report the ONNX providers configured for this Kokoro model session."""
        gpu_providers = [
            provider
            for provider in self.execution_providers
            if provider not in {"CPUExecutionProvider", "AzureExecutionProvider"}
        ]
        return {
            "execution_providers": list(self.execution_providers),
            "gpu_execution_enabled": bool(gpu_providers),
            "gpu_providers": gpu_providers,
            "device": "gpu" if gpu_providers else "cpu",
        }

    def _read_voice_ids(self) -> list[str]:
        voice_data = getattr(self.engine, "voices", None)
        names = getattr(voice_data, "files", None)
        if names is None and isinstance(voice_data, dict):
            names = list(voice_data)
        if not isinstance(names, (list, tuple)):
            raise RuntimeError("Kokoro voice file did not expose a readable voice catalog.")
        voice_ids = sorted({
            name for name in names
            if isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name)
        })
        if not voice_ids:
            raise RuntimeError("Kokoro voice file contains no usable voices.")
        return voice_ids

    def _language_for_voice(self, voice_id: str) -> str:
        return self._LANGUAGES.get(voice_id[:1].lower(), self.default_language)

    def list_voices(self) -> list[dict[str, str | int]]:
        """Return the voice IDs actually present in the configured Kokoro voice file."""
        result: list[dict[str, str | int]] = []
        for voice_id in self._voice_ids:
            prefix = voice_id[:2].lower()
            age_gender = (
                "adult/female" if prefix.endswith("f")
                else "adult/male" if prefix.endswith("m")
                else "unknown"
            )
            result.append({
                "id": voice_id,
                "language": self._language_for_voice(voice_id),
                "name": voice_id.replace("_", " "),
                "age_gender": age_gender,
                "priority": 0,
            })
        return result

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        if request.output_format != SpeechAudioFormat.WAV:
            raise ValueError("The Kokoro ONNX adapter currently supports WAV output only.")
        if request.voice_id not in self._voice_ids:
            available = ", ".join(self._voice_ids[:20])
            suffix = " …" if len(self._voice_ids) > 20 else ""
            raise ValueError(
                f"Kokoro voice '{request.voice_id}' is not installed. "
                f"Available voice IDs: {available}{suffix}. "
                "Choose an ID from GET /api/v1/dialogue/voices; "
                "language codes such as 'en' or 'en-us' are not voice IDs."
            )
        try:
            samples, sample_rate = self.engine.create(
                request.text,
                voice=request.voice_id,
                speed=request.speaking_rate,
                lang=self._language_for_voice(request.voice_id),
            )
        except Exception as exc:
            raise RuntimeError(f"Kokoro speech synthesis failed: {exc}") from exc
        if hasattr(samples, "ravel"):
            samples = samples.ravel()
        try:
            sample_rate = int(sample_rate)
            if sample_rate < 8000 or sample_rate > 192000:
                raise ValueError("Kokoro returned an unsupported sample rate.")
            pcm = bytearray()
            for sample in samples:
                value = float(sample)
                if not math.isfinite(value):
                    raise ValueError("Kokoro returned non-finite audio samples.")
                clipped = max(-1.0, min(1.0, value))
                pcm.extend(round(clipped * 32767).to_bytes(2, byteorder="little", signed=True))
        except (TypeError, ValueError, OverflowError) as exc:
            raise RuntimeError(f"Kokoro returned invalid audio samples: {exc}") from exc
        if not pcm:
            raise RuntimeError("Kokoro returned an empty audio payload.")
        output = io.BytesIO()
        with wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(bytes(pcm))
        audio = output.getvalue()
        if len(audio) > self.max_output_bytes:
            raise RuntimeError("Generated speech exceeds the configured output limit.")
        return audio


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
    EspeakNGProvider | PiperProvider | MultiVoicePiperProvider | KokoroONNXProvider
):
    """Build the explicitly selected local provider without adding a Python TTS dependency."""
    provider = os.environ.get("STORYRIG_TTS_PROVIDER", "auto").strip().lower()
    if provider == "auto":
        if (
            os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
            or os.environ.get("STORYRIG_KOKORO_VOICES", "").strip()
        ):
            provider = "kokoro-onnx"
        elif (
            os.environ.get("STORYRIG_PIPER_VOICES", "").strip()
            or os.environ.get("STORYRIG_PIPER_MODEL", "").strip()
        ):
            provider = "piper"
        else:
            provider = "espeak-ng"
    if provider in {"kokoro", "kokoro-onnx"}:
        model_path = os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
        voices_path = os.environ.get("STORYRIG_KOKORO_VOICES", "").strip()
        if not model_path or not voices_path:
            raise RuntimeError(
                "Set STORYRIG_KOKORO_MODEL and STORYRIG_KOKORO_VOICES to the local "
                "Kokoro ONNX model and voices-v1.0.bin files."
            )
        return KokoroONNXProvider(
            model_path,
            voices_path,
            language=os.environ.get("STORYRIG_KOKORO_LANGUAGE", "en-us"),
        )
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
        "espeak-ng, piper, kokoro-onnx."
    )
