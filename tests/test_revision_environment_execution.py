from types import SimpleNamespace

from storyrig.api import revisions as revisions_api
from storyrig.api.revisions import (
    DirectorRevisionPlan,
    RevisionApprovalRequest,
    execute_approved_project_revision,
)
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_orchestrator import DirectorOrchestrator
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.production_specialists import create_core_specialist_registry
from storyrig.core.production_tasks import ProductionTaskGraphStore
from storyrig.core.revision_store import RevisionPlanStore
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.core.specialist_dispatcher import ProductionTaskDispatcher
from storyrig.render.scene_svg import ScenePreviewRequest


class UnusedProvider:
    def generate_structured(self, **_kwargs):
        raise AssertionError("Environment revision execution must not call the LLM.")


def test_approved_environment_revision_updates_only_targeted_scene(tmp_path, monkeypatch):
    database = tmp_path / "environment-revision.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="environment-project",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="environment-project",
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
            ),
            DirectorSceneDraft(
                scene_id="arrival",
                title="The village",
                summary="The courier reaches a village.",
                dramatic_purpose="Resolve the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="village",
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    composition_store = SceneCompositionStore(database)
    opening = ScenePreviewRequest(
        id="opening", title="The forest entrance", width=640, height=360,
        background_color="#112233", ground_color="#445566",
    )
    arrival = ScenePreviewRequest(
        id="arrival", title="The village", width=640, height=360,
        background_color="#778899", ground_color="#AABBCC",
    )
    composition_store.save(
        "environment-project",
        {
            "opening": opening.model_dump(mode="json"),
            "arrival": arrival.model_dump(mode="json"),
        },
        expected_version=0,
        actor="test",
        expected_project_version=1,
    )
    snapshot = revisions_api._project_snapshot("environment-project")
    versions = {
        "project": snapshot["project"]["version"],
        "scene_compositions": snapshot["scene_compositions"]["version"],
        "animation_timeline": snapshot["animation_timeline"]["version"],
        "dialogue_track": snapshot["dialogue_track"]["version"],
        "production_audio_mix": snapshot["production_audio_mix"]["version"],
        "world": snapshot["world"]["version"],
    }
    plan = DirectorRevisionPlan.model_validate({
        "summary": "Change only the opening scene environment.",
        "operations": [{
            "id": "environment_opening",
            "kind": "scene.environment",
            "target_ids": ["opening"],
            "instruction": "Use a dusky blue sky and lower dark ground.",
            "rationale": "Establish a colder forest mood.",
            "dependencies": [],
            "environment": {
                "background_color": "#20364A",
                "ground_color": "#26313A",
            },
        }],
        "preserve": ["All characters, props, camera settings, dialogue and other scenes"],
        "questions": [],
        "requires_clarification": False,
    })
    plan_store = RevisionPlanStore(database)
    stored = plan_store.create(
        "environment-project",
        prompt="Make the opening scene colder and duskier.",
        project_version=versions["project"],
        context_versions=versions,
        plan=plan.model_dump(mode="json"),
    )
    plan_store.approve(
        "environment-project",
        stored["revision_id"],
        expected_project_version=versions["project"],
        context_versions=versions,
    )

    specialists = create_core_specialist_registry(
        UnusedProvider(), database_path=database
    )
    task_store = ProductionTaskGraphStore(database)
    director = DirectorOrchestrator(
        planner=lambda _prompt: None,
        task_store=task_store,
        dispatcher=ProductionTaskDispatcher(task_store, specialists),
    )
    monkeypatch.setattr(
        revisions_api,
        "create_production_runtime_from_env",
        lambda **_kwargs: SimpleNamespace(task_store=task_store, director=director),
    )

    response = execute_approved_project_revision(
        "environment-project",
        stored["revision_id"],
        RevisionApprovalRequest(
            expected_project_version=versions["project"],
            expected_context_versions=versions,
        ),
    )

    assert response["execution_status"] == "completed"
    assert response["applied"] is True
    assert [task["kind"] for task in response["tasks"]] == [
        "revision.scene.environment.apply"
    ]
    saved = composition_store.get("environment-project")
    updated = ScenePreviewRequest.model_validate(saved["scene_requests"]["opening"])
    untouched = ScenePreviewRequest.model_validate(saved["scene_requests"]["arrival"])
    assert updated.background_color == "#20364A"
    assert updated.ground_color == "#26313A"
    assert updated.camera_mode == opening.camera_mode
    assert updated.camera_zoom == opening.camera_zoom
    assert untouched == arrival
    assert saved["version"] == versions["scene_compositions"] + 1
