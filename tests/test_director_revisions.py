import pytest
from pydantic import ValidationError

from storyrig.api import revisions as revisions_api
from storyrig.api.revisions import (
    DirectorRevisionPlan,
    RevisionApprovalRequest,
    RevisionPlanRequest,
    _project_snapshot,
    _validate_target_references,
    approve_project_revision,
    plan_project_revision,
)
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.revision_store import RevisionPlanStore
from storyrig.core.world import (
    WorldDefinition,
    WorldLocation,
    WorldRegion,
    WorldSceneDefinition,
)
from storyrig.core.world_store import WorldDefinitionStore


def test_revision_plan_accepts_ordered_targeted_operations():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Update the forest and then revise its lighting.",
            "operations": [
                {
                    "id": "add_fog",
                    "kind": "scene.environment",
                    "target_ids": ["forest_scene"],
                    "instruction": "Add low-lying fog.",
                    "rationale": "Create the requested atmosphere.",
                    "dependencies": [],
                    "environment": {"background_color": "#223344"},
                },
                {
                    "id": "adjust_camera",
                    "kind": "camera.edit",
                    "target_ids": ["forest_scene"],
                    "instruction": "Keep the fog bank inside frame.",
                    "rationale": "Preserve readability after the environment change.",
                    "dependencies": ["add_fog"],
                    "camera": {"camera_zoom": 1.1},
                },
            ],
            "preserve": ["All other scenes", "Existing character designs"],
            "questions": [],
            "requires_clarification": False,
        }
    )

    assert plan.operations[1].dependencies == ["add_fog"]


def test_revision_plan_rejects_dependency_cycles():
    with pytest.raises(ValidationError, match="acyclic"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Invalid cycle.",
                "operations": [
                    {
                        "id": "first",
                        "kind": "scene.environment",
                        "target_ids": ["forest_scene"],
                        "instruction": "Change the fog.",
                        "rationale": "Requested.",
                        "dependencies": ["second"],
                        "environment": {"ground_color": "#334455"},
                    },
                    {
                        "id": "second",
                        "kind": "camera.edit",
                        "target_ids": ["forest_scene"],
                        "instruction": "Change the camera.",
                        "rationale": "Requested.",
                        "dependencies": ["first"],
                        "camera": {"camera_zoom": 1.0},
                    },
                ],
                "preserve": ["Everything else"],
                "questions": [],
                "requires_clarification": False,
            }
        )


