from __future__ import annotations

import json

import pytest

from storyrig.core.dialogue import DialogueCue, DialogueTrack
from storyrig.render.dialogue import compile_dialogue_audio_tracks


def make_cue(cue_id: str, start: float, audio_file: str | None) -> DialogueCue:
    return DialogueCue(
        id=cue_id,
        speaker_id="narrator",
        text=f"Line {cue_id}",
        start_seconds=start,
        end_seconds=start + 1,
        audio_file=audio_file,
    )


def test_compile_dialogue_audio_tracks_uses_story_offsets_and_stable_order():
    track = DialogueTrack(
        id="dialogue",
        duration_seconds=10,
        cues=[
            make_cue("later", 4, "dialogue/later.wav"),
            make_cue("text-only", 2, None),
            make_cue("earlier", 1, "dialogue/earlier.wav"),
        ],
    )

    compiled = compile_dialogue_audio_tracks(track, volume=0.8)

    assert [item.file for item in compiled] == [
        "dialogue/earlier.wav",
        "dialogue/later.wav",
    ]
    assert [item.start_seconds for item in compiled] == [1, 4]
    assert [item.volume for item in compiled] == [0.8, 0.8]


def test_compile_dialogue_audio_tracks_accepts_no_saved_track():
    assert compile_dialogue_audio_tracks(None) == []


def test_compile_dialogue_audio_tracks_accepts_more_than_sixteen_cues():
    track = DialogueTrack(
        id="dialogue",
        duration_seconds=30,
        cues=[
            make_cue(f"line-{index}", index, f"dialogue/{index}.wav")
            for index in range(17)
        ],
    )

    compiled = compile_dialogue_audio_tracks(track)
    assert len(compiled) == 17
    assert compiled[-1].file == "dialogue/16.wav"



def test_compile_dialogue_viseme_clips_builds_actor_scoped_mouth_tracks():
    from storyrig.render.dialogue import compile_dialogue_viseme_clips

    cue = make_cue("greeting", 2, None).model_copy(
        update={"speaker_id": "hero", "text": "AOU", "end_seconds": 4}
    )
    track = DialogueTrack(id="dialogue", duration_seconds=8, cues=[cue])
    clips = compile_dialogue_viseme_clips(track)

    assert len(clips) == 1
    assert clips[0].start_seconds == 2
    assert clips[0].clip.duration_seconds == 2
    channels = {item.channel: item.keyframes for item in clips[0].clip.tracks}
    assert set(channels) == {
        "actor.hero.face.mouth_open",
        "actor.hero.face.mouth_round",
        "actor.hero.face.mouth_width",
    }
    assert max(frame.value for frame in channels["actor.hero.face.mouth_open"]) > 0.8
    assert max(frame.value for frame in channels["actor.hero.face.mouth_round"]) > 0.8


def test_compile_dialogue_viseme_clips_handles_missing_track_and_silence():
    from storyrig.render.dialogue import compile_dialogue_viseme_clips

    assert compile_dialogue_viseme_clips(None) == []
    cue = make_cue("pause", 1, None).model_copy(
        update={"text": "   ", "end_seconds": 2}
    )
    track = DialogueTrack(id="dialogue", duration_seconds=3, cues=[cue])
    assert compile_dialogue_viseme_clips(track) == []



def test_compile_dialogue_viseme_clips_clamps_to_timeline_duration():
    from storyrig.render.dialogue import compile_dialogue_viseme_clips

    cue = make_cue("ending", 6, None).model_copy(
        update={"speaker_id": "hero", "text": "Go", "end_seconds": 8}
    )
    track = DialogueTrack(id="dialogue", duration_seconds=8, cues=[cue])

    clips = compile_dialogue_viseme_clips(track, timeline_duration=7)

    assert len(clips) == 1
    assert clips[0].start_seconds == 6
    assert clips[0].clip.duration_seconds == 1
    assert compile_dialogue_viseme_clips(track, timeline_duration=6) == []



