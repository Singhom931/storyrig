from __future__ import annotations

from collections.abc import Sequence

from storyrig.render.scene_svg import AudioTrack


def _source_trim_filter(track: AudioTrack) -> str:
    """Return a non-destructive source-time trim stage when bounds are authored."""
    if track.source_start_seconds == 0 and track.source_end_seconds is None:
        return ""
    bounds = f"start={track.source_start_seconds:.4f}"
    if track.source_end_seconds is not None:
        bounds += f":end={track.source_end_seconds:.4f}"
    return f"atrim={bounds},asetpts=PTS-STARTPTS,"


def _volume_filter(track: AudioTrack) -> str:
    """Return a bounded FFmpeg volume filter, including linear automation."""
    if not track.volume_automation:
        return f"volume={track.volume:.4f}"
    frames = track.volume_automation
    track_time = "t" if track.start_seconds == 0 else f"(t-{track.start_seconds:.4f})"
    expression = f"{frames[-1].value:.4f}"
    for left, right in reversed(list(zip(frames, frames[1:], strict=False))):
        start = left.time_seconds
        end = right.time_seconds
        delta = right.value - left.value
        segment = (
            f"{left.value:.4f}+({delta:.4f})*({track_time}-{start:.4f})/"
            f"{end - start:.4f}"
        )
        expression = f"if(lt({track_time}\\,{end:.4f})\\,{segment}\\,{expression})"
    first = frames[0]
    expression = (
        f"if(lt({track_time}\\,{first.time_seconds:.4f})"
        f"\\,{first.value:.4f}\\,{expression})"
    )
    return f"volume='{track.volume:.4f}*({expression})':eval=frame"


def build_audio_filter_graph(
    tracks: Sequence[AudioTrack], *, first_input_index: int = 1
) -> str:
    """Build an FFmpeg mix graph, optionally ducking music under dialogue."""
    if not tracks:
        raise ValueError("At least one audio track is required.")

    has_ducking = any(track.role == "music" and track.ducking for track in tracks)
    has_dialogue = any(track.role == "dialogue" for track in tracks)
    if not (has_ducking and has_dialogue):
        filters: list[str] = []
        labels: list[str] = []
        for index, track in enumerate(tracks, start=first_input_index):
            label = f"a{index - first_input_index}"
            delay_ms = round(track.start_seconds * 1000)
            filters.append(
                f"[{index}:a]{_source_trim_filter(track)}"
                f"adelay={delay_ms}:all=1,{_volume_filter(track)}[{label}]"
            )
            labels.append(f"[{label}]")
        filters.append(
            f"{''.join(labels)}amix=inputs={len(tracks)}:"
            "duration=longest:dropout_transition=0[aout]"
        )
        return ";".join(filters)

    filters = []
    dialogue_keys: list[str] = []
    final_labels: list[str] = []
    music_outputs: dict[int, str] = {}
    for offset, track in enumerate(tracks):
        input_index = first_input_index + offset
        base_label = f"track{offset}"
        delay_ms = round(track.start_seconds * 1000)
        filters.append(
            f"[{input_index}:a]{_source_trim_filter(track)}"
            f"adelay={delay_ms}:all=1,{_volume_filter(track)}[{base_label}]"
        )
        if track.role == "dialogue":
            final_label = f"dialogue{offset}"
            key_label = f"key{offset}"
            filters.append(f"[{base_label}]asplit=2[{final_label}][{key_label}]")
            dialogue_keys.append(f"[{key_label}]")
            final_labels.append(f"[{final_label}]")
        elif track.role == "music" and track.ducking is not None:
            music_outputs[offset] = base_label
        else:
            final_labels.append(f"[{base_label}]")

    filters.append(
        f"{''.join(dialogue_keys)}amix=inputs={len(dialogue_keys)}:"
        "duration=longest:dropout_transition=0[sidechain]"
    )
    ducked_offsets = list(music_outputs)
    if len(ducked_offsets) > 1:
        sidechain_labels = [f"[sidechain{index}]" for index in range(len(ducked_offsets))]
        filters.append(
            f"[sidechain]asplit={len(ducked_offsets)}{''.join(sidechain_labels)}"
        )
    else:
        sidechain_labels = ["[sidechain]"]
    for sidechain_index, (offset, base_label) in enumerate(music_outputs.items()):
        settings = tracks[offset].ducking
        assert settings is not None
        output_label = f"ducked{offset}"
        sidechain_label = sidechain_labels[sidechain_index]
        filters.append(
            f"[{base_label}]{sidechain_label}sidechaincompress="
            f"threshold={settings.threshold:.4f}:"
            f"ratio={settings.ratio:.2f}:"
            f"attack={settings.attack_ms:.1f}:"
            f"release={settings.release_ms:.1f}[{output_label}]"
        )
        final_labels.append(f"[{output_label}]")

    filters.append(
        f"{''.join(final_labels)}amix=inputs={len(final_labels)}:"
        "duration=longest:dropout_transition=0[aout]"
    )
    return ";".join(filters)
