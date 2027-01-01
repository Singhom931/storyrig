import re
import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.timeline import sample_timeline
from storyrig.api.app import app
from storyrig.core.dialogue import DialogueCue, DialogueSpeaker, DialogueTrack
from storyrig.core.director import (
    DirectorDialogueLine,
    DirectorSceneDraft,
    DraftApprovalStatus,
    StoryBrief,
    StoryDraft,
    approve_story_draft,
    compile_approved_scenes,
    compile_approved_timeline,
    generate_story_draft,
    validate_story_draft,
)
from storyrig.core.models import CharacterDefinition, SceneAction, Vec2
from storyrig.core.props import GripPose, PropAttachment, PropDefinition
from storyrig.core.rig import build_default_rig, evaluate_sockets
from storyrig.render.scene_svg import (
    SceneFrameRequest,
    ScenePreviewCharacter,
    ScenePreviewProp,
    ScenePreviewRequest,
    render_scene_frame,
)

client = TestClient(app)


def make_brief(**overrides):
    values = {
        "story_id": "lantern-quest",
        "title": "The Last Lantern",
        "premise": (
            "A young courier must carry a fading lantern across a storm-bound valley "
            "before the village loses its only safe path home."
        ),
        "genre": "fantasy adventure",
        "tone": "hopeful",
        "target_duration_seconds": 180,
        "desired_scene_count": 2,
        "cast_ids": ["courier", "keeper"],
        "location_ids": ["village", "ridge"],
    }
    values.update(overrides)
    return StoryBrief(**values)


def make_draft(**overrides):
    values = {
        "story_id": "lantern-quest",
        "title": "The Last Lantern",
        "scenes": [
            DirectorSceneDraft(
                scene_id="village_departure",
                title="The Fading Light",
                summary="The courier receives the lantern as the storm gathers.",
                dramatic_purpose="Establish the deadline and the courier's commitment.",
                duration_seconds=70,
                character_ids=["courier", "keeper"],
                location_id="village",
            ),
            DirectorSceneDraft(
                scene_id="ridge_crossing",
                title="Across the Ridge",
                summary="The courier protects the lantern while crossing the exposed ridge.",
                dramatic_purpose="Test the courier's resolve before the final arrival.",
                duration_seconds=90,
                character_ids=["courier"],
                location_id="ridge",
            ),
        ],
    }
    values.update(overrides)
    return StoryDraft(**values)


class FakeProvider:
    def __init__(self, output):
        self.output = output
        self.schema = None

    def generate(self, brief, *, output_schema):
        self.schema = output_schema
        return self.output


def test_story_brief_rejects_duplicate_cast_and_extra_fields():
    with pytest.raises(ValidationError, match="cast IDs must be unique"):
        make_brief(cast_ids=["courier", "courier"])
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        make_brief(untrusted_instruction="run arbitrary code")


def test_draft_validation_checks_scene_count_and_references():
    brief = make_brief()
    draft = make_draft()
    assert validate_story_draft(brief, draft) == []

    invalid = draft.model_copy(
        update={
            "scenes": [
                draft.scenes[0].model_copy(
                    update={"character_ids": ["unknown"], "location_id": "moon"}
                )
            ]
        }
    )
    errors = validate_story_draft(brief, invalid)
    assert any("exactly 2 scenes" in error for error in errors)
    assert any("unknown cast IDs" in error for error in errors)
    assert any("unknown location" in error for error in errors)


def test_scene_dialogue_requires_a_present_speaker_and_valid_timing():
    with pytest.raises(ValidationError, match="must be present in the scene cast"):
        DirectorSceneDraft(
            scene_id="bad-scene",
            title="Bad scene",
            summary="A scene with an invalid speaker.",
            dramatic_purpose="Validate speaker references.",
            duration_seconds=10,
            character_ids=["courier"],
            dialogue=[
                DirectorDialogueLine(
                    speaker_id="stranger",
                    text="Hello.",
                    start_seconds=1,
                    end_seconds=3,
                )
            ],
        )
    with pytest.raises(ValidationError, match="exceeds its scene duration"):
        DirectorSceneDraft(
            scene_id="late-line",
            title="Late line",
            summary="A scene with an out-of-range line.",
            dramatic_purpose="Validate line timing.",
            duration_seconds=10,
            character_ids=["courier"],
            dialogue=[
                DirectorDialogueLine(
                    speaker_id="courier",
                    text="Too late.",
                    start_seconds=8,
                    end_seconds=11,
                )
            ],
        )


def test_provider_output_is_schema_validated_and_forced_pending_approval():
    brief = make_brief()
    provider = FakeProvider(make_draft(approval_status="approved").model_dump())
    draft = generate_story_draft(brief, provider)

    assert provider.schema["type"] == "object"
    assert draft.approval_status == DraftApprovalStatus.PENDING_APPROVAL


def test_provider_output_with_unknown_fields_is_rejected():
    brief = make_brief()
    payload = make_draft().model_dump()
    payload["execute"] = "import os"
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        generate_story_draft(brief, FakeProvider(payload))


def test_provider_output_with_invalid_references_is_rejected():
    brief = make_brief()
    payload = make_draft().model_dump()
    payload["scenes"][0]["character_ids"] = ["invented_character"]
    with pytest.raises(ValueError, match="unknown cast IDs"):
        generate_story_draft(brief, FakeProvider(payload))


def test_unapproved_draft_cannot_compile_to_engine_scenes():
    with pytest.raises(ValueError, match="must be approved"):
        compile_approved_scenes(make_draft())


def test_approval_requires_explicit_human_confirmation():
    draft = make_draft()
    with pytest.raises(ValueError, match="confirmation is required"):
        approve_story_draft(draft, approved_by="director", confirmation=False)
    with pytest.raises(ValueError, match="identify the human approver"):
        approve_story_draft(draft, approved_by=" ", confirmation=True)


def test_approved_draft_compiles_to_scene_plans():
    approved = approve_story_draft(
        make_draft(), approved_by="story-editor", confirmation=True
    )
    scenes = compile_approved_scenes(approved)

    assert approved.approval_status == DraftApprovalStatus.APPROVED
    assert [scene.id for scene in scenes] == ["village_departure", "ridge_crossing"]
    assert scenes[0].approval_status == "approved"
    assert [item.character_id for item in scenes[0].characters] == ["courier", "keeper"]
    assert scenes[0].actions == approved.scenes[0].actions


def test_scene_starting_blocking_sets_character_positions_and_facing():
    draft = make_draft()
    first_scene = draft.scenes[0].model_copy(
        update={
            "starting_positions": {
                "courier": Vec2(x=120, y=18),
                "keeper": Vec2(x=420, y=18),
            },
            "starting_facings": {"courier": "left", "keeper": "right"},
        }
    )
    blocked = draft.model_copy(update={"scenes": [first_scene, draft.scenes[1]]})
    approved = approve_story_draft(
        blocked, approved_by="human-editor", confirmation=True
    )

    scene_plan = compile_approved_scenes(approved)[0]
    positions = {item.character_id: item.position for item in scene_plan.characters}
    assert positions == {
        "courier": Vec2(x=120, y=18),
        "keeper": Vec2(x=420, y=18),
    }

    timeline = compile_approved_timeline(approved)
    initial = sample_timeline(timeline, 0)["channels"]
    assert initial["actor.courier.position.x"] == 120
    assert initial["actor.courier.position.y"] == 18
    assert initial["actor.courier.facing"] == -1
    assert initial["actor.keeper.position.x"] == 420
    assert initial["actor.keeper.facing"] == 1


def test_scene_starting_blocking_rejects_characters_outside_scene_cast():
    with pytest.raises(ValidationError, match="outside the scene cast"):
        DirectorSceneDraft.model_validate(
            {
                **make_draft().scenes[0].model_dump(),
                "starting_positions": {"stranger": Vec2(x=20, y=10)},
            }
        )


def test_scene_action_validates_character_interaction_contract():
    with pytest.raises(ValidationError, match="different character"):
        SceneAction(
            actor_id="courier",
            motion="walk",
            target_actor_id="courier",
        )
    with pytest.raises(ValidationError, match="requires target_actor_id"):
        SceneAction(
            actor_id="courier",
            motion="walk",
            target_reaction="recoil",
        )
    with pytest.raises(ValidationError, match="Use target_actor_id or target position"):
        SceneAction(
            actor_id="courier",
            motion="walk",
            target=Vec2(x=300, y=0),
            target_actor_id="keeper",
        )


