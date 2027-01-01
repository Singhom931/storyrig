from types import SimpleNamespace

import pytest
from pydantic import ValidationError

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
        raise AssertionError("Camera revision execution must not call the LLM.")


def test_approved_camera_revision_executes_incrementally_and_preserves_scene(
    tmp_path, monkeypatch
):
    database = tmp_path / "camera-revision.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="camera-project",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="camera-project",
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
    composition_store = SceneCompositionStore(database)
    scene = ScenePreviewRequest(
        id="opening",
        title="The forest entrance",
        width=640,
        height=360,
        background_color="#112233",
        camera_mode="auto",
        camera_zoom=0.88,
    )
    composition_store.save(
        "camera-project",
        {"opening": scene.model_dump(mode="json")},
        expected_version=0,
        actor="test",
        expected_project_version=1,
    )
    snapshot = revisions_api._project_snapshot("camera-project")
    versions = {
        "project": snapshot["project"]["version"],
        "scene_compositions": snapshot["scene_compositions"]["version"],
        "animation_timeline": snapshot["animation_timeline"]["version"],
        "dialogue_track": snapshot["dialogue_track"]["version"],
        "production_audio_mix": snapshot["production_audio_mix"]["version"],
        "world": snapshot["world"]["version"],
    }
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Set the opening camera to a manual close-up.",
            "operations": [
                {
                    "id": "camera_opening",
                    "kind": "camera.edit",
                    "target_ids": ["opening"],
                    "instruction": "Use a manual camera with a closer zoom.",
                    "rationale": "The courier should read clearly in frame.",
                    "dependencies": [],
                    "camera": {"camera_mode": "manual", "camera_zoom": 1.2},
                }
            ],
            "preserve": ["Environment, props, characters, and all other scenes"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    plan_store = RevisionPlanStore(database)
    stored = plan_store.create(
        "camera-project",
        prompt="Make the opening camera a closer manual shot.",
        project_version=versions["project"],
        context_versions=versions,
        plan=plan.model_dump(mode="json"),
    )
    plan_store.approve(
        "camera-project",
        stored["revision_id"],
        expected_project_version=versions["project"],
        context_versions=versions,
    )

    specialists = create_core_specialist_registry(
        UnusedProvider(), database_path=database
    )
    task_store = ProductionTaskGraphStore(database)
    dispatcher = ProductionTaskDispatcher(task_store, specialists)
    director = DirectorOrchestrator(
        planner=lambda _prompt: None,
        task_store=task_store,
        dispatcher=dispatcher,
    )
    monkeypatch.setattr(
        revisions_api,
        "create_production_runtime_from_env",
        lambda **_kwargs: SimpleNamespace(
            task_store=task_store,
            director=director,
        ),
    )

    response = execute_approved_project_revision(
        "camera-project",
        stored["revision_id"],
        RevisionApprovalRequest(
            expected_project_version=versions["project"],
            expected_context_versions=versions,
        ),
    )

    assert response["execution_status"] == "completed"
    assert response["applied"] is True
    assert response["tasks"][0]["kind"] == "revision.camera.apply"
    saved = composition_store.get("camera-project")
    updated = ScenePreviewRequest.model_validate(saved["scene_requests"]["opening"])
    assert updated.camera_mode == "manual"
    assert updated.camera_zoom == 1.2
    assert updated.background_color == "#112233"
    assert saved["version"] == versions["scene_compositions"] + 1


def test_revision_plan_requires_structured_camera_values():
    with pytest.raises(ValidationError, match="structured camera values"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Change the camera.",
                "operations": [
                    {
                        "id": "camera",
                        "kind": "camera.edit",
                        "target_ids": ["opening"],
                        "instruction": "Zoom in.",
                        "rationale": "Improve framing.",
                        "dependencies": [],
                    }
                ],
                "preserve": ["Everything else"],
                "questions": [],
                "requires_clarification": False,
            }
        )


def test_studio_director_revision_proposal_can_be_approved_and_executed():
    from storyrig.studio import studio_page

    html = studio_page().body.decode()
    assert "apply.textContent='Approve & execute revision'" in html
    assert "/revisions/'+encodeURIComponent(revisionId)+'/approve" in html
    assert "/revisions/'+encodeURIComponent(revisionId)+'/execute" in html
    assert "executeDirectorRevision" in html
    assert (
        "Specialist execution and safe change-set application are the next "
        "implementation stage."
    ) not in html
