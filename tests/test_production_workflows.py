from __future__ import annotations

from storyrig.core.production_workflows import ProductionWorkflowStore


def test_production_workflow_store_persists_stage_progress(tmp_path):
    database = tmp_path / "production-workflows.sqlite3"
    store = ProductionWorkflowStore(database)

    created = store.create("forest-gate")
    assert created.status == "queued"
    assert [stage["id"] for stage in created.stages] == [
        "validate",
        "compose_scenes",
        "select_visual_assets",
        "generate_soundtrack",
        "generate_sound_effects",
        "author_dialogue",
        "synthesize_dialogue",
        "check_audio",
        "approval_gate",
        "render_mp4",
    ]

    updated = store.update(
        created.id,
        status="awaiting_approval",
        stage_updates={
            "validate": {"status": "completed"},
            "compose_scenes": {"status": "completed"},
            "check_audio": {"status": "completed"},
            "approval_gate": {"status": "waiting"},
        },
    )
    reopened = ProductionWorkflowStore(database).get(created.id)

    assert updated.status == "awaiting_approval"
    assert reopened.status == "awaiting_approval"
    assert reopened.stages[0]["status"] == "completed"
    assert reopened.stages[5]["status"] == "queued"
    assert reopened.stages[6]["status"] == "completed"
    assert reopened.stages[7]["status"] == "waiting"


def test_production_workflow_store_recovers_interrupted_preparation(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "workflows.sqlite3")
    workflow = store.create("forest-gate")
    store.update(workflow.id, status="preparing")

    assert store.recover_interrupted() == 1
    recovered = store.get(workflow.id)
    assert recovered.status == "queued"
    assert recovered.error == "Worker restarted during preparation."


def test_production_workflow_store_keeps_approval_waiting_jobs_on_recovery(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "workflows.sqlite3")
    workflow = store.create("forest-gate")
    store.update(workflow.id, status="awaiting_approval")

    assert store.recover_interrupted() == 0
    assert store.get(workflow.id).status == "awaiting_approval"