def test_scene_interaction_requires_both_participants_and_starting_positions():
    source = make_draft()
    with pytest.raises(ValidationError, match="starting positions for both participants"):
        DirectorSceneDraft.model_validate(
            {
                **source.scenes[0].model_dump(),
                "actions": [
                    SceneAction(
                        actor_id="courier",
                        motion="walk",
                        target_actor_id="keeper",
                    ).model_dump()
                ],
            }
        )
    with pytest.raises(ValidationError, match="must be present in the scene cast"):
        DirectorSceneDraft.model_validate(
            {
                **source.scenes[0].model_dump(),
                "starting_positions": {
                    "courier": Vec2(x=100, y=500),
                    "keeper": Vec2(x=500, y=500),
                },
                "actions": [
                    SceneAction(
                        actor_id="courier",
                        motion="walk",
                        target_actor_id="stranger",
                    ).model_dump()
                ],
            }
        )


def test_coordinated_interaction_compiles_approach_facing_and_reaction():
    source = make_draft()
    scene = source.scenes[0].model_copy(
        update={
            "starting_positions": {
                "courier": Vec2(x=100, y=500),
                "keeper": Vec2(x=500, y=500),
            },
            "starting_facings": {"courier": "left", "keeper": "right"},
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=4,
                    target_actor_id="keeper",
                    approach_distance=90,
                    target_reaction="recoil",
                )
            ],
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)

    midpoint = sample_timeline(timeline, 2)["channels"]
    assert midpoint["actor.courier.position.x"] == pytest.approx(255)
    assert midpoint["actor.courier.position.y"] == pytest.approx(500)
    assert midpoint["actor.keeper.position.x"] == pytest.approx(500)
    assert midpoint["actor.courier.facing"] == pytest.approx(1)
    assert midpoint["actor.keeper.facing"] == pytest.approx(-1)
    assert any(
        channel.startswith("actor.keeper.joint.")
        for channel in midpoint
    )

    endpoint = sample_timeline(timeline, 4)["channels"]
    assert endpoint["actor.courier.position.x"] == pytest.approx(410)
    assert endpoint["actor.keeper.position.x"] == pytest.approx(500)

    interaction = next(
        event for event in timeline.events
        if event.name == "character.interaction"
    )
    assert interaction.payload == {
        "scene_id": "village_departure",
        "actor_id": "courier",
        "target_actor_id": "keeper",
        "approach_distance": 90,
        "approach_x": 410,
        "approach_y": 500,
        "reaction_motion": "recoil",
    }
    reaction = next(
        event for event in timeline.events if event.name == "character.reaction"
    )
    assert reaction.payload["actor_id"] == "keeper"
    assert reaction.payload["initiator_id"] == "courier"
    assert reaction.payload["motion"] == "recoil"
    reaction_clip = next(
        clip for clip in timeline.clips
        if clip.id == "reaction_village_departure_1"
    )
    assert all(
        track.channel.startswith("actor.keeper.")
        for track in reaction_clip.clip.tracks
    )


def test_director_validate_api_always_returns_pending_approval():
    brief = make_brief()
    draft = make_draft(approval_status="approved")
    response = client.post(
        "/api/v1/director/drafts/validate",
        json={"brief": brief.model_dump(), "draft": draft.model_dump()},
    )

    assert response.status_code == 200
    assert response.json()["approval_required"] is True
    assert response.json()["draft"]["approval_status"] == "pending_approval"
    assert response.json()["continuity"]["valid"] is True
    assert isinstance(response.json()["continuity"]["warnings"], list)


def test_director_validate_api_rejects_unknown_character_reference():
    brief = make_brief()
    draft = make_draft()
    payload = draft.model_dump()
    payload["scenes"][0]["character_ids"] = ["unknown"]
    response = client.post(
        "/api/v1/director/drafts/validate",
        json={"brief": brief.model_dump(), "draft": payload},
    )

    assert response.status_code == 422
    assert "unknown cast IDs" in str(response.json()["detail"])


def test_director_approval_api_requires_confirmation_and_returns_scene_plans(monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    brief = make_brief()
    draft = make_draft()
    payload = {
        "brief": brief.model_dump(),
        "draft": draft.model_dump(),
        "approved_by": "human-editor",
        "confirmation": True,
    }
    response = client.post(
        "/api/v1/director/drafts/approve",
        json=payload,
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["approved"] is True
    assert result["approved_by"] == "human-editor"
    assert all(scene["approval_status"] == "approved" for scene in result["scenes"])


def test_director_approval_api_rejects_missing_confirmation(monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    brief = make_brief()
    response = client.post(
        "/api/v1/director/drafts/approve",
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
        json={
            "brief": brief.model_dump(),
            "draft": make_draft().model_dump(),
            "approved_by": "human-editor",
            "confirmation": False,
        },
    )

    assert response.status_code == 409
    assert "confirmation is required" in response.json()["detail"]


def test_director_generate_api_requires_provider_configuration(monkeypatch):
    monkeypatch.setattr(
        "storyrig.api.routes.create_director_provider_from_env", lambda: None
    )
    response = client.post("/api/v1/director/drafts/generate", json=make_brief().model_dump())

    assert response.status_code == 503
    assert "STORYRIG_LLM_MODEL" in response.json()["detail"]


def test_director_generate_api_returns_pending_draft(monkeypatch, tmp_path):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))

    class StubProvider:
        def generate(self, _brief, *, output_schema):
            assert output_schema["type"] == "object"
            return make_draft(approval_status="approved").model_dump()

    monkeypatch.setattr(
        "storyrig.api.routes.create_director_provider_from_env",
        lambda: StubProvider(),
    )
    response = client.post("/api/v1/director/drafts/generate", json=make_brief().model_dump())

    assert response.status_code == 200
    assert response.json()["approval_required"] is True
    assert response.json()["draft"]["approval_status"] == "pending_approval"
    assert response.json()["project"]["status"] == "pending_approval"
    assert response.json()["project"]["version"] == 1
    assert client.get("/api/v1/director/projects/lantern-quest").status_code == 200



def test_persistent_director_project_create_get_and_list(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}

    created = client.post("/api/v1/director/projects", json=payload)
    assert created.status_code == 201
    project = created.json()["project"]
    assert project["version"] == 1
    assert project["status"] == "pending_approval"

    fetched = client.get("/api/v1/director/projects/lantern-quest")
    assert fetched.status_code == 200
    assert fetched.json()["project"]["draft"]["title"] == "The Last Lantern"

    listed = client.get("/api/v1/director/projects")
    assert listed.status_code == 200
    assert [item["story_id"] for item in listed.json()["projects"]] == ["lantern-quest"]

    duplicate = client.post("/api/v1/director/projects", json=payload)
    assert duplicate.status_code == 409


def test_persistent_director_project_update_uses_optimistic_version(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    revised_draft = make_draft().model_dump()
    revised_draft["title"] = "The Last Lantern - Revised"
    updated = client.put(
        "/api/v1/director/projects/lantern-quest",
        json={
            "brief": make_brief().model_dump(),
            "draft": revised_draft,
            "expected_version": 1,
            "updated_by": "story-editor",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["project"]["version"] == 2

    stale = client.put(
        "/api/v1/director/projects/lantern-quest",
        json={
            "brief": make_brief().model_dump(),
            "draft": make_draft().model_dump(),
            "expected_version": 1,
            "updated_by": "stale-editor",
        },
    )
    assert stale.status_code == 409
    current = client.get("/api/v1/director/projects/lantern-quest").json()["project"]
    assert current["draft"]["title"] == "The Last Lantern - Revised"


def test_persistent_director_project_approval_and_event_history(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    approved = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
        json={
            "expected_version": 1,
            "approved_by": "human-editor",
            "confirmation": True,
        },
    )
    assert approved.status_code == 200
    assert approved.json()["project"]["status"] == "approved"
    assert approved.json()["project"]["version"] == 2
    assert all(
        scene["approval_status"] == "approved"
        for scene in approved.json()["scenes"]
    )

    events = client.get("/api/v1/director/projects/lantern-quest/events")
    assert events.status_code == 200
    assert [event["event_type"] for event in events.json()["events"]] == [
        "created",
        "approved",
    ]
    assert events.json()["events"][-1]["actor"] == "human-editor"

    repeat = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
        json={
            "expected_version": 2,
            "approved_by": "human-editor",
            "confirmation": True,
        },
    )
    assert repeat.status_code == 409


def test_persistent_director_approval_requires_explicit_confirmation(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    response = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
        json={
            "expected_version": 1,
            "approved_by": "human-editor",
            "confirmation": False,
        },
    )
    assert response.status_code == 409
    current = client.get("/api/v1/director/projects/lantern-quest").json()["project"]
    assert current["status"] == "pending_approval"


def test_persistent_director_approval_fails_closed_without_configured_key(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.delenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", raising=False)
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    response = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "anything"},
        json={
            "expected_version": 1,
            "approved_by": "human-editor",
            "confirmation": True,
        },
    )
    assert response.status_code == 503
    assert "approval is disabled" in response.json()["detail"]


def test_persistent_director_approval_rejects_missing_and_invalid_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    body = {
        "expected_version": 1,
        "approved_by": "human-editor",
        "confirmation": True,
    }

    missing = client.post("/api/v1/director/projects/lantern-quest/approve", json=body)
    invalid = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "wrong-key"},
        json=body,
    )
    assert missing.status_code == 401
    assert invalid.status_code == 401
    assert client.get("/api/v1/director/projects/lantern-quest").status_code == 200


