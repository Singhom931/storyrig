import pytest

from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
)


def make_brief(story_id="lantern", *, title="The Lantern"):
    return StoryBrief(
        story_id=story_id,
        title=title,
        premise="A courier carries a fading lantern across a stormy valley.",
        genre="fantasy",
        tone="hopeful",
        desired_scene_count=1,
        cast_ids=["courier"],
        location_ids=["village"],
    )


def make_draft(story_id="lantern", *, title="The Lantern"):
    return StoryDraft(
        story_id=story_id,
        title=title,
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The Departure",
                summary="A courier accepts a lantern before the storm.",
                dramatic_purpose="Introduce the mission.",
                duration_seconds=60,
                character_ids=["courier"],
                location_id="village",
            )
        ],
    )


def test_store_persists_draft_across_store_instances(tmp_path):
    database = tmp_path / "director.sqlite3"
    first = DirectorDraftStore(database)
    created = first.create(make_brief(), make_draft(), actor="editor")

    second = DirectorDraftStore(database)
    restored = second.get("lantern")

    assert created.version == 1
    assert restored.draft["title"] == "The Lantern"
    assert restored.status == "pending_approval"
    assert restored.draft["approval_status"] == "pending_approval"


def test_store_records_create_update_and_approval_events(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft(), actor="creator")
    updated = store.update(
        "lantern",
        make_brief(),
        make_draft(title="The Lantern - Revised"),
        expected_version=1,
        actor="editor",
    )
    approved = store.approve(
        "lantern", expected_version=2, approved_by="reviewer"
    )

    assert updated.version == 2
    assert approved.version == 3
    assert approved.status == "approved"
    assert approved.approved_by == "reviewer"
    assert approved.draft["approval_status"] == "approved"
    assert [event["event_type"] for event in store.events("lantern")] == [
        "created",
        "updated",
        "approved",
    ]
    assert [event["version"] for event in store.events("lantern")] == [1, 2, 3]


