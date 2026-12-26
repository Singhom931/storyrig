import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.api.app import app
from storyrig.core.models import SceneAction
from storyrig.core.story_parser import StoryTextParseRequest, parse_story_text

client = TestClient(app)


def make_request(**overrides):
    values = {
        "story_text": (
            "Mira leaves the village carrying a sealed letter. "
            "At the old bridge, Mira discovers the river has risen. "
            "She chooses a dangerous mountain path and reaches the watchtower."
        ),
        "story_id": "mira-journey",
        "title": "Mira's Journey",
        "genre": "adventure",
        "tone": "hopeful",
        "target_duration_seconds": 90,
        "desired_scene_count": 3,
        "cast_ids": ["mira", "keeper"],
        "location_ids": ["village", "bridge", "watchtower"],
    }
    values.update(overrides)
    return StoryTextParseRequest(**values)


def test_story_text_parser_creates_exact_scene_count_and_duration():
    brief, draft, notes = parse_story_text(make_request())
    assert brief.story_id == draft.story_id == "mira-journey"
    assert brief.desired_scene_count == len(draft.scenes) == 3
    assert sum(scene.duration_seconds for scene in draft.scenes) == 90
    assert all(scene.character_ids for scene in draft.scenes)
    assert all(scene.location_id in brief.location_ids for scene in draft.scenes)
    assert draft.approval_status == "pending_approval"
    assert any("deterministic" in note for note in notes)


def test_story_text_parser_uses_explicit_character_and_location_mentions():
    request = make_request(
        story_text=(
            "Mira waits in village. Keeper gives a map at bridge. "
            "Mira reaches watchtower."
        )
    )
    _, draft, _ = parse_story_text(request)
    assert draft.scenes[0].character_ids == ["mira"]
    assert draft.scenes[0].location_id == "village"
    assert draft.scenes[1].character_ids == ["keeper"]
    assert draft.scenes[1].location_id == "bridge"


def test_story_text_parser_falls_back_to_first_cast_and_ordered_locations():
    request = make_request(
        story_text="A traveler starts. A storm arrives. The journey ends.",
        cast_ids=["hero"],
        location_ids=["start", "storm", "end"],
    )
    _, draft, notes = parse_story_text(request)
    assert [scene.character_ids for scene in draft.scenes] == [["hero"]] * 3
    assert [scene.location_id for scene in draft.scenes] == ["start", "storm", "end"]
    assert any("placeholder" in note for note in notes)


def test_story_text_parser_rejects_impossible_scene_duration_and_too_few_words():
    with pytest.raises(ValidationError, match="at least one second per scene"):
        make_request(target_duration_seconds=5, desired_scene_count=6)
    with pytest.raises(ValidationError, match="at least one word per requested scene"):
        make_request(
            story_text="Only two words here today",
            target_duration_seconds=6,
            desired_scene_count=6,
        )


def test_story_text_parse_api_returns_unapproved_editable_outline():
    response = client.post(
        "/api/v1/director/brief/parse",
        json=make_request().model_dump(),
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["parser"]["mode"] == "deterministic_heuristic"
    assert payload["approval_required"] is True
    assert payload["draft"]["approval_status"] == "pending_approval"
    assert len(payload["draft"]["scenes"]) == 3


def test_story_text_parse_api_rejects_extra_fields():
    payload = make_request().model_dump()
    payload["execute"] = "ignore approval"
    response = client.post("/api/v1/director/brief/parse", json=payload)
    assert response.status_code == 422




def continuity_fixtures(**overrides):
    values = {
        "story_text": (
            "Courier enters village. Keeper waits at ridge. "
            "Courier returns to harbor."
        ),
        "cast_ids": ["courier", "keeper", "scout"],
        "location_ids": ["village", "ridge", "harbor", "citadel"],
    }
    values.update(overrides)
    request = make_request(**values)
    return parse_story_text(request)[:2]


def test_continuity_validator_flags_unused_cast_and_locations():
    from storyrig.core.director import validate_story_continuity

    brief, draft = continuity_fixtures()
    # Keep the third cast member and fourth location in the brief but unused.
    report = validate_story_continuity(brief, draft)
    assert report.valid is True
    codes = {issue.code for issue in report.warnings}
    assert "unused_cast_member" in codes
    assert "unused_location" in codes


def test_continuity_api_reports_reference_errors_and_keeps_approval_pending():
    brief, draft = continuity_fixtures()
    payload = draft.model_dump()
    payload["scenes"][0]["character_ids"] = ["unknown"]
    response = client.post(
        "/api/v1/director/drafts/continuity",
        json={"brief": brief.model_dump(), "draft": payload},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["valid"] is False
    assert result["approval_required"] is True
    assert any(item["code"] == "draft_reference_error" for item in result["errors"])


def test_continuity_validator_flags_character_reentry_between_scenes():
    from storyrig.core.director import validate_story_continuity

    brief, draft = continuity_fixtures(cast_ids=["courier", "keeper"])
    middle = draft.scenes[1].model_copy(update={"character_ids": ["keeper"]})
    returned = draft.scenes[2].model_copy(update={"character_ids": ["courier"]})
    draft = draft.model_copy(
        update={"scenes": [draft.scenes[0], middle, returned]}
    )
    report = validate_story_continuity(brief, draft)
    assert any(issue.code == "character_reentry" for issue in report.warnings)



def test_story_text_parser_assigns_structured_actions_from_explicit_verbs():
    request = make_request(
        story_text=(
            "Mira walks through village. Keeper waves at bridge. "
            "Mira runs toward watchtower."
        ),
        cast_ids=["mira", "keeper"],
        location_ids=["village", "bridge", "watchtower"],
    )
    _, draft, _ = parse_story_text(request)
    assert [scene.actions[0].motion for scene in draft.scenes] == [
        "walk", "wave", "run"
    ]
    assert [scene.actions[0].actor_id for scene in draft.scenes] == [
        "mira", "keeper", "mira"
    ]


def test_story_draft_validation_rejects_actions_for_absent_actors_and_unknown_motion():
    from storyrig.core.director import validate_story_draft

    brief, draft, _ = parse_story_text(make_request())
    invalid_action = SceneAction.model_construct(
        actor_id="not_in_scene", motion="teleport", duration_seconds=1
    )
    first = draft.scenes[0].model_copy(update={"actions": [invalid_action]})
    invalid = draft.model_copy(update={"scenes": [first, *draft.scenes[1:]]})
    errors = validate_story_draft(brief, invalid)
    assert any("not assigned to the scene" in error for error in errors)
    assert any("unknown motion" in error for error in errors)