def test_director_revision_api_lists_and_restores_prior_draft(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    revised = make_draft().model_dump()
    revised["title"] = "The Last Lantern - Revised"
    updated = client.put(
        "/api/v1/director/projects/lantern-quest",
        json={
            "brief": make_brief().model_dump(),
            "draft": revised,
            "expected_version": 1,
            "updated_by": "editor",
        },
    )
    assert updated.status_code == 200
    revisions = client.get("/api/v1/director/projects/lantern-quest/revisions")
    assert revisions.status_code == 200
    assert [item["version"] for item in revisions.json()["revisions"]] == [2, 1]

    restored = client.post(
        "/api/v1/director/projects/lantern-quest/restore",
        json={
            "source_version": 1,
            "expected_version": 2,
            "restored_by": "editor",
        },
    )
    assert restored.status_code == 200
    assert restored.json()["project"]["version"] == 3
    assert restored.json()["project"]["draft"]["title"] == "The Last Lantern"


def test_director_branch_api_creates_independent_pending_project(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    revised = make_draft().model_dump()
    revised["title"] = "Source revised"
    assert client.put(
        "/api/v1/director/projects/lantern-quest",
        json={
            "brief": make_brief().model_dump(),
            "draft": revised,
            "expected_version": 1,
            "updated_by": "editor",
        },
    ).status_code == 200

    branched = client.post(
        "/api/v1/director/projects/lantern-quest/branches",
        json={
            "new_story_id": "lantern-alternate",
            "source_version": 1,
            "branched_by": "editor",
        },
    )
    assert branched.status_code == 201
    project = branched.json()["project"]
    assert project["story_id"] == "lantern-alternate"
    assert project["draft"]["title"] == "The Last Lantern"
    assert project["draft"]["approval_status"] == "pending_approval"
    assert client.get("/api/v1/director/projects/lantern-quest").json()["project"][
        "draft"
    ]["title"] == "Source revised"


def test_director_project_export_import_api_preserves_revisions_and_resets_approval(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "source.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    revised = make_draft().model_dump()
    revised["title"] = "Imported story revision"
    assert client.put(
        "/api/v1/director/projects/lantern-quest",
        json={
            "brief": make_brief().model_dump(),
            "draft": revised,
            "expected_version": 1,
            "updated_by": "editor",
        },
    ).status_code == 200
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-approval-secret")
    approved = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "test-approval-secret"},
        json={
            "expected_version": 2,
            "approved_by": "approver",
            "confirmation": True,
        },
    )
    assert approved.status_code == 200

    exported = client.get("/api/v1/director/projects/lantern-quest/export")
    assert exported.status_code == 200
    assert exported.json()["schema_version"] == 1
    assert [item["version"] for item in exported.json()["revisions"]] == [1, 2, 3]

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "destination.sqlite3"))
    imported = client.post(
        "/api/v1/director/projects/import",
        json={
            "package": exported.json(),
            "imported_by": "importer",
            "new_story_id": "lantern-imported",
        },
    )
    assert imported.status_code == 201
    project = imported.json()["project"]
    assert project["story_id"] == "lantern-imported"
    assert project["status"] == "pending_approval"
    assert project["draft"]["approval_status"] == "pending_approval"
    assert project["approved_by"] is None
    history = client.get("/api/v1/director/projects/lantern-imported/revisions")
    assert history.status_code == 200
    assert [item["version"] for item in history.json()["revisions"]] == [3, 2, 1]


def test_director_project_import_api_rejects_invalid_semantic_revision(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "source.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    exported = client.get("/api/v1/director/projects/lantern-quest/export").json()
    exported["revisions"][0]["draft"]["scenes"][0]["character_ids"] = ["not-in-cast"]

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "destination.sqlite3"))
    imported = client.post(
        "/api/v1/director/projects/import",
        json={"package": exported, "imported_by": "importer"},
    )
    assert imported.status_code == 422
    assert client.get("/api/v1/director/projects/lantern-quest").status_code == 404


def test_director_project_list_api_supports_search_status_and_pagination(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    for story_id, title in (
        ("lantern-one", "The Last Lantern"),
        ("castle-two", "Castle Rescue"),
        ("lantern-three", "Lantern Returns"),
    ):
        brief = make_brief(story_id=story_id, title=title)
        draft = make_draft(story_id=story_id, title=title)
        response = client.post(
            "/api/v1/director/projects",
            json={"brief": brief.model_dump(), "draft": draft.model_dump()},
        )
        assert response.status_code == 201

    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "list-test-key")
    approved = client.post(
        "/api/v1/director/projects/castle-two/approve",
        headers={"X-StoryRig-Approval-Key": "list-test-key"},
        json={
            "expected_version": 1,
            "approved_by": "reviewer",
            "confirmation": True,
        },
    )
    assert approved.status_code == 200

    searched = client.get("/api/v1/director/projects?q=lantern&limit=1")
    assert searched.status_code == 200
    assert searched.json()["count"] == 2
    assert len(searched.json()["projects"]) == 1
    assert searched.json()["projects"][0]["story_id"] == "lantern-three"
    next_page = client.get("/api/v1/director/projects?q=lantern&limit=1&offset=1")
    assert next_page.status_code == 200
    assert next_page.json()["count"] == 2
    assert next_page.json()["projects"][0]["story_id"] == "lantern-one"

    approved_only = client.get("/api/v1/director/projects?status=approved")
    assert approved_only.status_code == 200
    assert approved_only.json()["count"] == 1
    assert approved_only.json()["projects"][0]["story_id"] == "castle-two"

    invalid = client.get("/api/v1/director/projects?status=archived")
    assert invalid.status_code == 422


def test_storyrig_studio_page_serves_project_workspace():
    response = client.get("/studio")
    assert response.status_code == 200
    assert "StoryRig / Studio" in response.text
    assert "Save new version" in response.text
    assert "Revision history" in response.text
    assert "Import package" in response.text
    assert "Interactive scene stage" in response.text
    assert "sceneCharacterSelect" in response.text
    assert "sceneX" in response.text
    assert "pointermove" in response.text
    assert "replaceChildren(img)" in response.text
    assert "sceneSegmentSelect" in response.text
    assert "sceneAngle" in response.text
    assert "function changeJointAngle" in response.text
    assert "angle_overrides" in response.text
    assert "drawIKHandles" in response.text
    assert "ik-handle" in response.text
    assert "sceneIKSelect" in response.text
    assert "sceneIKX" in response.text
    assert "sceneIKY" in response.text
    assert "function setIKTarget" in response.text
    assert "timelineDuration" in response.text
    assert "timelineTime" in response.text
    assert "timelineKeyframe" in response.text
    assert "function recordTimelineKeyframe" in response.text
    assert "timelineTrack" in response.text
    assert "root.x" in response.text
    assert "root.y" in response.text
    assert "function timelineChannel" in response.text
    assert "value=\"ik.x\"" in response.text
    assert "value=\"ik.y\"" in response.text
    assert "/api/v1/scenes/frame" in response.text
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert "media-src 'self' blob:" in response.headers["content-security-policy"]


def test_studio_scene_starter_is_a_valid_preview_payload():
    starter = client.get("/api/v1/studio/scenes/starter")
    assert starter.status_code == 200
    scene = starter.json()["scene"]
    assert scene["id"] == "studio_scene"
    assert [item["definition"]["id"] for item in scene["characters"]] == [
        "hero",
        "companion",
    ]

    assert all(
        {item["id"] for item in character["ik_constraints"]}
        == {"left_hand", "right_hand", "left_foot", "right_foot"}
        for character in scene["characters"]
    )

    preview = client.post("/api/v1/scenes/preview", json=scene)
    assert preview.status_code == 200
    assert "<svg" in preview.json()["svg"]


