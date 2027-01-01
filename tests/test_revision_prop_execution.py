from types import SimpleNamespace

import pytest

from storyrig.api import revisions as revisions_api
from storyrig.api.revisions import (
    DirectorRevisionPlan,
    RevisionApprovalRequest,
    execute_approved_project_revision,
)
from storyrig.core.director import (
    DirectorSceneDraft,
    StoryBrief,
    StoryDraft,
    compile_approved_timeline,
)
from storyrig.core.director_orchestrator import DirectorOrchestrator
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.models import SceneAction, Vec2
from storyrig.core.production_specialists import create_core_specialist_registry
from storyrig.core.production_tasks import ProductionTaskGraphStore
from storyrig.core.props import PropDefinition
from storyrig.core.revision_store import RevisionPlanStore
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.core.specialist_dispatcher import ProductionTaskDispatcher
from storyrig.render.charai_renderer import CharAIRenderProp
from storyrig.render.scene_svg import ScenePreviewProp, ScenePreviewRequest


class UnusedProvider:
    def generate_structured(self, **_kwargs):
        raise AssertionError("Prop revision execution must not call the LLM.")


def test_approved_prop_revision_updates_only_named_prop_and_preserves_scene(tmp_path, monkeypatch):
    database = tmp_path / "prop-revision.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="prop-project",
        title="The Key Exchange",
        premise="Two couriers exchange a brass key.",
        genre="adventure",
        tone="warm",
        cast_ids=["mira", "oren"],
        location_ids=["station"],
    )
    draft = StoryDraft(
        story_id="prop-project",
        title="The Key Exchange",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening", title="The platform",
                summary="Mira waits on the platform.",
                dramatic_purpose="Introduce the key.", duration_seconds=8,
                character_ids=["mira"], location_id="station",
            ),
            DirectorSceneDraft(
                scene_id="arrival", title="The station hall",
                summary="Oren arrives.", dramatic_purpose="Continue the exchange.",
                duration_seconds=8, character_ids=["oren"], location_id="station",
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    store = SceneCompositionStore(database)
    opening = ScenePreviewRequest(
        id="opening", title="The platform", width=640, height=360,
        loose_props=[
            ScenePreviewProp(
                definition=PropDefinition(
                    id="brass_key", name="Brass key", width=20, height=8,
                    color="#A87942", material="metal",
                ),
                position=Vec2(x=120, y=240),
            )
        ],
        charai_props=[
            CharAIRenderProp(
                id="station_sign", x=320, width=80, height=24, color="#445566"
            )
        ],
    )
    arrival = ScenePreviewRequest(
        id="arrival", title="The station hall", width=640, height=360,
        loose_props=[
            ScenePreviewProp(
                definition=PropDefinition(id="bench", name="Bench", width=100, height=30),
                position=Vec2(x=200, y=260),
            )
        ],
    )
    store.save(
        "prop-project",
        {"opening": opening.model_dump(mode="json"), "arrival": arrival.model_dump(mode="json")},
        expected_version=0, actor="test", expected_project_version=1,
    )
    snapshot = revisions_api._project_snapshot("prop-project")
    versions = {
        "project": snapshot["project"]["version"],
        "scene_compositions": snapshot["scene_compositions"]["version"],
        "animation_timeline": snapshot["animation_timeline"]["version"],
        "dialogue_track": snapshot["dialogue_track"]["version"],
        "production_audio_mix": snapshot["production_audio_mix"]["version"],
        "world": snapshot["world"]["version"],
    }
    plan = DirectorRevisionPlan.model_validate({
        "summary": "Restyle only the brass key.",
        "operations": [{
            "id": "restyle_key", "kind": "prop.edit",
            "target_ids": ["opening", "brass_key"],
            "instruction": "Make the key larger and dark bronze.",
            "rationale": "Improve visual readability.",
            "dependencies": [],
            "prop": {
                "scene_id": "opening", "prop_id": "brass_key",
                "width": 34, "height": 12, "color": "#654321",
                "position_x": 145, "position_y": 235, "angle_degrees": 15,
            },
        }],
        "preserve": ["The station sign, second scene, characters and camera"],
        "questions": [], "requires_clarification": False,
    })
    plans = RevisionPlanStore(database)
    stored = plans.create(
        "prop-project", prompt="Make the brass key larger and darker.",
        project_version=versions["project"], context_versions=versions,
        plan=plan.model_dump(mode="json"),
    )
    plans.approve(
        "prop-project", stored["revision_id"],
        expected_project_version=versions["project"], context_versions=versions,
    )
    specialists = create_core_specialist_registry(UnusedProvider(), database_path=database)
    task_store = ProductionTaskGraphStore(database)
    director = DirectorOrchestrator(
        planner=lambda _prompt: None, task_store=task_store,
        dispatcher=ProductionTaskDispatcher(task_store, specialists),
    )
    monkeypatch.setattr(
        revisions_api, "create_production_runtime_from_env",
        lambda **_kwargs: SimpleNamespace(task_store=task_store, director=director),
    )

    response = execute_approved_project_revision(
        "prop-project", stored["revision_id"],
        RevisionApprovalRequest(
            expected_project_version=versions["project"],
            expected_context_versions=versions,
        ),
    )

    assert response["execution_status"] == "completed"
    assert [task["kind"] for task in response["tasks"]] == ["revision.prop.apply"]
    saved = store.get("prop-project")
    updated = ScenePreviewRequest.model_validate(saved["scene_requests"]["opening"])
    untouched = ScenePreviewRequest.model_validate(saved["scene_requests"]["arrival"])
    key = updated.loose_props[0]
    assert key.definition.width == 34
    assert key.definition.height == 12
    assert key.definition.color == "#654321"
    assert key.position == Vec2(x=145, y=235)
    assert key.angle_degrees == 15
    assert updated.charai_props[0] == opening.charai_props[0]
    assert untouched == arrival
    assert saved["version"] == versions["scene_compositions"] + 1


def test_prop_revision_rejects_ambiguous_targets_and_charai_position_fields(tmp_path):
    from storyrig.core.production_specialists import create_core_specialist_registry

    database = tmp_path / "invalid-prop-revision.sqlite3"
    brief = StoryBrief(
        story_id="invalid-prop",
        title="Props",
        premise="A focused test of prop revision validation.",
        genre="drama",
        tone="neutral",
        cast_ids=["actor"],
        location_ids=["room"],
    )
    draft = StoryDraft(
        story_id="invalid-prop", title="Props",
        scenes=[DirectorSceneDraft(
            scene_id="room", title="Room", summary="A room.",
            dramatic_purpose="Test.", duration_seconds=4,
            character_ids=["actor"], location_id="room",
        )],
    )
    DirectorDraftStore(database).create(brief, draft)
    store = SceneCompositionStore(database)
    scene = ScenePreviewRequest(
        id="room", title="Room", width=640, height=360,
        charai_props=[CharAIRenderProp(id="sign", x=100, width=40, height=20)],
    )
    store.save(
        "invalid-prop", {"room": scene.model_dump(mode="json")},
        expected_version=0, actor="test", expected_project_version=1,
    )
    registry = create_core_specialist_registry(UnusedProvider(), database_path=database)
    capability = registry.get("revision.prop.apply")
    assert capability is not None
    base = {
        "story_id": "invalid-prop", "expected_project_version": 1,
        "expected_scene_composition_version": 1,
    }
    with pytest.raises(ValueError, match="exactly one"):
        capability.handler(capability.input_model.model_validate({
            **base, "edits": [
                {"scene_id": "room", "prop_id": "missing", "color": "#112233"}
            ],
        }))
    with pytest.raises(ValueError, match="only supported for loose props"):
        capability.handler(capability.input_model.model_validate({
            **base, "edits": [
                {"scene_id": "room", "prop_id": "sign", "position_x": 50}
            ],
        }))


def test_prop_mapping_revision_normalizes_director_ownership_ids(tmp_path):
    database = tmp_path / "prop-map-revision.sqlite3"
    brief = StoryBrief(
        story_id="prop-map-project",
        title="The Parcel",
        premise="Arjun picks up a parcel and releases it at the station.",
        genre="drama",
        tone="grounded",
        cast_ids=["arjun"],
        location_ids=["platform"],
    )
    draft = StoryDraft(
        story_id="prop-map-project",
        title="The Parcel",
        scenes=[
            DirectorSceneDraft(
                scene_id="platform",
                title="Platform",
                summary="Arjun handles the parcel.",
                dramatic_purpose="Establish parcel ownership.",
                duration_seconds=5,
                character_ids=["arjun"],
                location_id="platform",
                actions=[
                    SceneAction(
                        actor_id="arjun", motion="reach", prop_id="StoryProp0",
                        prop_action="pickup", prop_socket_id="right_hand",
                    ),
                    SceneAction(
                        actor_id="arjun", motion="reach", prop_id="courier_parcel",
                        prop_action="release", prop_socket_id="right_hand",
                    ),
                ],
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    compositions = SceneCompositionStore(database)
    scene = ScenePreviewRequest(
        id="platform",
        title="Platform",
        charai_props=[
            CharAIRenderProp(
                id="StoryProp0", x=300, width=48, height=32, color="#8B5A2B"
            )
        ],
    )
    compositions.save(
        "prop-map-project",
        {"platform": scene.model_dump(mode="json")},
        expected_version=0,
        actor="test",
        expected_project_version=1,
    )
    registry = create_core_specialist_registry(
        UnusedProvider(), database_path=database
    )
    capability = registry.get("revision.prop.map.apply")
    assert capability is not None
    result = capability.handler(capability.input_model.model_validate({
        "story_id": "prop-map-project",
        "expected_project_version": 1,
        "expected_scene_composition_version": 1,
        "mappings": [{
            "scene_id": "platform",
            "renderer_prop_id": "StoryProp0",
            "logical_prop_id": "courier_parcel",
        }],
    }))

    assert result["updated_mappings"] == ["platform:StoryProp0->courier_parcel"]
    saved_project = DirectorDraftStore(database).get("prop-map-project")
    saved_draft = StoryDraft.model_validate(saved_project.draft)
    assert [action.prop_id for action in saved_draft.scenes[0].actions] == [
        "courier_parcel", "courier_parcel"
    ]
    timeline = compile_approved_timeline(saved_draft, require_approval=False)
    prop_events = [event for event in timeline.events if event.name.startswith("prop.")]
    assert [event.payload["prop_id"] for event in prop_events] == [
        "courier_parcel", "courier_parcel"
    ]
    saved_scene = compositions.get("prop-map-project")
    updated = ScenePreviewRequest.model_validate(saved_scene["scene_requests"]["platform"])
    assert updated.charai_prop_aliases == {"courier_parcel": "StoryProp0"}
