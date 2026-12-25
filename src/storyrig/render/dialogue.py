from __future__ import annotations

from storyrig.core.dialogue import DialogueTrack
from storyrig.render.scene_svg import AudioTrack


def compile_dialogue_audio_tracks(
    track: DialogueTrack | None,
    *,
    volume: float = 1.0,
) -> list[AudioTrack]:
    """Compile generated dialogue files into story-relative production audio tracks.

    Cues without an audio_file remain authored text and are intentionally skipped;
    this keeps dialogue drafting usable before speech synthesis is configured.
    """
    if track is None:
        return []
    cues = sorted(
        (cue for cue in track.cues if cue.audio_file is not None),
        key=lambda cue: (cue.start_seconds, cue.id),
    )
    if len(cues) > 16:
        raise ValueError(
            "Production exports support at most 16 dialogue audio cues."
        )
    return [
        AudioTrack(
            file=cue.audio_file,
            start_seconds=cue.start_seconds,
            volume=volume,
            role="dialogue",
        )
        for cue in cues
    ]