def test_project_timeline_api_saves_loads_and_rejects_stale_versions(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    initial = client.get("/api/v1/director/projects/lantern-quest/timeline")
    assert initial.status_code == 200
    assert initial.json()["version"] == 0
    assert initial.json()["timeline"] is None

    timeline = {
        "id": "lantern_timeline",
        "duration_seconds": 3,
        "events": [{"id": "door", "time_seconds": 1, "name": "door.open"}],
    }
    saved = client.put(
        "/api/v1/director/projects/lantern-quest/timeline",
        json={"timeline": timeline, "expected_version": 0, "updated_by": "studio"},
    )
    assert saved.status_code == 200
    assert saved.json()["version"] == 1
    assert saved.json()["timeline"]["events"][0]["name"] == "door.open"

    loaded = client.get("/api/v1/director/projects/lantern-quest/timeline")
    assert loaded.json() == saved.json()

    stale = client.put(
        "/api/v1/director/projects/lantern-quest/timeline",
        json={"timeline": timeline, "expected_version": 0, "updated_by": "stale-tab"},
    )
    assert stale.status_code == 409


def test_project_timeline_api_rejects_invalid_timeline_and_unknown_project(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    missing = client.get("/api/v1/director/projects/missing/timeline")
    assert missing.status_code == 404

    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    invalid = client.put(
        "/api/v1/director/projects/lantern-quest/timeline",
        json={
            "timeline": {"id": "bad", "duration_seconds": 1, "unexpected": True},
            "expected_version": 0,
            "updated_by": "studio",
        },
    )
    assert invalid.status_code == 422


def test_approved_draft_compiles_to_ordered_scene_and_action_timeline_events():
    source = make_draft()
    draft = make_draft(
        scenes=[
            source.scenes[0].model_copy(update={
                "actions": [
                    SceneAction(actor_id="courier", motion="walk", duration_seconds=2)
                ]
            }),
            source.scenes[1].model_copy(update={
                "actions": [
                    SceneAction(actor_id="courier", motion="run", duration_seconds=3)
                ]
            }),
        ]
    )
    with pytest.raises(ValueError, match="must be approved"):
        compile_approved_timeline(draft)

    approved = approve_story_draft(
        draft, approved_by="story-editor", confirmation=True
    )
    timeline = compile_approved_timeline(approved)
    assert timeline.duration_seconds == 160
    assert [event.name for event in timeline.events] == [
        "scene.started", "character.action", "scene.started", "character.action"
    ]
    assert [event.time_seconds for event in timeline.events] == [0, 0, 70, 70]
    assert timeline.events[1].payload["motion"] == "walk"
    assert timeline.events[3].payload["motion"] == "run"
    assert [clip.start_seconds for clip in timeline.clips] == [0, 70]
    assert all(clip.clip.duration_seconds in {2, 3} for clip in timeline.clips)
    assert all(
        track.channel.startswith("actor.courier.")
        for clip in timeline.clips
        for track in clip.clip.tracks
    )
    sample = sample_timeline(timeline, 0.5)
    assert sample["channels"]["actor.courier.joint.thigh_l"] == pytest.approx(28)


def test_approved_timeline_schedules_same_actor_actions_sequentially():
    source = make_draft()
    scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(actor_id="courier", motion="walk", duration_seconds=2),
                SceneAction(actor_id="courier", motion="jump", duration_seconds=1),
                SceneAction(actor_id="keeper", motion="wave", duration_seconds=2),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    assert [clip.start_seconds for clip in timeline.clips] == [0, 2, 0]
    assert [clip.id for clip in timeline.clips] == [
        "clip_village_departure_1",
        "clip_village_departure_2",
        "clip_village_departure_3",
    ]
    action_times = [
        event.time_seconds
        for event in timeline.events
        if event.name == "character.action"
    ]
    assert action_times == [0, 2, 0]


def test_approved_timeline_rejects_actor_actions_that_overrun_scene():
    source = make_draft()
    scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(actor_id="courier", motion="walk", duration_seconds=40),
                SceneAction(actor_id="courier", motion="run", duration_seconds=40),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    with pytest.raises(ValueError, match="exceed the available duration"):
        compile_approved_timeline(approved)


def test_compiled_action_clips_drive_only_the_target_character_rig():
    source = make_draft()
    scene_draft = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(actor_id="courier", motion="walk", duration_seconds=2)
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene_draft, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    scene = ScenePreviewRequest(
        id="action_preview",
        title="Action preview",
        characters=[
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="courier", name="Courier"),
                rig=build_default_rig("courier"),
            ),
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="keeper", name="Keeper"),
                rig=build_default_rig("keeper"),
            ),
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=0.5)
    )
    assert frame["channels_by_character"]["courier"]["joint.thigh_l"] == pytest.approx(28)
    assert frame["channels_by_character"]["keeper"] == {}
    assert "data-character-id=\"courier\"" in frame["svg"]
    assert "data-character-id=\"keeper\"" in frame["svg"]


def test_action_targets_compile_to_interpolated_scene_positions():
    source = make_draft()
    scene_draft = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=4,
                    target=Vec2(x=640, y=520),
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene_draft, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    position_clip = next(
        clip for clip in timeline.clips
        if clip.id == "path_village_departure_courier"
    )
    assert position_clip.clip.tracks[0].channel == "actor.courier.position.x"
    midpoint = sample_timeline(timeline, 2)["channels"]["actor.courier.position.x"]
    endpoint = sample_timeline(timeline, 4)["channels"]["actor.courier.position.x"]
    assert midpoint == pytest.approx(320)
    assert endpoint == pytest.approx(640)


def test_scene_renderer_applies_actor_position_tracks_without_moving_other_characters():
    source = make_draft()
    scene_draft = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=2,
                    target=Vec2(x=500, y=430),
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene_draft, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    scene = ScenePreviewRequest(
        id="movement_preview",
        title="Movement preview",
        characters=[
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="courier", name="Courier"),
                rig=build_default_rig("courier"),
            ),
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="keeper", name="Keeper"),
                rig=build_default_rig("keeper"),
            ),
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=1)
    )
    assert frame["character_positions"]["courier"] == {"x": 250, "y": 215}
    assert frame["character_positions"]["keeper"] == {"x": 0, "y": 0}


def test_action_target_position_carries_forward_into_later_scenes():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=3,
                    target=Vec2(x=600, y=480),
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    later_position = sample_timeline(timeline, 71)["channels"]
    assert later_position["actor.courier.position.x"] == pytest.approx(600)
    assert later_position["actor.courier.position.y"] == pytest.approx(480)


def test_action_target_sets_facing_direction_and_renderer_mirrors_character():
    source = make_draft()
    scene_draft = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=2,
                    target=Vec2(x=-400, y=360),
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[scene_draft, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    sample = sample_timeline(timeline, 0)
    assert sample["channels"]["actor.courier.facing"] == pytest.approx(-1)
    sample = sample_timeline(timeline, 2)
    assert sample["channels"]["actor.courier.facing"] == pytest.approx(-1)

    scene = ScenePreviewRequest(
        id="facing_preview",
        title="Facing preview",
        characters=[
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="courier", name="Courier"),
                rig=build_default_rig("courier"),
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=2)
    )
    assert 'data-facing="left"' in frame["svg"]
    assert 'transform="translate(320 0) scale(-1 1)"' in frame["svg"]


def test_character_facing_is_preserved_until_a_later_target_reverses_it():
    source = make_draft()
    first = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=2,
                    target=Vec2(x=-300, y=0),
                )
            ]
        }
    )
    second = source.scenes[1].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                ),
                SceneAction(
                    actor_id="courier",
                    motion="walk",
                    duration_seconds=2,
                    target=Vec2(x=300, y=0),
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first, second]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    before_reverse = sample_timeline(timeline, 70.5)["channels"]
    after_reverse = sample_timeline(timeline, 71)["channels"]
    assert before_reverse["actor.courier.facing"] == pytest.approx(-1)
    assert after_reverse["actor.courier.facing"] == pytest.approx(1)



def test_director_prop_pickup_and_release_update_rendered_hand_attachments():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="point",
                    duration_seconds=2,
                    prop_id="lantern",
                    prop_action="pickup",
                ),
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=2,
                ),
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="release",
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    prop_events = [event for event in timeline.events if event.name.startswith("prop.")]
    assert [(event.name, event.time_seconds) for event in prop_events] == [
        ("prop.picked_up", 0),
        ("prop.released", 5),
    ]

    character = ScenePreviewCharacter(
        definition=CharacterDefinition(id="courier", name="Courier"),
        rig=build_default_rig("courier"),
        prop_definitions={
            "lantern": PropDefinition(id="lantern", name="Lantern", width=18, height=28)
        },
    )
    scene = ScenePreviewRequest(
        id="prop_scene",
        title="Prop interaction",
        characters=[character],
    )
    held_frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=2)
    )
    released_frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=6)
    )
    assert held_frame["held_props_by_actor"] == {"courier": ["lantern"]}
    assert released_frame["held_props_by_actor"] == {}