def test_revision_plan_rejects_ambiguous_or_unknown_target_ids():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Change a scene.",
            "operations": [
                {
                    "id": "edit_scene",
                    "kind": "scene.environment",
                    "target_ids": ["made_up_scene"],
                    "instruction": "Make it darker.",
                    "rationale": "Requested.",
                    "dependencies": [],
                    "environment": {"background_color": "#223344"},
                }
            ],
            "preserve": ["Other scenes"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    snapshot = {
        "project": {
            "story_id": "lantern",
            "brief": {"cast_ids": ["courier"]},
            "draft": {"scenes": [{"scene_id": "opening"}]},
        },
        "scene_compositions": {"scene_requests": {}},
    }

    with pytest.raises(ValueError, match="unknown project ID"):
        _validate_target_references(plan, snapshot)


def test_revision_plan_accepts_character_attached_prop_ids():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Fix the courier parcel handoff.",
            "operations": [
                {
                    "id": "fix_courier_parcel_ownership",
                    "kind": "prop.interaction",
                    "target_ids": ["opening", "courier_parcel"],
                    "instruction": "Make Arjun pick up the parcel before releasing it.",
                    "rationale": "The release currently has no preceding pickup.",
                    "dependencies": [],
                    "prop_interaction": {
                        "scene_id": "opening",
                        "prop_id": "courier_parcel",
                        "timeline": {
                            "id": "courier_parcel_timeline",
                            "prop_id": "courier_parcel",
                            "duration_seconds": 3,
                            "events": [],
                        },
                    },
                }
            ],
            "preserve": ["All unrelated scene content"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    snapshot = {
        "project": {
            "story_id": "courier_story",
            "brief": {"cast_ids": ["arjun"]},
            "draft": {"scenes": [{"scene_id": "opening"}]},
        },
        "scene_compositions": {
            "scene_requests": {
                "opening": {
                    "characters": [
                        {"definition": {"id": "arjun"}, "prop_definitions": ["courier_parcel"]}
                    ]
                }
            }
        },
    }

    _validate_target_references(plan, snapshot)


def test_revision_plan_rejects_prop_interaction_actor_outside_target_scene():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Fix the courier parcel handoff.",
            "operations": [
                {
                    "id": "fix_courier_parcel_ownership",
                    "kind": "prop.interaction",
                    "target_ids": ["opening", "courier_parcel"],
                    "instruction": "Make Arjun pick up the parcel before dropping it.",
                    "rationale": "The parcel needs an established holder.",
                    "dependencies": [],
                    "prop_interaction": {
                        "scene_id": "opening",
                        "prop_id": "courier_parcel",
                        "timeline": {
                            "id": "courier_parcel_timeline",
                            "prop_id": "courier_parcel",
                            "duration_seconds": 3,
                            "events": [
                                {
                                    "id": "pickup_parcel",
                                    "time_seconds": 0.5,
                                    "action": "pickup",
                                    "actor_id": "made_up_actor",
                                    "socket_id": "right_hand",
                                },
                                {
                                    "id": "drop_parcel",
                                    "time_seconds": 2.0,
                                    "action": "drop",
                                    "actor_id": "made_up_actor",
                                },
                            ],
                        },
                    },
                }
            ],
            "preserve": ["All unrelated scene content"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    snapshot = {
        "project": {
            "story_id": "courier_story",
            "brief": {"cast_ids": ["arjun"]},
            "draft": {"scenes": [{"scene_id": "opening"}]},
        },
        "scene_compositions": {
            "scene_requests": {
                "opening": {
                    "characters": [
                        {"definition": {"id": "arjun"}, "prop_definitions": ["courier_parcel"]}
                    ]
                }
            }
        },
    }

    with pytest.raises(ValueError, match="not assigned to scene"):
        _validate_target_references(plan, snapshot)


def test_revision_plan_requires_questions_when_clarification_is_needed():
    with pytest.raises(ValidationError, match="at least one question"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Need to identify the target.",
                "operations": [
                    {
                        "id": "clarify",
                        "kind": "clarification",
                        "target_ids": ["lantern"],
                        "instruction": "Identify the intended scene.",
                        "rationale": "The prompt is ambiguous.",
                        "dependencies": [],
                    }
                ],
                "preserve": ["Existing project"],
                "questions": [],
                "requires_clarification": True,
            }
        )


def test_revision_snapshot_includes_versioned_canonical_world(tmp_path, monkeypatch):
    database = tmp_path / "revision-context.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="lantern",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="lantern",
        title="The Lantern Path",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    world = WorldDefinition(
        id="lantern",
        name="The Lantern Forest",
        regions=[WorldRegion(id="north", name="Northern woods", location_ids=["forest"])],
        locations=[WorldLocation(id="forest", name="Winter forest", region_id="north")],
        scenes=[
            WorldSceneDefinition(
                scene_id="opening",
                location_id="forest",
                environment_description="Snow-covered pines and warm lantern light.",
            )
        ],
    )
    WorldDefinitionStore(database).save(
        "lantern", world, expected_version=0, actor="world-builder"
    )

    snapshot = _project_snapshot("lantern")

    assert snapshot["world"]["version"] == 1
    assert snapshot["world"]["world_definition"]["name"] == "The Lantern Forest"


def test_revision_plan_accepts_stable_ids_from_canonical_world():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Adjust the lantern placement.",
            "operations": [
                {
                    "id": "move_lantern",
                    "kind": "prop.edit",
                    "target_ids": ["lantern_prop", "opening"],
                    "instruction": "Move the lantern beside the entrance.",
                    "rationale": "The requested scene staging.",
                    "dependencies": [],
                    "prop": {
                        "scene_id": "opening",
                        "prop_id": "lantern_prop",
                        "position_x": 240,
                        "position_y": 360,
                    },
                }
            ],
            "preserve": ["All unrelated world locations and scenes"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    snapshot = {
        "project": {
            "story_id": "lantern",
            "brief": {"cast_ids": ["courier"]},
            "draft": {"scenes": [{"scene_id": "opening"}]},
        },
        "scene_compositions": {"scene_requests": {}},
        "world": {
            "world_definition": {
                "interactables": [{"id": "lantern_prop"}],
                "scenes": [{"scene_id": "opening"}],
            }
        },
    }

    _validate_target_references(plan, snapshot)


def test_revision_planning_endpoint_persists_plan_for_later_review(tmp_path, monkeypatch):
    database = tmp_path / "revision-endpoint.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="revision-api",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="revision-api",
        title="The Lantern Path",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)

    class Provider:
        def generate_structured(self, **_kwargs):
            return {
                "summary": "Warm the opening scene.",
                "operations": [
                    {
                        "id": "warm_opening",
                        "kind": "scene.environment",
                        "target_ids": ["opening"],
                        "instruction": "Add warm lantern lighting.",
                        "rationale": "Requested visual change.",
                        "dependencies": [],
                        "environment": {"background_color": "#223344"},
                    }
                ],
                "preserve": ["Existing cast and dialogue"],
                "questions": [],
                "requires_clarification": False,
            }

    monkeypatch.setattr(revisions_api, "create_director_provider_from_env", Provider)

    response = plan_project_revision(
        "revision-api",
        RevisionPlanRequest(
            prompt="Make the opening scene warmer.",
            expected_project_version=1,
        ),
    )

    assert response["status"] == "pending_review"
    assert response["applied"] is False
    assert response["execution_status"] == "not_started"
    stored = RevisionPlanStore(database).get("revision-api", response["revision_id"])
    assert stored["plan"]["operations"][0]["id"] == "warm_opening"


def test_revision_approval_endpoint_records_approval_without_applying_changes(
    tmp_path, monkeypatch
):
    database = tmp_path / "revision-approval.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="approval-api",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="approval-api",
        title="The Lantern Path",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    versions = {
        "project": 1,
        "scene_compositions": 0,
        "animation_timeline": 0,
        "dialogue_track": 0,
        "production_audio_mix": 0,
        "world": 0,
    }
    stored = RevisionPlanStore(database).create(
        "approval-api",
        prompt="Warm the opening scene.",
        project_version=1,
        context_versions=versions,
        plan={
            "summary": "Warm the opening scene.",
            "operations": [],
            "preserve": ["Existing cast"],
            "questions": [],
            "requires_clarification": False,
        },
    )
    monkeypatch.setattr(
        revisions_api,
        "_project_snapshot",
        lambda _story_id: {
            "project": {"version": 1},
            "scene_compositions": {"version": 0},
            "animation_timeline": {"version": 0},
            "dialogue_track": {"version": 0},
            "production_audio_mix": {"version": 0},
            "world": {"version": 0},
        },
    )

    response = approve_project_revision(
        "approval-api",
        stored["revision_id"],
        RevisionApprovalRequest(
            expected_project_version=1,
            expected_context_versions=versions,
        ),
    )

    assert response["status"] == "approved"
    assert response["approved_at"]
    assert response["applied"] is False
    assert response["execution_status"] == "not_started"


def test_revision_plan_accepts_prop_mapping_to_existing_charai_renderer_id():
    plan = DirectorRevisionPlan.model_validate({
        "summary": "Restore the courier parcel's logical identity.",
        "operations": [{
            "id": "resolve_courier_parcel_alias",
            "kind": "prop.map",
            "target_ids": ["platform", "StoryProp0"],
            "instruction": "Map StoryProp0 to courier_parcel.",
            "rationale": "Pickup and release events use different IDs for the same parcel.",
            "dependencies": [],
            "prop_mapping": {
                "scene_id": "platform",
                "renderer_prop_id": "StoryProp0",
                "logical_prop_id": "courier_parcel",
            },
        }],
        "preserve": ["All unrelated scene content"],
        "questions": [],
        "requires_clarification": False,
    })
    snapshot = {
        "project": {
            "story_id": "courier_story",
            "brief": {"cast_ids": ["arjun"]},
            "draft": {"scenes": [{"scene_id": "platform"}]},
        },
        "scene_compositions": {
            "scene_requests": {
                "platform": {
                    "charai_props": [{"id": "StoryProp0"}],
                    "charai_prop_aliases": {},
                }
            }
        },
    }

    _validate_target_references(plan, snapshot)
