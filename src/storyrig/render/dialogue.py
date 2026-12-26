from __future__ import annotations

from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
from storyrig.animation.timeline import TimelineClip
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


_VISEME_BY_CHAR = {
    **{character: (0.95, 0.0, 0.95) for character in "aAáÁàÀäÄ"},
    **{character: (0.48, 0.0, 0.95) for character in "eEiIyY"},
    **{character: (0.58, 0.9, 0.55) for character in "oO"},
    **{character: (0.38, 0.95, 0.45) for character in "uUwW"},
    **{character: (0.0, 0.0, 0.45) for character in "mMbBpP"},
    **{character: (0.2, 0.0, 0.6) for character in "fFvV"},
}


def compile_dialogue_viseme_clips(
    track: DialogueTrack | None,
    *,
    timeline_duration: float | None = None,
) -> list[TimelineClip]:
    """Create deterministic text-informed mouth-shape animation for dialogue.

    This lightweight grapheme heuristic is a useful first-pass 2D lip-sync track;
    it does not claim phoneme-level alignment with the synthesized waveform.
    """
    if track is None:
        return []
    clips: list[TimelineClip] = []
    for cue in sorted(track.cues, key=lambda item: (item.start_seconds, item.id)):
        cue_end = (
            min(cue.end_seconds, timeline_duration)
            if timeline_duration is not None
            else cue.end_seconds
        )
        if cue.start_seconds >= cue_end:
            continue
        duration = cue_end - cue.start_seconds
        characters = list(cue.text.strip())
        if not characters:
            continue
        stride = max(1, (len(characters) + 159) // 160)
        characters = characters[::stride]
        tracks: list[AnimationTrack] = []
        for channel_index, channel in enumerate(
            ("mouth_open", "mouth_round", "mouth_width")
        ):
            neutral = 0.0 if channel_index < 2 else 0.7
            frames: list[MotionKeyframe] = []
            previous_time = -1.0
            for index, character in enumerate(characters):
                time_seconds = round(duration * index / len(characters), 6)
                if time_seconds <= previous_time:
                    continue
                if character.isspace() or character in ".,!?;:":
                    values = (0.0, 0.0, 0.7)
                else:
                    values = _VISEME_BY_CHAR.get(character, (0.28, 0.0, 0.72))
                frames.append(
                    MotionKeyframe(
                        time_seconds=time_seconds,
                        value=values[channel_index],
                    )
                )
                previous_time = time_seconds
            if duration > previous_time:
                frames.append(
                    MotionKeyframe(time_seconds=duration, value=neutral)
                )
            tracks.append(
                AnimationTrack(
                    channel=f"actor.{cue.speaker_id}.face.{channel}",
                    keyframes=frames,
                )
            )
        clip_id = f"viseme_{cue.id}"
        clips.append(
            TimelineClip(
                id=clip_id,
                clip=MotionClip(
                    id=clip_id,
                    duration_seconds=duration,
                    tracks=tracks,
                ),
                start_seconds=cue.start_seconds,
            )
        )
    return clips
