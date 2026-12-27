from storyrig.api.production_workflows import _retime_dialogue_track_to_audio
from storyrig.core.dialogue import DialogueCue, DialogueSpeaker, DialogueTrack
from storyrig.core.director import DirectorSceneDraft


def _scene(scene_id, duration):
    return DirectorSceneDraft(
        scene_id=scene_id,
        title=scene_id,
        summary="A scene for dialogue timing tests.",
        dramatic_purpose="Verify audio-driven scene timing.",
        duration_seconds=duration,
        character_ids=["hero"],
    )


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

    retimed, scenes = _retime_dialogue_track_to_audio(track, [_scene("one", 8)])

    assert retimed.cues[0].start_seconds == 0
    assert retimed.cues[0].end_seconds == 2.4
    assert retimed.cues[1].start_seconds == 3
    assert retimed.cues[1].end_seconds == 4.5
    assert retimed.duration_seconds == 8
    assert scenes[0].duration_seconds == 8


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

    retimed, scenes = _retime_dialogue_track_to_audio(track, [_scene("one", 3)])

    assert retimed.cues[0].start_seconds == 0
    assert retimed.cues[0].end_seconds == 2.2
    assert retimed.cues[1].start_seconds == 2.2
    assert retimed.cues[1].end_seconds == 3.6
    assert retimed.duration_seconds == 4
    assert scenes[0].duration_seconds == 4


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

    retimed, scenes = _retime_dialogue_track_to_audio(track, [_scene("one", 5)])

    assert retimed.cues[0].start_seconds == 1
    assert retimed.cues[0].end_seconds == 2
    assert retimed.duration_seconds == 5
    assert scenes[0].duration_seconds == 5



def test_retime_dialogue_preserves_track_tail_without_counting_it_twice():
    track = DialogueTrack(
        id="dialogue-final-tail",
        duration_seconds=40,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="final-tail-line",
                speaker_id="hero",
                text="A line in the existing track tail",
                start_seconds=35,
                end_seconds=38,
                audio_duration_seconds=3,
            )
        ],
    )

    retimed, scenes = _retime_dialogue_track_to_audio(
        track,
        [_scene("opening", 10), _scene("middle", 8), _scene("final", 12)],
    )

    assert [scene.duration_seconds for scene in scenes] == [10, 8, 22]
    assert retimed.cues[0].start_seconds == 35
    assert retimed.cues[0].end_seconds == 38
    assert retimed.duration_seconds == 40


def test_retime_dialogue_extends_owning_scene_and_shifts_later_scene():
    track = DialogueTrack(
        id="dialogue-scenes",
        duration_seconds=8,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="first-scene-line",
                speaker_id="hero",
                text="A line that overruns the first scene",
                start_seconds=1,
                end_seconds=2,
                audio_duration_seconds=6.2,
            ),
            DialogueCue(
                id="second-scene-line",
                speaker_id="hero",
                text="A line in the second scene",
                start_seconds=5,
                end_seconds=6,
                audio_duration_seconds=1.5,
            ),
        ],
    )

    retimed, scenes = _retime_dialogue_track_to_audio(
        track, [_scene("first", 4), _scene("second", 4)]
    )

    assert [scene.duration_seconds for scene in scenes] == [8, 4]
    first, second = retimed.cues
    assert first.id == "first-scene-line"
    assert first.start_seconds == 1
    assert first.end_seconds == 7.2
    assert second.id == "second-scene-line"
    assert second.start_seconds == 9
    assert second.end_seconds == 10.5
    assert retimed.duration_seconds == 12