def test_director_orders_simultaneous_pickup_before_mismatched_release():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="keeper",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="courier_parcel",
                    prop_action="release",
                ),
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="courier_parcel",
                    prop_action="pickup",
                    reach_target=Vec2(x=0, y=0),
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )

    timeline = compile_approved_timeline(approved)
    release = next(event for event in timeline.events if event.name == "prop.released")
    assert release.time_seconds == 1
    assert release.payload["actor_id"] == "courier"
    assert release.payload["socket_id"] == "right_hand"


def test_director_normalizes_release_to_current_prop_holder():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="courier_parcel",
                    prop_action="pickup",
                ),
                SceneAction(
                    actor_id="keeper",
                    motion="idle",
                    duration_seconds=1,
                ),
                SceneAction(
                    actor_id="keeper",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="courier_parcel",
                    prop_action="release",
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )

    timeline = compile_approved_timeline(approved)
    release = next(event for event in timeline.events if event.name == "prop.released")
    assert release.payload["actor_id"] == "courier"
    assert release.payload["socket_id"] == "right_hand"


def test_director_rejects_release_of_a_prop_not_held_by_actor():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="release",
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    with pytest.raises(ValueError, match="do not hold it"):
        compile_approved_timeline(approved)


def test_scene_action_requires_prop_id_for_interaction():
    with pytest.raises(ValidationError, match="prop_id is required"):
        SceneAction(actor_id="courier", motion="idle", prop_action="pickup")



@pytest.mark.parametrize("facing, direction", [("right", 1), ("left", -1)])
def test_throw_compiles_ballistic_prop_tracks_and_renders_free_prop(facing, direction):
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="pickup",
                ),
                SceneAction(
                    actor_id="courier",
                    motion="wave",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="throw",
                    throw_velocity=Vec2(x=300, y=-200),
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    throw_clip = next(
        clip for clip in timeline.clips if clip.id.startswith("throw_lantern_")
    )
    tracks = {track.channel: track for track in throw_clip.clip.tracks}
    assert tracks["prop.lantern.position.x"].keyframes[-1].value == pytest.approx(360)
    assert tracks["prop.lantern.position.y"].keyframes[-1].value == pytest.approx(
        -240 + 0.5 * 520 * 1.2**2
    )
    lantern = PropDefinition(id="lantern", name="Lantern", width=18, height=28)
    courier_rig = build_default_rig("courier")
    scene = ScenePreviewRequest(
        id="throw_preview",
        title="Throw preview",
        characters=[
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="courier", name="Courier"),
                rig=courier_rig,
                facing=facing,
                prop_definitions={"lantern": lantern},
            )
        ],
        loose_props=[
            ScenePreviewProp(
                definition=lantern,
                position=Vec2(x=10, y=20),
            )
        ],
    )
    frame = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=4)
    )
    socket = next(
        item for item in evaluate_sockets(courier_rig) if item.id == "right_hand"
    )
    assert frame["loose_prop_positions"]["lantern"]["x"] == pytest.approx(
        360 + direction * socket.position.x
    )
    assert frame["loose_prop_positions"]["lantern"]["y"] == pytest.approx(
        -240 + 0.5 * 520 * 1.2**2 + socket.position.y
    )
    assert 'data-prop-id="lantern"' in frame["svg"]

    floor_scene = scene.model_copy(update={"ground_y": 100})
    landed = render_scene_frame(
        SceneFrameRequest(scene=floor_scene, timeline=timeline, time_seconds=4)
    )
    assert landed["loose_prop_positions"]["lantern"]["y"] == pytest.approx(
        100 - lantern.height / 2
    )


def test_director_pickup_reaches_target_before_contact_and_attachment():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="point",
                    duration_seconds=2,
                    prop_id="lantern",
                    prop_action="pickup",
                    prop_socket_id="right_hand",
                    reach_target=Vec2(x=50, y=-20),
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    pickup = next(event for event in timeline.events if event.name == "prop.picked_up")
    assert pickup.time_seconds == pytest.approx(2)

    character = ScenePreviewCharacter(
        definition=CharacterDefinition(id="courier", name="Courier"),
        rig=build_default_rig("courier"),
        prop_definitions={
            "lantern": PropDefinition(id="lantern", name="Lantern", width=18, height=28)
        },
    )
    scene = ScenePreviewRequest(
        id="reach_scene",
        title="Reach before pickup",
        characters=[character],
        loose_props=[
            ScenePreviewProp(
                definition=PropDefinition(
                    id="lantern", name="Lantern", width=18, height=28
                ),
                position=Vec2(x=10, y=20),
            )
        ],
    )
    halfway = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=1)
    )
    contact = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=2)
    )
    assert halfway["channels_by_character"]["courier"][
        "ik.director_right_hand.x"
    ] == pytest.approx(25)
    assert halfway["channels_by_character"]["courier"][
        "ik.director_right_hand.y"
    ] == pytest.approx(-10)
    assert halfway["held_props_by_actor"] == {}
    assert halfway["loose_prop_positions"]["lantern"] != {"x": 10.0, "y": 20.0}
    assert contact["held_props_by_actor"] == {"courier": ["lantern"]}
    assert halfway["svg"] != contact["svg"]


def test_reach_target_is_rejected_for_non_pickup_actions():
    with pytest.raises(ValidationError, match="only valid for pickup"):
        SceneAction(
            actor_id="courier",
            motion="idle",
            duration_seconds=1,
            reach_target=Vec2(x=30, y=-10),
        )

def test_director_pickup_selects_named_grip_pose_until_release():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="pickup",
                    prop_grip_pose_id="lantern_grip",
                ),
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="release",
                ),
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    character = ScenePreviewCharacter(
        definition=CharacterDefinition(id="courier", name="Courier"),
        rig=build_default_rig("courier"),
        prop_definitions={
            "lantern": PropDefinition(id="lantern", name="Lantern", width=18, height=28)
        },
        grip_pose_library={
            "lantern_grip": GripPose(id="lantern_grip", wrist_angle_degrees=35),
        },
    )
    scene = ScenePreviewRequest(
        id="grip_scene",
        title="Named grip pose",
        characters=[character],
    )
    held = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=1.5)
    )
    released = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=2)
    )
    assert held["held_props_by_actor"] == {"courier": ["lantern"]}
    assert 'data-grip="lantern_grip"' in held["svg"]
    assert 'data-grip="lantern_grip"' not in released["svg"]


def test_director_rejects_unknown_grip_pose_on_pickup():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="pickup",
                    prop_grip_pose_id="missing_grip",
                )
            ]
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    scene = ScenePreviewRequest(
        id="missing_grip_scene",
        title="Unknown grip",
        characters=[
            ScenePreviewCharacter(
                definition=CharacterDefinition(id="courier", name="Courier"),
                rig=build_default_rig("courier"),
                prop_definitions={
                    "lantern": PropDefinition(
                        id="lantern", name="Lantern", width=18, height=28
                    )
                },
            )
        ],
    )
    with pytest.raises(ValueError, match="no grip pose 'missing_grip'"):
        render_scene_frame(
            SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=0.5)
        )



