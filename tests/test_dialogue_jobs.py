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
