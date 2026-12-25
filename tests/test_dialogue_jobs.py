from storyrig.core.dialogue_jobs import DialogueSynthesisJobStore


def test_dialogue_synthesis_jobs_persist_progress_and_recover_interrupted(tmp_path):
    store = DialogueSynthesisJobStore(tmp_path / "jobs.sqlite3")
    queued = store.create("story-a", {"expected_version": 3})
    assert queued.status == "queued"
    assert store.list_recent("story-a")[0].id == queued.id
    assert [job.id for job in store.list_queued()] == [queued.id]

    running = store.claim(queued.id)
    assert running.status == "running"
    progress = store.update_progress(
        queued.id, completed_units=1, total_units=2
    )
    assert progress.progress == 0.5

    recovered = DialogueSynthesisJobStore(tmp_path / "jobs.sqlite3")
    assert recovered.recover_interrupted() == 1
    failed = recovered.get(queued.id)
    assert failed.status == "failed"
    assert "Worker stopped" in failed.error
    assert failed.progress == 0.5


def test_dialogue_synthesis_job_results_survive_store_reopen(tmp_path):
    path = tmp_path / "jobs.sqlite3"
    store = DialogueSynthesisJobStore(path)
    job = store.create("story-b", {"expected_version": 1})
    store.claim(job.id)
    result = {"version": 2, "synthesized_count": 4}
    store.complete(job.id, result)

    reopened = DialogueSynthesisJobStore(path)
    saved = reopened.get(job.id)
    assert saved.status == "completed"
    assert saved.result == result


def test_dialogue_synthesis_job_cancellation_is_durable_and_cooperative(tmp_path):
    path = tmp_path / "jobs.sqlite3"
    store = DialogueSynthesisJobStore(path)
    queued = store.create("story-c", {"expected_version": 1})
    cancelled = store.cancel(queued.id)
    assert cancelled.status == "cancelled"
    assert cancelled.cancel_requested is True
    assert cancelled.status == "cancelled"

    running = store.create("story-d", {"expected_version": 1})
    store.claim(running.id)
    requested = store.cancel(running.id)
    assert requested.status == "running"
    assert requested.cancel_requested is True
    assert store.is_cancel_requested(running.id) is True
    try:
        store.complete(running.id, {"synthesized_count": 0})
    except Exception as exc:
        assert exc.__class__.__name__ == "DialogueJobCancelled"
    else:
        raise AssertionError("A cancellation-requested job must not complete.")
    assert store.mark_cancelled(running.id).status == "cancelled"

    interrupted = store.create("story-e", {"expected_version": 1})
    store.claim(interrupted.id)
    store.cancel(interrupted.id)
    completed = DialogueSynthesisJobStore(path)
    assert completed.recover_interrupted() == 1
    assert completed.get(interrupted.id).status == "cancelled"
