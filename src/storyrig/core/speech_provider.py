from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest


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
        return audio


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


def create_speech_provider_from_env() -> EspeakNGProvider | PiperProvider:
    """Build the explicitly selected local provider without adding a Python TTS dependency."""
    provider = os.environ.get("STORYRIG_TTS_PROVIDER", "espeak-ng").strip().lower()
    if provider == "espeak-ng":
        return EspeakNGProvider(os.environ.get("STORYRIG_ESPEAK_NG_PATH", "espeak-ng"))
    if provider == "piper":
        model_path = os.environ.get("STORYRIG_PIPER_MODEL", "").strip()
        if not model_path:
            raise RuntimeError(
                "STORYRIG_PIPER_MODEL must point to a downloaded Piper .onnx voice model."
            )
        return PiperProvider(
            model_path,
            os.environ.get("STORYRIG_PIPER_PATH", "piper"),
            voice_id=os.environ.get("STORYRIG_PIPER_VOICE_ID") or None,
            language=os.environ.get("STORYRIG_PIPER_LANGUAGE", "und"),
        )
    raise RuntimeError(
        f"Unsupported STORYRIG_TTS_PROVIDER '{provider}'; supported providers: "
        "espeak-ng, piper."
    )