def test_project_timeline_revision_api_lists_and_restores_snapshots(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    base = "/api/v1/director/projects/lantern-quest/timeline"
    first = {
        "id": "first_timeline",
        "duration_seconds": 3,
        "events": [{"id": "start", "time_seconds": 1, "name": "scene.start"}],
    }
    second = {
        "id": "second_timeline",
        "duration_seconds": 4,
        "events": [{"id": "impact", "time_seconds": 2, "name": "scene.impact"}],
    }
    assert client.put(
        base, json={"timeline": first, "expected_version": 0, "updated_by": "animator"}
    ).status_code == 200
    assert client.put(
        base, json={"timeline": second, "expected_version": 1, "updated_by": "animator"}
    ).status_code == 200

    history = client.get(base + "/revisions")
    assert history.status_code == 200
    assert [item["version"] for item in history.json()["revisions"]] == [2, 1]
    assert history.json()["revisions"][0]["actor"] == "animator"

    restored = client.post(
        base + "/restore",
        json={"source_version": 1, "expected_version": 2, "restored_by": "reviewer"},
    )
    assert restored.status_code == 200
    assert restored.json()["version"] == 3
    assert restored.json()["timeline"]["id"] == "first_timeline"

    stale = client.post(
        base + "/restore",
        json={"source_version": 2, "expected_version": 2, "restored_by": "reviewer"},
    )
    assert stale.status_code == 409


def test_project_timeline_revision_api_allows_restore_after_approval(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-key")
    base = "/api/v1/director/projects/lantern-quest"
    assert client.get(base + "/timeline/revisions").status_code == 404
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    timeline = {
        "id": "locked_timeline",
        "duration_seconds": 2,
    }
    assert client.put(
        base + "/timeline",
        json={"timeline": timeline, "expected_version": 0, "updated_by": "animator"},
    ).status_code == 200
    approved = client.post(
        base + "/approve",
        headers={"X-StoryRig-Approval-Key": "test-key"},
        json={"expected_version": 1, "approved_by": "reviewer", "confirmation": True},
    )
    assert approved.status_code == 200
    locked = client.post(
        base + "/timeline/restore",
        json={"source_version": 1, "expected_version": 1, "restored_by": "reviewer"},
    )
    assert locked.status_code == 200
    assert locked.json()["version"] == 2


def test_scene_action_schema_constrains_motion_and_preserves_acting_description():
    from storyrig.core.catalog import MOTIONS

    schema = StoryDraft.model_json_schema()
    action_schema = schema["$defs"]["SceneAction"]
    motion_schema = action_schema["properties"]["motion"]
    assert set(motion_schema["enum"]) == set(MOTIONS)

    action = SceneAction(
        actor_id="courier",
        motion="point",
        description="Slowly raise one hand and trace the constellation.",
    )
    assert action.motion == "point"
    assert action.description == "Slowly raise one hand and trace the constellation."

    with pytest.raises(ValidationError, match="Input should be"):
        SceneAction(
            actor_id="courier",
            motion="Slowly raise one hand and trace the constellation.",
        )



def test_prop_handover_transfers_ownership_and_rendered_attachment():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "starting_positions": {
                "courier": Vec2(x=0, y=0),
                "keeper": Vec2(x=220, y=0),
            },
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="pickup",
                ),
                SceneAction(
                    actor_id="courier",
                    motion="reach",
                    duration_seconds=2,
                    prop_id="lantern",
                    prop_action="handover",
                    target_actor_id="keeper",
                    handover_socket_id="right_hand",
                    handover_grip_pose_id="lantern_receive",
                    handover_reach_target=Vec2(x=-28, y=12),
                ),
            ],
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    timeline = compile_approved_timeline(approved)
    handover = next(event for event in timeline.events if event.name == "prop.handed_over")
    assert handover.time_seconds == pytest.approx(3)
    assert handover.payload["actor_id"] == "courier"
    assert handover.payload["to_actor_id"] == "keeper"
    midpoint = sample_timeline(timeline, 2)["channels"]
    assert midpoint["actor.keeper.ik.director_right_hand.x"] == pytest.approx(-14)
    assert midpoint["actor.keeper.ik.director_right_hand.y"] == pytest.approx(6)
    endpoint = sample_timeline(timeline, 3)["channels"]
    assert endpoint["actor.keeper.ik.director_right_hand.x"] == pytest.approx(-28)
    assert endpoint["actor.keeper.ik.director_right_hand.y"] == pytest.approx(12)

    lantern = PropDefinition(id="lantern", name="Lantern", width=18, height=28)
    courier = ScenePreviewCharacter(
        definition=CharacterDefinition(id="courier", name="Courier"),
        rig=build_default_rig("courier"),
        prop_definitions={"lantern": lantern},
        prop_attachments=[
            PropAttachment(
                prop_id="lantern",
                socket_id="right_hand",
                offset=Vec2(x=8, y=-3),
                angle_degrees=12,
            )
        ],
    )
    keeper = ScenePreviewCharacter(
        definition=CharacterDefinition(id="keeper", name="Keeper"),
        rig=build_default_rig("keeper"),
        grip_pose_library={
            "lantern_receive": GripPose(
                id="lantern_receive", wrist_angle_degrees=25
            )
        },
    )
    scene = ScenePreviewRequest(
        id="handover_preview",
        title="Lantern handover",
        characters=[courier, keeper],
    )
    before = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=2.999999)
    )
    after = render_scene_frame(
        SceneFrameRequest(scene=scene, timeline=timeline, time_seconds=3)
    )
    assert before["held_props_by_actor"] == {"courier": ["lantern"]}
    assert after["held_props_by_actor"] == {"keeper": ["lantern"]}
    assert 'data-grip="lantern_receive"' in after["svg"]

    def rendered_prop_position(svg_text, actor_id):
        root = ET.fromstring(svg_text)
        character_svg = root.find(f".//*[@data-character-id='{actor_id}']")
        prop = character_svg.find(".//*[@data-prop-id='lantern']")
        character_x = float(character_svg.attrib["x"])
        character_y = float(character_svg.attrib["y"])
        match = re.search(r"translate\(([-0-9.]+) ([-0-9.]+)\)", prop.attrib["transform"])
        assert match is not None
        local_x = float(match.group(1))
        if character_svg.attrib["data-facing"] == "left":
            local_x = 320 - local_x
        return (
            character_x + local_x,
            character_y + float(match.group(2)),
        )

    before_position = rendered_prop_position(before["svg"], "courier")
    after_position = rendered_prop_position(after["svg"], "keeper")
    assert after_position == pytest.approx(before_position, abs=0.1)


def test_handover_reach_target_is_only_valid_for_handover_actions():
    with pytest.raises(ValidationError, match="only valid for handover actions"):
        SceneAction(
            actor_id="courier",
            motion="reach",
            handover_reach_target=Vec2(x=-20, y=8),
        )


def test_prop_handover_requires_a_different_target_actor():
    with pytest.raises(ValidationError, match="requires target_actor_id"):
        SceneAction(
            actor_id="courier",
            motion="reach",
            prop_id="lantern",
            prop_action="handover",
        )


def test_prop_handover_rejects_an_actor_who_does_not_hold_the_prop():
    source = make_draft()
    first_scene = source.scenes[0].model_copy(
        update={
            "starting_positions": {
                "courier": Vec2(x=0, y=0),
                "keeper": Vec2(x=220, y=0),
            },
            "actions": [
                SceneAction(
                    actor_id="courier",
                    motion="idle",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="pickup",
                ),
                SceneAction(
                    actor_id="keeper",
                    motion="reach",
                    duration_seconds=1,
                    prop_id="lantern",
                    prop_action="handover",
                    target_actor_id="courier",
                ),
            ],
        }
    )
    approved = approve_story_draft(
        make_draft(scenes=[first_scene, source.scenes[1]]),
        approved_by="story-editor",
        confirmation=True,
    )
    with pytest.raises(ValueError, match="do not hold it"):
        compile_approved_timeline(approved)



def test_stored_project_approval_includes_saved_dialogue_viseme_clips(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "viseme-test-key")
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    created = client.post("/api/v1/director/projects", json=payload)
    assert created.status_code == 201

    dialogue = DialogueTrack(
        id="dialogue",
        duration_seconds=10,
        speakers=[DialogueSpeaker(id="courier", voice_id="test-voice")],
        cues=[
            DialogueCue(
                id="greeting",
                speaker_id="courier",
                text="Hello!",
                start_seconds=2,
                end_seconds=4,
            )
        ],
    )
    saved = client.put(
        "/api/v1/director/projects/lantern-quest/dialogue",
        json={
            "track": dialogue.model_dump(mode="json"),
            "expected_version": 0,
            "updated_by": "editor",
        },
    )
    assert saved.status_code == 200

    approved = client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"X-StoryRig-Approval-Key": "viseme-test-key"},
        json={
            "expected_version": 1,
            "approved_by": "reviewer",
            "confirmation": True,
        },
    )
    assert approved.status_code == 200
    viseme_clips = [
        item for item in approved.json()["timeline"]["clips"]
        if item["id"] == "viseme_greeting"
    ]
    assert len(viseme_clips) == 1
    assert viseme_clips[0]["start_seconds"] == 2
    assert {
        track["channel"] for track in viseme_clips[0]["clip"]["tracks"]
    } == {
        "actor.courier.face.mouth_open",
        "actor.courier.face.mouth_round",
        "actor.courier.face.mouth_width",
    }


