from __future__ import annotations

from pathlib import PurePosixPath
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from storyrig.core.compat import StringEnum


class SpeechAudioFormat(StringEnum):
    WAV = "wav"
    MP3 = "mp3"
    OGG = "ogg"
    OPUS = "opus"
    AAC = "aac"


class DialogueCue(BaseModel):
    """One timed spoken line, independent of any particular TTS vendor."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    speaker_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    text: str = Field(min_length=1, max_length=5000)
    start_seconds: float = Field(ge=0, le=86_400)
    end_seconds: float = Field(gt=0, le=86_400)
    voice_id: str | None = Field(default=None, min_length=1, max_length=128)
    speaking_rate: float | None = Field(default=None, ge=0.5, le=2.0)
    audio_file: str | None = Field(default=None, min_length=1, max_length=240)
    audio_duration_seconds: float | None = Field(default=None, gt=0, le=86_400)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Dialogue text must not be blank.")
        return value

    @field_validator("audio_file")
    @classmethod
    def validate_audio_file(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if "\\" in value or "\x00" in value or ":" in value:
            raise ValueError("Dialogue audio file must use a relative POSIX path.")
        path = PurePosixPath(value)
        allowed = {".aac", ".mp3", ".ogg", ".opus", ".wav"}
        if (
            path.is_absolute()
            or any(part in {"", ".", ".."} for part in path.parts)
            or path.suffix.lower() not in allowed
        ):
            raise ValueError("Dialogue audio file must be a safe supported relative path.")
        return value

    @model_validator(mode="after")
    def validate_timing(self) -> DialogueCue:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Dialogue cue end_seconds must be after start_seconds.")
        return self


class DialogueSpeaker(BaseModel):
    """Persistent default voice settings for one dialogue speaker."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str | None = Field(default=None, min_length=1, max_length=80)
    voice_id: str | None = Field(default=None, min_length=1, max_length=128)
    speaking_rate: float = Field(default=1.0, ge=0.5, le=2.0)


class DialogueTrack(BaseModel):
    """Bounded dialogue timeline for one story or scene."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    duration_seconds: float = Field(gt=0, le=3600)
    cues: list[DialogueCue] = Field(default_factory=list, max_length=500)
    speakers: list[DialogueSpeaker] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def validate_cues(self) -> DialogueTrack:
        cue_ids = [cue.id for cue in self.cues]
        if len(cue_ids) != len(set(cue_ids)):
            raise ValueError("Dialogue cue IDs must be unique.")
        speaker_ids = [speaker.id for speaker in self.speakers]
        if len(speaker_ids) != len(set(speaker_ids)):
            raise ValueError("Dialogue speaker IDs must be unique.")
        if any(cue.end_seconds > self.duration_seconds for cue in self.cues):
            raise ValueError("Dialogue cue exceeds dialogue track duration.")
        return self


class SpeechSynthesisRequest(BaseModel):
    """Provider-neutral input to a text-to-speech adapter."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=5000)
    voice_id: str = Field(min_length=1, max_length=128)
    output_format: SpeechAudioFormat = SpeechAudioFormat.WAV
    speaking_rate: float = Field(default=1.0, ge=0.5, le=2.0)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Speech synthesis text must not be blank.")
        return value


class SpeechSynthesisProvider(Protocol):
    """Adapter contract for local or hosted TTS engines; implementations own credentials."""

    def synthesize(self, request: SpeechSynthesisRequest) -> bytes:
        """Return encoded audio bytes in request.output_format."""
        ...
