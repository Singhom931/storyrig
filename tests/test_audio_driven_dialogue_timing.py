from storyrig.api.production_workflows import _retime_dialogue_track_to_audio
from storyrig.core.dialogue import DialogueCue, DialogueSpeaker, DialogueTrack


def test_retime_dialogue_uses_measured_audio_and_preserves_gaps():
    track = DialogueTrack(
        id="dialogue-test",
        duration_seconds=8,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="first",
                speaker_id="hero",
                text="First line",
                start_seconds=0,
                end_seconds=1,
                audio_duration_seconds=2.4,
            ),
            DialogueCue(
                id="second",
                speaker_id="hero",
                text="Second line",
                start_seconds=3,
                end_seconds=4,
                audio_duration_seconds=1.5,
            ),
        ],
    )

    retimed = _retime_dialogue_track_to_audio(track)

    assert retimed.cues[0].start_seconds == 0
    assert retimed.cues[0].end_seconds == 2.4
    assert retimed.cues[1].start_seconds == 3
    assert retimed.cues[1].end_seconds == 4.5
    assert retimed.duration_seconds == 8


def test_retime_dialogue_shifts_colliding_cues_instead_of_overlapping():
    track = DialogueTrack(
        id="dialogue-collision",
        duration_seconds=3,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="first",
                speaker_id="hero",
                text="A longer first line",
                start_seconds=0,
                end_seconds=1,
                audio_duration_seconds=2.2,
            ),
            DialogueCue(
                id="second",
                speaker_id="hero",
                text="A second line",
                start_seconds=1,
                end_seconds=2,
                audio_duration_seconds=1.4,
            ),
        ],
    )

    retimed = _retime_dialogue_track_to_audio(track)

    assert retimed.cues[0].start_seconds == 0
    assert retimed.cues[0].end_seconds == 2.2
    assert retimed.cues[1].start_seconds == 2.2
    assert retimed.cues[1].end_seconds == 3.6
    assert retimed.duration_seconds == 3.6


def test_retime_dialogue_keeps_legacy_cue_windows_without_audio_metadata():
    track = DialogueTrack(
        id="dialogue-legacy",
        duration_seconds=5,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="legacy",
                speaker_id="hero",
                text="Existing cue",
                start_seconds=1,
                end_seconds=2,
            )
        ],
    )

    retimed = _retime_dialogue_track_to_audio(track)

    assert retimed.cues[0].start_seconds == 1
    assert retimed.cues[0].end_seconds == 2
    assert retimed.duration_seconds == 5
