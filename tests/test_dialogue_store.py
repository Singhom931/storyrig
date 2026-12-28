import pytest

from storyrig.core.dialogue import DialogueCue, DialogueTrack
from storyrig.core.dialogue_store import DialogueTrackStore
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
    DirectorStoreError,
)


def make_track(line="The lantern is fading."):
    return DialogueTrack(
        id="dialogue-main",
        duration_seconds=20,
        cues=[
            DialogueCue(
                id="line-1",
                speaker_id="courier",
                text=line,
                start_seconds=1,
                end_seconds=3,
                voice_id="courier-neutral",
            )
        ],
    )


def make_project(store):
    brief = StoryBrief(
        story_id="dialogue-story",
        title="The Dialogue Story",
        premise="A courier carries a fading lantern through a storm.",
        genre="fantasy",
        tone="hopeful",
        desired_scene_count=1,
        cast_ids=["courier"],
        location_ids=["village"],
    )
    draft = StoryDraft(
        story_id="dialogue-story",
        title="The Dialogue Story",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="A courier receives a lantern.",
                dramatic_purpose="Introduce the mission.",
                duration_seconds=20,
                character_ids=["courier"],
                location_id="village",
            )
        ],
    )
    store.create(brief, draft, actor="creator")


def test_dialogue_store_saves_versions_restores_and_persists(tmp_path):
    database = tmp_path / "director.sqlite3"
    projects = DirectorDraftStore(database)
    make_project(projects)
    store = DialogueTrackStore(database)

    first = store.save(
        "dialogue-story", make_track(), expected_version=0, actor="writer"
    )
    second = store.save(
        "dialogue-story",
        make_track("We must hurry."),
        expected_version=1,
        actor="writer",
    )

    assert first["version"] == 1
    assert second["version"] == 2
    assert DialogueTrackStore(database).get("dialogue-story") == second
    assert [item["version"] for item in store.revisions("dialogue-story")] == [2, 1]

    restored = store.restore(
        "dialogue-story", source_version=1, expected_version=2, actor="editor"
    )
    assert restored["version"] == 3
    assert restored["track"]["cues"][0]["text"] == "The lantern is fading."


def test_dialogue_store_rejects_stale_updates_but_allows_approved_edits(tmp_path):
    database = tmp_path / "director.sqlite3"
    projects = DirectorDraftStore(database)
    make_project(projects)
    store = DialogueTrackStore(database)
    store.save("dialogue-story", make_track(), expected_version=0, actor="writer")

    with pytest.raises(DirectorDraftConflict, match="Stale dialogue version"):
        store.save(
            "dialogue-story", make_track(), expected_version=0, actor="writer"
        )

    projects.approve("dialogue-story", expected_version=1, approved_by="reviewer")
    updated = store.save(
        "dialogue-story",
        make_track("Editable after approval."),
        expected_version=1,
        actor="writer",
    )
    assert updated["version"] == 2
    assert updated["track"]["cues"][0]["text"] == "Editable after approval."
    assert projects.get("dialogue-story").status == "approved"


def test_dialogue_store_reports_missing_projects_and_invalid_actor(tmp_path):
    database = tmp_path / "director.sqlite3"
    DirectorDraftStore(database)
    store = DialogueTrackStore(database)

    with pytest.raises(DirectorDraftNotFound, match="was not found"):
        store.get("missing")

    projects = DirectorDraftStore(database)
    make_project(projects)
    with pytest.raises(DirectorStoreError, match="actor must not be empty"):
        store.save("dialogue-story", make_track(), expected_version=0, actor=" ")