def test_store_rejects_stale_revision_without_overwriting_newer_data(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.update(
        "lantern",
        make_brief(),
        make_draft(title="Revision two"),
        expected_version=1,
        actor="editor",
    )

    with pytest.raises(DirectorDraftConflict, match="Stale draft version"):
        store.update(
            "lantern",
            make_brief(),
            make_draft(title="Stale overwrite"),
            expected_version=1,
            actor="editor",
        )

    assert store.get("lantern").draft["title"] == "Revision two"
    assert len(store.events("lantern")) == 2


def test_store_allows_updates_after_approval_and_clears_approval(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.approve("lantern", expected_version=1, approved_by="reviewer")

    with pytest.raises(DirectorDraftConflict, match="Only pending"):
        store.approve("lantern", expected_version=2, approved_by="reviewer")

    updated = store.update(
        "lantern",
        make_brief(),
        make_draft(title="Edited after approval"),
        expected_version=2,
        actor="editor",
    )
    assert updated.version == 3
    assert updated.status == "pending_approval"
    assert updated.approved_by is None
    assert updated.approved_at is None
    assert updated.draft["approval_status"] == "pending_approval"


def test_store_rejects_duplicate_story_and_unknown_story(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())

    with pytest.raises(DirectorDraftConflict, match="already exists"):
        store.create(make_brief(), make_draft())
    with pytest.raises(DirectorDraftNotFound):
        store.get("missing")
    with pytest.raises(DirectorDraftNotFound):
        store.events("missing")


def test_store_lists_recent_projects_with_bounded_limit(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief("one"), make_draft("one"))
    store.create(make_brief("two"), make_draft("two"))

    assert {item.story_id for item in store.list(limit=1)} <= {"one", "two"}
    with pytest.raises(ValueError, match="between 1 and 200"):
        store.list(limit=201)


def test_store_preserves_revision_snapshots_and_restores_as_new_version(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft(), actor="creator")
    store.update(
        "lantern",
        make_brief(),
        make_draft(title="Revision two"),
        expected_version=1,
        actor="editor",
    )
    store.update(
        "lantern",
        make_brief(),
        make_draft(title="Revision three"),
        expected_version=2,
        actor="editor",
    )

    restored = store.restore(
        "lantern", source_version=1, expected_version=3, actor="reviewer"
    )

    assert restored.version == 4
    assert restored.draft["title"] == "The Lantern"
    assert restored.status == "pending_approval"
    assert [item["version"] for item in store.revisions("lantern")] == [4, 3, 2, 1]
    latest_event = store.events("lantern")[-1]
    assert latest_event["event_type"] == "updated"
    assert latest_event["details"]["operation"] == "restored"
    assert latest_event["details"]["source_version"] == 1


def test_store_branches_from_historical_revision_without_mutating_source(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft(), actor="creator")
    store.update(
        "lantern",
        make_brief(),
        make_draft(title="Current source"),
        expected_version=1,
        actor="editor",
    )

    branch = store.branch(
        "lantern",
        new_story_id="lantern-alt",
        source_version=1,
        actor="editor",
    )

    assert branch.story_id == "lantern-alt"
    assert branch.brief["story_id"] == "lantern-alt"
    assert branch.draft["story_id"] == "lantern-alt"
    assert branch.draft["title"] == "The Lantern"
    assert branch.status == "pending_approval"
    assert store.get("lantern").draft["title"] == "Current source"
    branch_event = store.events("lantern-alt")[0]
    assert branch_event["details"] == {
        "operation": "branched",
        "source_story_id": "lantern",
        "source_version": 1,
    }


def test_store_restores_approved_revision_and_rejects_stale_restore(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.approve("lantern", expected_version=1, approved_by="reviewer")

    restored = store.restore(
        "lantern", source_version=2, expected_version=2, actor="editor"
    )
    assert restored.version == 3
    assert restored.status == "pending_approval"
    assert restored.approved_by is None
    assert restored.draft["approval_status"] == "pending_approval"

    other = DirectorDraftStore(tmp_path / "other.sqlite3")
    other.create(make_brief(), make_draft())
    with pytest.raises(DirectorDraftConflict, match="Stale draft version"):
        other.restore(
            "lantern", source_version=1, expected_version=9, actor="editor"
        )


def test_store_revision_history_backfills_existing_projects(tmp_path):
    database = tmp_path / "legacy.sqlite3"
    store = DirectorDraftStore(database)
    store.create(make_brief(), make_draft())
    with store._connection() as connection:
        connection.execute("DELETE FROM director_revisions")

    migrated = DirectorDraftStore(database)
    assert [item["version"] for item in migrated.revisions("lantern")] == [1]


def test_store_exports_and_imports_revision_history_without_transferring_approval(tmp_path):
    source = DirectorDraftStore(tmp_path / "source.sqlite3")
    source.create(make_brief(), make_draft(), actor="creator")
    source.update(
        "lantern",
        make_brief(),
        make_draft(title="Revised lantern"),
        expected_version=1,
        actor="editor",
    )
    source.approve("lantern", expected_version=2, approved_by="approver")
    package = source.export_package("lantern")

    destination = DirectorDraftStore(tmp_path / "destination.sqlite3")
    imported = destination.import_package(
        package, actor="importer", new_story_id="lantern-copy"
    )

    assert imported.story_id == "lantern-copy"
    assert imported.version == 3
    assert imported.status == "pending_approval"
    assert imported.approved_by is None
    assert imported.draft["approval_status"] == "pending_approval"
    revisions = destination.export_package("lantern-copy")["revisions"]
    assert [item["version"] for item in revisions] == [1, 2, 3]
    assert {item["status"] for item in revisions} == {"pending_approval"}
    assert all(
        item["draft"]["approval_status"] == "pending_approval"
        for item in revisions
    )
    events = destination.events("lantern-copy")
    assert len(events) == 1
    assert events[0]["actor"] == "importer"
    assert events[0]["details"]["approval_reset"] is True
    assert events[0]["details"]["source_event_count"] == 3


def test_store_rejects_duplicate_and_inconsistent_project_exports(tmp_path):
    source = DirectorDraftStore(tmp_path / "source.sqlite3")
    source.create(make_brief(), make_draft())
    package = source.export_package("lantern")

    destination = DirectorDraftStore(tmp_path / "destination.sqlite3")
    destination.import_package(package, actor="importer")
    with pytest.raises(DirectorDraftConflict, match="already exists"):
        destination.import_package(package, actor="importer")

    malformed = source.export_package("lantern")
    malformed["revisions"][0]["version"] = 2
    with pytest.raises(ValueError, match="contiguous"):
        DirectorDraftStore(tmp_path / "malformed.sqlite3").import_package(
            malformed, actor="importer"
        )


def test_store_export_unknown_project_raises_not_found(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    with pytest.raises(DirectorDraftNotFound):
        store.export_package("missing")


def test_store_rejects_oversized_revision_import_before_processing(tmp_path):
    source = DirectorDraftStore(tmp_path / "source.sqlite3")
    source.create(make_brief(), make_draft())
    package = source.export_package("lantern")
    package["revisions"] = [{}] * 10_001

    destination = DirectorDraftStore(tmp_path / "destination.sqlite3")
    with pytest.raises(ValueError, match="10,000-revision limit"):
        destination.import_package(package, actor="importer")
    assert destination.list() == []


def test_store_lists_projects_with_status_search_and_offset(tmp_path):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief("lantern-one"), make_draft("lantern-one"), actor="creator")
    store.create(
        make_brief("castle-two", title="Castle rescue"),
        make_draft("castle-two", title="Castle rescue"),
    )
    store.create(make_brief("lantern-three"), make_draft("lantern-three", title="Lantern sequel"))
    store.approve("castle-two", expected_version=1, approved_by="reviewer")

    assert [item.story_id for item in store.list(query="LANTERN")] == [
        "lantern-three",
        "lantern-one",
    ]
    assert [item.story_id for item in store.list(status="approved")] == ["castle-two"]
    assert [item.story_id for item in store.list(query="lantern", offset=1)] == [
        "lantern-one"
    ]
    assert store.count(query="lantern") == 2
    assert store.count(status="pending_approval") == 2
    assert store.count() == 3


def test_store_search_treats_sql_wildcards_as_literal_text_and_validates_filters(
    tmp_path,
):
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief("story_100"), make_draft("story_100"))
    store.create(make_brief("storyX100"), make_draft("storyX100"))

    assert [item.story_id for item in store.list(query="_")] == ["story_100"]
    with pytest.raises(ValueError, match="Status must be"):
        store.list(status="archived")
    with pytest.raises(ValueError, match="offset must not be negative"):
        store.list(offset=-1)
    with pytest.raises(ValueError, match="120 characters"):
        store.count(query="x" * 121)


def test_store_persists_project_timeline_with_optimistic_versions(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline, TimelineEvent

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    empty = store.get_timeline("lantern")
    assert empty == {"timeline": None, "version": 0, "updated_at": None}

    timeline = AnimationTimeline(
        id="lantern_timeline",
        duration_seconds=3,
        events=[TimelineEvent(id="door", time_seconds=1, name="door.open")],
    )
    saved = store.save_timeline(
        "lantern", timeline, expected_version=0, actor="studio"
    )
    assert saved["version"] == 1
    assert saved["timeline"]["events"][0]["name"] == "door.open"
    assert DirectorDraftStore(tmp_path / "director.sqlite3").get_timeline(
        "lantern"
    ) == saved

    updated = store.save_timeline(
        "lantern", timeline, expected_version=1, actor="studio"
    )
    assert updated["version"] == 2
    with pytest.raises(DirectorDraftConflict, match="Stale timeline version"):
        store.save_timeline(
            "lantern", timeline, expected_version=1, actor="stale-tab"
        )


def test_store_allows_timeline_edits_after_project_approval(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.approve("lantern", expected_version=1, approved_by="reviewer")
    saved = store.save_timeline(
        "lantern",
        AnimationTimeline(id="editable", duration_seconds=1),
        expected_version=0,
        actor="studio",
    )
    assert saved["version"] == 1
    assert saved["timeline"]["id"] == "editable"


def test_project_package_round_trip_preserves_timeline_and_branch_copies_it(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline, TimelineEvent

    source = DirectorDraftStore(tmp_path / "source.sqlite3")
    source.create(make_brief(), make_draft())
    timeline = AnimationTimeline(
        id="story_timeline",
        duration_seconds=4,
        events=[TimelineEvent(id="cue", time_seconds=2, name="dialogue.start")],
    )
    source.save_timeline("lantern", timeline, expected_version=0, actor="studio")

    package = source.export_package("lantern")
    destination = DirectorDraftStore(tmp_path / "destination.sqlite3")
    imported = destination.import_package(
        package, actor="importer", new_story_id="lantern-copy"
    )
    assert imported.story_id == "lantern-copy"
    imported_timeline = destination.get_timeline("lantern-copy")
    assert imported_timeline["version"] == 1
    assert imported_timeline["timeline"]["events"][0]["name"] == "dialogue.start"
    assert [item["version"] for item in destination.timeline_revisions("lantern-copy")] == [1]

    branch = source.branch(
        "lantern", new_story_id="lantern-branch", source_version=None, actor="editor"
    )
    assert branch.story_id == "lantern-branch"
    assert source.get_timeline("lantern-branch") == source.get_timeline("lantern")
    assert [
        item["version"] for item in source.timeline_revisions("lantern-branch")
    ] == [1]


def test_historical_project_branch_does_not_copy_current_timeline(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.save_timeline(
        "lantern", AnimationTimeline(id="current", duration_seconds=1),
        expected_version=0, actor="studio",
    )
    store.branch(
        "lantern", new_story_id="lantern-old", source_version=1, actor="editor"
    )
    assert store.get_timeline("lantern-old") == {
        "timeline": None, "version": 0, "updated_at": None
    }



def test_store_preserves_timeline_revisions_and_restores_as_new_version(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline, TimelineEvent

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    first = AnimationTimeline(
        id="timeline_one",
        duration_seconds=3,
        events=[TimelineEvent(id="start", time_seconds=1, name="scene.start")],
    )
    second = AnimationTimeline(
        id="timeline_two",
        duration_seconds=4,
        events=[TimelineEvent(id="impact", time_seconds=2, name="impact")],
    )
    store.save_timeline("lantern", first, expected_version=0, actor="animator")
    store.save_timeline("lantern", second, expected_version=1, actor="animator")

    revisions = store.timeline_revisions("lantern")
    assert [item["version"] for item in revisions] == [2, 1]
    assert [item["actor"] for item in revisions] == ["animator", "animator"]

    restored = store.restore_timeline(
        "lantern", source_version=1, expected_version=2, actor="reviewer"
    )
    assert restored["version"] == 3
    assert restored["timeline"]["id"] == "timeline_one"
    assert [item["version"] for item in store.timeline_revisions("lantern")] == [
        3, 2, 1
    ]
    assert store.get_timeline("lantern")["timeline"]["id"] == "timeline_one"


def test_store_rejects_stale_or_missing_timeline_restore(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.save_timeline(
        "lantern", AnimationTimeline(id="timeline", duration_seconds=2),
        expected_version=0, actor="animator",
    )
    with pytest.raises(DirectorDraftConflict, match="Stale timeline version"):
        store.restore_timeline(
            "lantern", source_version=1, expected_version=0, actor="reviewer"
        )
    with pytest.raises(DirectorDraftNotFound, match="revision 9"):
        store.restore_timeline(
            "lantern", source_version=9, expected_version=1, actor="reviewer"
        )


def test_timeline_revision_migration_backfills_existing_saved_timeline(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline

    database = tmp_path / "director.sqlite3"
    store = DirectorDraftStore(database)
    store.create(make_brief(), make_draft())
    store.save_timeline(
        "lantern", AnimationTimeline(id="legacy", duration_seconds=2),
        expected_version=0, actor="studio",
    )
    with store._connection() as connection:
        connection.execute("DELETE FROM director_timeline_revisions")

    migrated = DirectorDraftStore(database)
    revisions = migrated.timeline_revisions("lantern")
    assert len(revisions) == 1
    assert revisions[0]["version"] == 1
    assert revisions[0]["actor"] == "migration"


def test_store_prevents_timeline_restore_after_project_approval(tmp_path):
    from storyrig.animation.timeline import AnimationTimeline

    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(make_brief(), make_draft())
    store.save_timeline(
        "lantern", AnimationTimeline(id="locked", duration_seconds=1),
        expected_version=0, actor="studio",
    )
    store.approve("lantern", expected_version=1, approved_by="reviewer")
    with pytest.raises(DirectorDraftConflict, match="cannot change"):
        store.restore_timeline(
            "lantern", source_version=1, expected_version=1, actor="editor"
        )
