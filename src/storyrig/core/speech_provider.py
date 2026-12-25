from __future__ import annotations

import re
import shutil
import subprocess

from storyrig.core.dialogue import SpeechAudioFormat, SpeechSynthesisRequest


class EspeakNGProvider:
    """Local WAV speech synthesis and voice discovery backed by eSpeak NG."""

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
            # eSpeak prints a data-subdirectory path for many base voices
            # (for example gmw\\af); the final path component is the CLI voice ID.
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


def create_speech_provider_from_env() -> EspeakNGProvider:
    """Build the optional local provider without adding a Python TTS dependency."""
    import os

    provider = os.environ.get("STORYRIG_TTS_PROVIDER", "espeak-ng").strip().lower()
    if provider != "espeak-ng":
        raise RuntimeError(
            f"Unsupported STORYRIG_TTS_PROVIDER '{provider}'; supported provider: espeak-ng."
        )
    return EspeakNGProvider(os.environ.get("STORYRIG_ESPEAK_NG_PATH", "espeak-ng"))
