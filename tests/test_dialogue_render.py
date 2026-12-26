from __future__ import annotations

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


def test_compile_dialogue_audio_tracks_enforces_production_mixer_limit():
    track = DialogueTrack(
        id="dialogue",
        duration_seconds=30,
        cues=[
            make_cue(f"line-{index}", index, f"dialogue/{index}.wav")
            for index in range(17)
        ],
    )

    with pytest.raises(ValueError, match="at most 16 dialogue audio cues"):
        compile_dialogue_audio_tracks(track)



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
