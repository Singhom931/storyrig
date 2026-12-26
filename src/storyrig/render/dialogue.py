from __future__ import annotations

import json
import logging
import os
import subprocess
import tempfile
from pathlib import Path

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

_RHUBARB_SHAPES = {
    "A": (0.02, 0.0, 0.45),
    "B": (0.18, 0.0, 0.85),
    "C": (0.48, 0.0, 0.95),
    "D": (0.95, 0.0, 1.0),
    "E": (0.42, 0.65, 0.65),
    "F": (0.28, 1.0, 0.3),
    "G": (0.22, 0.05, 0.75),
    "H": (0.62, 0.0, 0.75),
    "X": (0.0, 0.0, 0.7),
}
_logger = logging.getLogger(__name__)


def _rhubarb_shapes_for_cue(
    cue,
    *,
    duration: float,
) -> list[tuple[float, tuple[float, float, float]]] | None:
    """Run optional local Rhubarb analysis and rebase its mouth cues to the line."""
    executable = os.environ.get("STORYRIG_RHUBARB_PATH")
    if not executable or not cue.audio_file:
        return None
    audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
    audio_path = (audio_root / cue.audio_file).resolve()
    if audio_root not in audio_path.parents or not audio_path.is_file():
        return None

    dialog_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".txt", delete=False
        ) as dialog_file:
            dialog_file.write(cue.text)
            dialog_path = Path(dialog_file.name)
        recognizer = os.environ.get(
            "STORYRIG_RHUBARB_RECOGNIZER", "pocketSphinx"
        )
        if recognizer not in {"pocketSphinx", "phonetic"}:
            raise ValueError("STORYRIG_RHUBARB_RECOGNIZER must be pocketSphinx or phonetic")
        completed = subprocess.run(
            [
                executable,
                "--exportFormat",
                "json",
                "--quiet",
                "--recognizer",
                recognizer,
                "--extendedShapes",
                "GHX",
                "--dialogFile",
                str(dialog_path),
                str(audio_path),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
        result = json.loads(completed.stdout)
        audio_duration = float(result["metadata"]["duration"])
        if audio_duration <= 0:
            return None
        shapes: list[tuple[float, tuple[float, float, float]]] = []
        for item in result["mouthCues"]:
            value = str(item["value"]).upper()
            if value not in _RHUBARB_SHAPES:
                continue
            start = max(0.0, min(float(item["start"]), audio_duration))
            shapes.append((duration * start / audio_duration, _RHUBARB_SHAPES[value]))
        return shapes or None
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        _logger.warning(
            "Rhubarb analysis failed for dialogue cue %s; using text visemes: %s",
            cue.id,
            exc,
        )
        return None
    finally:
        if dialog_path is not None:
            dialog_path.unlink(missing_ok=True)


def compile_dialogue_viseme_clips(
    track: DialogueTrack | None,
    *,
    timeline_duration: float | None = None,
    use_rhubarb: bool = False,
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
        rhubarb_shapes = (
            _rhubarb_shapes_for_cue(cue, duration=duration)
            if use_rhubarb
            else None
        )
        if rhubarb_shapes is None:
            stride = max(1, (len(characters) + 159) // 160)
            characters = characters[::stride]
            shape_frames = []
            for index, character in enumerate(characters):
                if character.isspace() or character in ".,!?;:":
                    values = (0.0, 0.0, 0.7)
                else:
                    values = _VISEME_BY_CHAR.get(character, (0.28, 0.0, 0.72))
                shape_frames.append(
                    (round(duration * index / len(characters), 6), values)
                )
        else:
            shape_frames = rhubarb_shapes

        if not shape_frames or shape_frames[0][0] > 0:
            shape_frames.insert(0, (0.0, (0.0, 0.0, 0.7)))
        shape_frames = sorted(shape_frames, key=lambda item: item[0])
        tracks: list[AnimationTrack] = []
        for channel_index, channel in enumerate(
            ("mouth_open", "mouth_round", "mouth_width")
        ):
            frames: list[MotionKeyframe] = []
            previous_time = -1.0
            for time_seconds, values in shape_frames:
                bounded_time = min(duration, max(0.0, round(time_seconds, 6)))
                if bounded_time <= previous_time:
                    continue
                frames.append(
                    MotionKeyframe(
                        time_seconds=bounded_time,
                        value=values[channel_index],
                    )
                )
                previous_time = bounded_time
            neutral = 0.0 if channel_index < 2 else 0.7
            if duration > previous_time:
                frames.append(MotionKeyframe(time_seconds=duration, value=neutral))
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
