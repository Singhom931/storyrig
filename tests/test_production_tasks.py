from __future__ import annotations

import pytest

from storyrig.core.production_tasks import (
    ProductionTaskConflict,
    ProductionTaskError,
    ProductionTaskGraphStore,
    ProductionTaskSpec,
)


def make_graph() -> list[ProductionTaskSpec]:
    return [
        ProductionTaskSpec(
            id="plan",
            kind="story.plan",
            input={"prompt": "A fox finds a lantern"},
            idempotency_key="plan:v1",
        ),
        ProductionTaskSpec(
            id="scene",
            kind="scene.compose",
            input={"scene_id": "opening"},
            dependencies=("plan",),
            idempotency_key="scene:opening:v1",
        ),
        ProductionTaskSpec(
            id="render",
            kind="video.render",
            input={"format": "mp4"},
            dependencies=("scene",),
            idempotency_key="render:v1",
        ),
    ]


def test_task_graph_persists_dependencies_and_claims_only_ready_tasks(tmp_path):
    database = tmp_path / "tasks.sqlite3"
    store = ProductionTaskGraphStore(database)
    created = store.create_graph("story-1", make_graph())

    assert [task.status for task in created] == ["queued", "queued", "queued"]
    claimed = store.claim_ready("story-1", limit=4)
    assert [task.id for task in claimed] == ["plan"]
    assert claimed[0].attempts == 1

    store.complete("story-1", "plan", {"plan_id": "plan-v1"})
    next_claim = ProductionTaskGraphStore(database).claim_ready("story-1")
    assert [task.id for task in next_claim] == ["scene"]
    assert next_claim[0].input == {"scene_id": "opening"}


def test_task_graph_creation_is_idempotent_for_identical_definitions(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    first = store.create_graph("story-1", make_graph())
    second = store.create_graph("story-1", make_graph())

    assert [task.id for task in first] == [task.id for task in second]
    assert len(store.list("story-1")) == 3


def test_task_graph_rejects_idempotency_key_reuse_with_changed_input(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph("story-1", make_graph())
    changed = make_graph()
    changed[0] = ProductionTaskSpec(
        id="plan",
        kind="story.plan",
        input={"prompt": "Different story"},
        idempotency_key="plan:v1",
    )

    with pytest.raises(ProductionTaskConflict, match="different task definition"):
        store.create_graph("story-1", changed)


def test_task_graph_rejects_cycles_and_unknown_dependencies(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    with pytest.raises(ProductionTaskError, match="cycle"):
        store.create_graph(
            "story-1",
            [
                ProductionTaskSpec("a", "scene", {}, dependencies=("b",)),
                ProductionTaskSpec("b", "scene", {}, dependencies=("a",)),
            ],
        )
    with pytest.raises(ProductionTaskError, match="unknown dependencies"):
        store.create_graph(
            "story-2",
            [ProductionTaskSpec("a", "scene", {}, dependencies=("missing",))],
        )


def test_retry_is_bounded_and_terminal_failure_blocks_dependents(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph(
        "story-1",
        [
            ProductionTaskSpec("first", "scene", {}, max_attempts=2),
            ProductionTaskSpec("second", "render", {}, dependencies=("first",)),
        ],
    )
    store.claim_ready("story-1")
    retried = store.fail("story-1", "first", "temporary provider outage")
    assert retried.status == "queued"
    assert retried.attempts == 1

    store.claim_ready("story-1")
    failed = store.fail("story-1", "first", "provider unavailable")
    assert failed.status == "failed"
    assert store.get("story-1", "second").status == "blocked"
    assert store.claim_ready("story-1") == []


def test_task_graph_recovery_requeues_interrupted_tasks_when_attempts_remain(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph("story-1", [ProductionTaskSpec("plan", "story.plan", {})])
    store.claim_ready("story-1")

    assert store.recover_interrupted("story-1") == 1
    recovered = store.get("story-1", "plan")
    assert recovered.status == "queued"
    assert recovered.attempts == 1
    assert recovered.error == "Worker restarted during task execution."


def test_task_graph_rejects_invalid_limits_and_non_json_inputs(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    with pytest.raises(ProductionTaskError, match="Claim limit"):
        store.claim_ready("story-1", limit=0)
    with pytest.raises(ProductionTaskError, match="JSON serializable"):
        store.create_graph("story-1", [ProductionTaskSpec("plan", "story.plan", {"bad": object()})])


def test_task_ids_are_scoped_to_the_workflow(tmp_path):
    store = ProductionTaskGraphStore(tmp_path / "tasks.sqlite3")
    store.create_graph("story-1", [ProductionTaskSpec("plan", "story.plan", {})])
    store.create_graph("story-2", [ProductionTaskSpec("plan", "story.plan", {})])

    assert store.get("story-1", "plan").workflow_id == "story-1"
    assert store.get("story-2", "plan").workflow_id == "story-2"
    assert len(store.list("story-1")) == 1
    assert len(store.list("story-2")) == 1