def test_new_director_motions_compile_into_actor_scoped_timeline_clips():
    draft = make_draft(
        scenes=[
            make_draft().scenes[0].model_copy(
                update={
                    "actions": [
                        SceneAction(
                            actor_id="courier",
                            motion="kneel",
                            duration_seconds=2,
                        ),
                        SceneAction(
                            actor_id="courier",
                            motion="nod",
                            duration_seconds=1,
                        ),
                    ]
                }
            ),
            make_draft().scenes[1],
        ]
    )
    approved = approve_story_draft(
        draft, approved_by="reviewer", confirmation=True
    )
    timeline = compile_approved_timeline(approved)
    motion_clips = [
        placement.clip
        for placement in timeline.clips
        if placement.id in {"clip_village_departure_1", "clip_village_departure_2"}
    ]
    assert len(motion_clips) == 2
    kneel_channels = {track.channel for track in motion_clips[0].tracks}
    nod_channels = {track.channel for track in motion_clips[1].tracks}
    assert "actor.courier.joint.thigh_l" in kneel_channels
    assert "actor.courier.joint.shin_l" in kneel_channels
    assert "actor.courier.joint.torso" in nod_channels


def test_provider_action_fields_are_normalized_without_losing_intended_interactions():
    brief = make_brief()
    payload = make_draft().model_dump(mode="json")
    payload["scenes"][0]["starting_positions"] = {
        "courier": {"x": 100, "y": 500},
        "keeper": {"x": 500, "y": 500},
    }
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier",
            "motion": "walk",
            "target_actor_id": "keeper",
            "target": {"x": 300, "y": 0},
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "prop_id": "lantern",
            "prop_action": "pickup",
            "start_seconds": 0,
        },
        {
            "actor_id": "courier",
            "motion": "walk",
            "prop_id": "lantern",
            "prop_action": "handover",
            "start_seconds": 1,
            "target_actor_id": "keeper",
            "handover_reach_target": None,
            "reach_target": {"x": 74, "y": 34},
        },
        {
            "actor_id": "courier",
            "motion": "walk",
            "reach_target": {"x": 30, "y": -10},
        },
    ]

    draft = generate_story_draft(brief, FakeProvider(payload))
    actions = draft.scenes[0].actions

    assert actions[0].target_actor_id == "keeper"
    assert actions[0].target is None
    assert actions[2].prop_action == "handover"
    assert actions[2].handover_reach_target == Vec2(x=74, y=34)
    assert actions[2].reach_target is None
    assert actions[3].reach_target is None


def test_provider_pickup_reach_target_is_preserved():
    brief = make_brief()
    payload = make_draft().model_dump(mode="json")
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier",
            "motion": "walk",
            "prop_id": "lantern",
            "prop_action": "pickup",
            "reach_target": {"x": 30, "y": -10},
        }
    ]

    draft = generate_story_draft(brief, FakeProvider(payload))

    assert draft.scenes[0].actions[0].reach_target == Vec2(x=30, y=-10)



def test_local_same_origin_studio_can_approve_without_api_key(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.delenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", raising=False)
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201

    local_client = TestClient(
        app,
        base_url="http://127.0.0.1:4310",
        client=("127.0.0.1", 43100),
    )
    approved = local_client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"Origin": "http://127.0.0.1:4310"},
        json={
            "expected_version": 1,
            "approved_by": "local-studio-user",
            "confirmation": True,
        },
    )
    assert approved.status_code == 200
    assert approved.json()["project"]["status"] == "approved"


def test_director_approval_does_not_allow_remote_or_cross_origin_bypass(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.delenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", raising=False)
    payload = {"brief": make_brief().model_dump(), "draft": make_draft().model_dump()}
    assert client.post("/api/v1/director/projects", json=payload).status_code == 201
    body = {
        "expected_version": 1,
        "approved_by": "untrusted-client",
        "confirmation": True,
    }

    remote_client = TestClient(
        app,
        base_url="http://127.0.0.1:4310",
        client=("192.0.2.10", 43100),
    )
    remote = remote_client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"Origin": "http://127.0.0.1:4310"},
        json=body,
    )
    cross_origin = TestClient(
        app,
        base_url="http://127.0.0.1:4310",
        client=("127.0.0.1", 43100),
    ).post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"Origin": "http://evil.example"},
        json=body,
    )
    dns_rebinding_client = TestClient(
        app,
        base_url="http://attacker.example:4310",
        client=("127.0.0.1", 43100),
    )
    dns_rebinding = dns_rebinding_client.post(
        "/api/v1/director/projects/lantern-quest/approve",
        headers={"Origin": "http://attacker.example:4310"},
        json=body,
    )
    assert remote.status_code == 503
    assert cross_origin.status_code == 503
    assert dns_rebinding.status_code == 503
    current = client.get("/api/v1/director/projects/lantern-quest").json()["project"]
    assert current["status"] == "pending_approval"



def test_director_scene_validates_prop_timeline_cast_and_duration() -> None:
    from storyrig.animation.prop_interactions import (
        PropInteractionEvent,
        PropInteractionTimeline,
    )

    timeline = PropInteractionTimeline(
        id="lantern_carry",
        prop_id="lantern",
        duration_seconds=8,
        events=[
            PropInteractionEvent(
                id="take_lantern",
                time_seconds=1,
                action="pickup",
                actor_id="courier",
                socket_id="right_hand",
            ),
            PropInteractionEvent(
                id="handover",
                time_seconds=4,
                action="handover",
                actor_id="courier",
                target_actor_id="keeper",
                socket_id="left_hand",
            ),
        ],
    )
    scene = DirectorSceneDraft(
        scene_id="lantern_scene",
        title="Lantern handoff",
        summary="The courier passes the lantern to the keeper.",
        dramatic_purpose="Transfer the important object.",
        duration_seconds=10,
        character_ids=["courier", "keeper"],
        prop_interactions=[timeline],
    )
    assert scene.prop_interactions == [timeline]

    with pytest.raises(ValidationError, match="must be present in the scene cast"):
        DirectorSceneDraft(
            scene_id="bad_prop_actor",
            title="Invalid prop actor",
            summary="A prop event references an absent actor.",
            dramatic_purpose="Reject invalid actor references.",
            duration_seconds=10,
            character_ids=["courier"],
            prop_interactions=[timeline],
        )

    with pytest.raises(ValidationError, match="exceeds its scene duration"):
        DirectorSceneDraft(
            scene_id="long_prop_timeline",
            title="Long prop timeline",
            summary="The timeline exceeds the scene.",
            dramatic_purpose="Reject invalid timeline duration.",
            duration_seconds=5,
            character_ids=["courier", "keeper"],
            prop_interactions=[timeline],
        )



def test_provider_normalizes_bare_charai_action_names_and_prop_shorthand():
    payload = make_draft().model_dump()
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier",
            "motion": "idle",
            "start_seconds": 0,
            "prop_id": "lantern",
            "prop_action": "pickup",
        },
        {
            "actor_id": "courier",
            "motion": "run",
            "charai_action": "run",
            "approach_distance": 0,
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "charai_action": "sigh",
            "approach_distance": 0,
        },
        {
            "actor_id": "courier",
            "motion": "recoil",
            "charai_action": "gasp",
        },
        {
            "actor_id": "courier",
            "motion": "nod",
            "charai_action": "nod",
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "charai_action": "putdown",
            "prop_id": "lantern",
            "prop_grip_pose_id": "right_hand_hold",
        },
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    actions = draft.scenes[0].actions

    assert [item.charai_action for item in actions[1:5]] == [
        "run()",
        "sigh()",
        "gasp()",
        "nod()",
    ]
    assert actions[1].approach_distance == 80
    assert actions[2].approach_distance == 80
    assert actions[5].charai_action is None
    assert actions[5].prop_action == "release"
    assert actions[5].prop_grip_pose_id is None


