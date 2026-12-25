from __future__ import annotations

import re
import shutil
import subprocess

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest


class EspeakNGProvider:
    """Local WAV speech synthesis adapter backed by the eSpeak NG CLI."""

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


def create_speech_provider_from_env() -> EspeakNGProvider:
    """Build the optional local provider without adding a Python TTS dependency."""
    import os

    provider = os.environ.get("STORYRIG_TTS_PROVIDER", "espeak-ng").strip().lower()
    if provider != "espeak-ng":
        raise RuntimeError(
            f"Unsupported STORYRIG_TTS_PROVIDER '{provider}'; supported provider: espeak-ng."
        )
    return EspeakNGProvider(os.environ.get("STORYRIG_ESPEAK_NG_PATH", "espeak-ng"))