def test_compile_dialogue_visemes_uses_local_rhubarb_timestamps(
    tmp_path, monkeypatch
):
    import subprocess

    from storyrig.render.dialogue import compile_dialogue_viseme_clips

    audio_root = tmp_path / "audio"
    audio_file = audio_root / "dialogue" / "line.wav"
    audio_file.parent.mkdir(parents=True)
    audio_file.write_bytes(b"fake wav")
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    monkeypatch.setenv("STORYRIG_RHUBARB_PATH", "rhubarb")
    calls = []

    output = {
        "metadata": {"duration": 1.0},
        "mouthCues": [
            {"start": 0.0, "end": 0.1, "value": "X"},
            {"start": 0.1, "end": 0.4, "value": "D"},
            {"start": 0.4, "end": 0.8, "value": "F"},
            {"start": 0.8, "end": 1.0, "value": "X"},
        ],
    }

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(
            command, 0, stdout=json.dumps(output), stderr=""
        )

    monkeypatch.setattr("storyrig.render.dialogue.subprocess.run", fake_run)
    cue = make_cue("rhubarb-line", 2, "dialogue/line.wav").model_copy(
        update={"speaker_id": "hero", "text": "Say hello", "end_seconds": 4}
    )
    track = DialogueTrack(id="dialogue", duration_seconds=8, cues=[cue])

    clips = compile_dialogue_viseme_clips(track, use_rhubarb=True)

    assert len(clips) == 1
    assert calls[0][0][0] == "rhubarb"
    assert "--exportFormat" in calls[0][0]
    assert "--recognizer" in calls[0][0]
    assert "pocketSphinx" in calls[0][0]
    assert "--dialogFile" in calls[0][0]
    assert calls[0][0][-1] == str(audio_file.resolve())
    channels = {
        item.channel: item.keyframes for item in clips[0].clip.tracks
    }
    open_frames = channels["actor.hero.face.mouth_open"]
    round_frames = channels["actor.hero.face.mouth_round"]
    assert [(frame.time_seconds, frame.value) for frame in open_frames] == [
        (0, 0.0),
        (0.2, 0.95),
        (0.8, 0.28),
        (1.6, 0.0),
        (2, 0.0),
    ]
    assert any(
        frame.time_seconds == 0.8 and frame.value == 1.0
        for frame in round_frames
    )



def test_compile_dialogue_viseme_clips_keeps_rounded_keyframes_within_duration():
    from storyrig.render.dialogue import compile_dialogue_viseme_clips

    # 0.011 - 0.001 is represented as 0.009999999999999998 by
    # binary floating point. Rounding that duration to six decimals would
    # produce a keyframe just beyond MotionClip.duration_seconds.
    cue = make_cue("fractional", 0.001, None).model_copy(
        update={"speaker_id": "hero", "text": "A", "end_seconds": 0.011}
    )
    track = DialogueTrack(id="dialogue", duration_seconds=1, cues=[cue])

    clips = compile_dialogue_viseme_clips(track)

    assert len(clips) == 1
    duration = clips[0].clip.duration_seconds
    assert duration == cue.end_seconds - cue.start_seconds
    assert all(
        frame.time_seconds <= duration
        for animation_track in clips[0].clip.tracks
        for frame in animation_track.keyframes
    )



def test_motion_clip_snaps_tiny_keyframe_overflow_to_duration():
    from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe

    duration = 0.009999999999999998
    clip = MotionClip(
        id="fractional-boundary",
        duration_seconds=duration,
        tracks=[
            AnimationTrack(
                channel="mouth_open",
                keyframes=[
                    MotionKeyframe(time_seconds=0, value=0),
                    MotionKeyframe(time_seconds=0.01, value=1),
                ],
            )
        ],
    )

    assert clip.tracks[0].keyframes[-1].time_seconds == duration


def test_motion_clip_rejects_keyframes_materially_beyond_duration():
    from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe

    with pytest.raises(ValueError, match="Track keyframes cannot exceed clip duration"):
        MotionClip(
            id="invalid-duration",
            duration_seconds=1.0,
            tracks=[
                AnimationTrack(
                    channel="mouth_open",
                    keyframes=[
                        MotionKeyframe(time_seconds=0, value=0),
                        MotionKeyframe(time_seconds=1.001, value=1),
                    ],
                )
            ],
        )


def test_scene_caption_cue_is_timed_and_escaped_in_svg():
    from storyrig.render.scene_svg import CaptionCue, ScenePreviewRequest, render_scene_svg

    request = ScenePreviewRequest(
        id="caption-scene",
        title="Caption test",
        captions=[
            CaptionCue(
                start_seconds=1, end_seconds=2, speaker="Mara",
                text="Watch out <now>!",
            )
        ],
    )
    before = render_scene_svg(request, time_seconds=0.9)
    active = render_scene_svg(request, time_seconds=1.5)
    after = render_scene_svg(request, time_seconds=2.0)
    assert 'data-caption="true"' not in before
    assert 'data-caption="true"' in active
    assert "Mara: Watch out &lt;now&gt;!" in active
    assert 'data-caption="true"' not in after