def test_provider_trims_prop_interaction_timeline_to_scene_duration():
    payload = make_draft().model_dump()
    payload["scenes"][0]["duration_seconds"] = 10
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "parcel_interaction_history",
            "prop_id": "parcel",
            "duration_seconds": 17.7,
            "events": [
                {
                    "id": "pickup",
                    "time_seconds": 2,
                    "action": "pickup",
                    "actor_id": "courier",
                    "socket_id": "right_hand",
                },
                {
                    "id": "late_drop",
                    "time_seconds": 17.7,
                    "action": "drop",
                    "actor_id": "courier",
                },
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    timeline = draft.scenes[0].prop_interactions[0]

    assert timeline.duration_seconds == 10
    assert [(event.id, event.time_seconds) for event in timeline.events] == [
        ("pickup", 2),
    ]


def test_provider_replays_prop_timeline_events_chronologically():
    payload = make_draft().model_dump()
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "parcel_handoff",
            "prop_id": "parcel",
            "duration_seconds": 20,
            "events": [
                {
                    "id": "drop",
                    "time_seconds": 8,
                    "action": "drop",
                    "actor_id": "keeper",
                },
                {
                    "id": "handover",
                    "time_seconds": 4,
                    "action": "handover",
                    "actor_id": "keeper",
                    "target_actor_id": "keeper",
                    "socket_id": "left_hand",
                },
                {
                    "id": "pickup",
                    "time_seconds": 1,
                    "action": "pickup",
                    "actor_id": "courier",
                    "socket_id": "right_hand",
                },
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    events = draft.scenes[0].prop_interactions[0].events

    assert [(event.id, event.action, event.actor_id) for event in events] == [
        ("pickup", "pickup", "courier"),
        ("handover", "handover", "courier"),
        ("drop", "drop", "keeper"),
    ]


def test_provider_normalizes_prop_drop_to_current_holder():
    payload = make_draft().model_dump()
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "lantern_handoff",
            "prop_id": "lantern",
            "duration_seconds": 20,
            "events": [
                {
                    "id": "pickup",
                    "time_seconds": 1,
                    "action": "pickup",
                    "actor_id": "courier",
                    "socket_id": "right_hand",
                },
                {
                    "id": "drop",
                    "time_seconds": 8,
                    "action": "drop",
                    "actor_id": "keeper",
                },
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    events = draft.scenes[0].prop_interactions[0].events
    assert [(event.action, event.actor_id) for event in events] == [
        ("pickup", "courier"),
        ("drop", "courier"),
    ]


def test_provider_normalizes_prop_use_to_current_holder():
    payload = make_draft().model_dump()
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "parcel_usage",
            "prop_id": "parcel",
            "duration_seconds": 20,
            "events": [
                {
                    "id": "pickup",
                    "time_seconds": 1,
                    "action": "pickup",
                    "actor_id": "courier",
                    "socket_id": "right_hand",
                },
                {
                    "id": "use",
                    "time_seconds": 4,
                    "action": "use",
                    "actor_id": "keeper",
                },
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    events = draft.scenes[0].prop_interactions[0].events

    assert [(event.action, event.actor_id) for event in events] == [
        ("pickup", "courier"),
        ("use", "courier"),
    ]


def test_provider_normalizes_handover_source_to_current_holder():
    payload = make_draft().model_dump()
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "parcel_handover",
            "prop_id": "parcel",
            "duration_seconds": 20,
            "events": [
                {
                    "id": "pickup",
                    "time_seconds": 1,
                    "action": "pickup",
                    "actor_id": "courier",
                    "socket_id": "right_hand",
                },
                {
                    "id": "handover",
                    "time_seconds": 4,
                    "action": "handover",
                    "actor_id": "keeper",
                    "target_actor_id": "keeper",
                    "socket_id": "left_hand",
                },
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    events = draft.scenes[0].prop_interactions[0].events

    assert [(event.action, event.actor_id) for event in events] == [
        ("pickup", "courier"),
        ("handover", "courier"),
    ]


def test_provider_removes_drop_event_when_prop_is_already_grounded():
    payload = make_draft().model_dump()
    payload["scenes"][0]["prop_interactions"] = [
        {
            "id": "already_grounded",
            "prop_id": "lantern",
            "duration_seconds": 20,
            "events": [
                {
                    "id": "drop",
                    "time_seconds": 8,
                    "action": "drop",
                    "actor_id": "courier",
                }
            ],
        }
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    assert draft.scenes[0].prop_interactions[0].events == []



def test_provider_maps_unsupported_charai_actions_to_native_storyrig_motions():
    payload = make_draft().model_dump()
    payload["scenes"][0]["starting_positions"] = {
        "courier": {"x": 100, "y": 500},
        "keeper": {"x": 500, "y": 500},
    }
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier",
            "motion": "idle",
            "prop_id": "lantern",
            "prop_action": "pickup",
            "start_seconds": 0,
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "charai_action": "smile",
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "charai_action": "sit",
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "charai_action": "give",
            "prop_id": "lantern",
            "target_actor_id": "keeper",
            "start_seconds": 1,
        },
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    actions = draft.scenes[0].actions

    assert [(item.motion, item.charai_action) for item in actions[1:]] == [
        ("happy", None),
        ("idle", "sit(on=chair)"),
        ("idle", None),
    ]
    assert actions[3].prop_action == "handover"


def test_provider_reconciles_action_release_to_actual_prop_holder():
    payload = make_draft().model_dump()
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier",
            "motion": "idle",
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "pickup",
        },
        {
            "actor_id": "keeper",
            "motion": "idle",
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "release",
        },
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    pickup, release = draft.scenes[0].actions

    assert pickup.prop_actor_id == "courier"
    assert release.actor_id == "keeper"
    assert release.prop_actor_id == "courier"
    approved = approve_story_draft(
        draft, approved_by="story-editor", confirmation=True
    )
    prop_event = next(
        event for event in compile_approved_timeline(approved).events
        if event.name == "prop.released"
    )
    assert prop_event.payload["actor_id"] == "courier"


def test_provider_removes_action_release_without_prior_pickup():
    payload = make_draft().model_dump()
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "keeper",
            "motion": "idle",
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "release",
        },
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))

    assert draft.scenes[0].actions[0].prop_action is None



def test_provider_replays_action_prop_ownership_chronologically_without_reordering_actions():
    payload = make_draft().model_dump()
    payload["scenes"][0]["character_ids"].append("arjun")
    payload["scenes"][0]["starting_positions"]["keeper"] = {"x": 500, "y": 500}
    payload["scenes"][0]["starting_positions"]["arjun"] = {"x": 700, "y": 500}
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "keeper",
            "motion": "idle",
            "start_seconds": 8,
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "release",
        },
        {
            "actor_id": "keeper",
            "motion": "idle",
            "start_seconds": 4,
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "handover",
            "target_actor_id": "arjun",
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "start_seconds": 2,
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "pickup",
        },
    ]

    brief = make_brief()
    brief.cast_ids.append("arjun")
    draft = generate_story_draft(brief, FakeProvider(payload))
    release, handover, pickup = draft.scenes[0].actions

    # Per-actor actions remain sequential in authored order. The release is
    # therefore scheduled before the handover and must not borrow its holder.
    assert release.prop_actor_id == "courier"
    assert handover.prop_action is None
    assert pickup.prop_actor_id == "courier"


def test_provider_processes_pickup_before_release_at_equal_timestamp():
    payload = make_draft().model_dump()
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "keeper",
            "motion": "idle",
            "start_seconds": 2,
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "release",
        },
        {
            "actor_id": "courier",
            "motion": "idle",
            "start_seconds": 2,
            "duration_seconds": 1,
            "prop_id": "sealed_courier_package",
            "prop_action": "pickup",
        },
    ]

    draft = generate_story_draft(make_brief(), FakeProvider(payload))
    release, pickup = draft.scenes[0].actions

    assert release.prop_action == "release"
    assert release.prop_actor_id == "courier"
    assert pickup.prop_actor_id == "courier"



def test_provider_and_compiler_share_effective_prop_action_timing():
    payload = make_draft().model_dump()
    payload["scenes"][0]["character_ids"].append("arjun")
    payload["scenes"][0]["actions"] = [
        {
            "actor_id": "courier", "motion": "idle", "start_seconds": 2,
            "duration_seconds": 1, "prop_id": "sealed_courier_package",
            "prop_action": "pickup",
        },
        {
            "actor_id": "keeper", "motion": "idle", "start_seconds": 4,
            "duration_seconds": 1, "prop_id": "sealed_courier_package",
            "prop_action": "handover", "target_actor_id": "arjun",
        },
        {
            "actor_id": "keeper", "motion": "idle", "start_seconds": 8,
            "duration_seconds": 1, "prop_id": "sealed_courier_package",
            "prop_action": "release",
        },
    ]
    brief = make_brief()
    brief.cast_ids.append("arjun")
    draft = generate_story_draft(brief, FakeProvider(payload))
    assert draft.scenes[0].actions[1].prop_actor_id == "courier"
    assert draft.scenes[0].actions[2].prop_actor_id == "arjun"

    approved = approve_story_draft(
        draft, approved_by="story-editor", confirmation=True
    )
    prop_events = [
        event for event in compile_approved_timeline(approved).events
        if event.name.startswith("prop.")
    ]
    assert [(event.name, event.time_seconds) for event in prop_events] == [
        ("prop.picked_up", 2),
        ("prop.handed_over", 5),
        ("prop.released", 9),
    ]
