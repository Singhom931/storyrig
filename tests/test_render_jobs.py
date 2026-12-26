import sqlite3

import pytest

from storyrig.core.render_jobs import (
    RenderJobConflict,
    RenderJobError,
    RenderJobNotFound,
    RenderJobStore,
)


def make_store(tmp_path):
    return RenderJobStore(tmp_path / "render-jobs.sqlite3")


def test_render_job_persists_request_and_state_across_store_instances(tmp_path):
    store = make_store(tmp_path)
    created = store.create("zip", {"scene_id": "forest", "fps": 24}, job_id="job-1")

    reopened = make_store(tmp_path)
    restored = reopened.get("job-1")

    assert created.status == "queued"
    assert restored.request == {"scene_id": "forest", "fps": 24}
    assert restored.created_at == created.created_at
    assert restored.progress is None


def test_render_job_claim_progress_and_complete(tmp_path):
    store = make_store(tmp_path)
    store.create("mp4", {"scene_id": "intro"}, job_id="job-2")

    running = store.claim("job-2")
    progress = store.update_progress(
        "job-2", completed_units=3, total_units=10
    )
    completed = store.complete(
        "job-2",
        result_path="/renders/job-2.mp4",
        result_sha256="abc123",
        result_size_bytes=2048,
    )

    assert running.status == "running"
    assert progress.progress == pytest.approx(0.3)
    assert completed.status == "completed"
    assert completed.result_path == "/renders/job-2.mp4"
    assert completed.result_sha256 == "abc123"
    assert completed.result_size_bytes == 2048
    assert completed.result is None



def test_render_job_persists_result_metadata_across_store_instances(tmp_path):
    store = make_store(tmp_path)
    store.create("mp4", {}, job_id="job-result")
    store.claim("job-result")
    report = {
        "scene_count": 2,
        "quality": {
            "black_segments": [{"start_seconds": 1.0, "duration_seconds": 0.8}],
            "silence_segments": [],
            "peak_level_dbfs": -1.2,
            "clipping_detected": False,
            "warnings": ["Detected 1 sustained black video segment(s)."],
        },
    }

    completed = store.complete(
        "job-result",
        result_path="/renders/job-result.mp4",
        result_sha256="result-hash",
        result_size_bytes=4096,
        result_data=report,
    )
    restored = make_store(tmp_path).get("job-result")

    assert completed.result == report
    assert restored.result == report


def test_render_job_rejects_non_json_result_metadata(tmp_path):
    store = make_store(tmp_path)
    store.create("mp4", {}, job_id="job-invalid-result")
    store.claim("job-invalid-result")

    with pytest.raises(RenderJobError, match="result must be JSON serializable"):
        store.complete(
            "job-invalid-result",
            result_path="/renders/job-invalid-result.mp4",
            result_sha256="result-hash",
            result_size_bytes=1,
            result_data={"invalid": object()},
        )


def test_render_job_progress_is_monotonic_and_total_is_stable(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-3")
    store.claim("job-3")
    store.update_progress("job-3", completed_units=4, total_units=8)

    with pytest.raises(RenderJobConflict, match="backwards"):
        store.update_progress("job-3", completed_units=2, total_units=8)
    with pytest.raises(RenderJobConflict, match="cannot change"):
        store.update_progress("job-3", completed_units=5, total_units=9)
    with pytest.raises(RenderJobError, match="0 <= completed_units"):
        store.update_progress("job-3", completed_units=9, total_units=8)


def test_render_job_rejects_invalid_state_transitions(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-4")

    with pytest.raises(RenderJobConflict, match="queued"):
        store.complete(
            "job-4",
            result_path="/tmp/result.zip",
            result_sha256="abc",
            result_size_bytes=1,
        )
    store.claim("job-4")
    store.fail("job-4", error="FFmpeg unavailable")
    with pytest.raises(RenderJobConflict, match="failed"):
        store.claim("job-4")


def test_render_job_recovers_running_jobs_after_restart(tmp_path):
    store = make_store(tmp_path)
    store.create("mp4", {}, job_id="job-5")
    store.claim("job-5")

    assert store.recover_interrupted(reason="Server restarted.") == 1
    recovered = make_store(tmp_path).get("job-5")
    assert recovered.status == "failed"
    assert recovered.error == "Server restarted."
    assert store.recover_interrupted() == 0


def test_render_job_duplicate_ids_and_missing_ids_are_reported(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-6")
    with pytest.raises(RenderJobConflict, match="already exists"):
        store.create("zip", {}, job_id="job-6")
    with pytest.raises(RenderJobNotFound, match="not found"):
        store.get("missing")


def test_render_job_validates_kind_request_and_list_limit(tmp_path):
    store = make_store(tmp_path)
    with pytest.raises(RenderJobError, match="kind"):
        store.create("gif", {})
    with pytest.raises(RenderJobError, match="JSON serializable"):
        store.create("zip", {"invalid": object()})
    with pytest.raises(RenderJobError, match="limit"):
        store.list_recent(limit=101)
    assert store.list_recent() == []


def test_running_render_job_can_be_cancelled_cooperatively(tmp_path):
    store = make_store(tmp_path)
    store.create("mp4", {}, job_id="job-cancel")
    store.claim("job-cancel")

    requested = store.request_cancel("job-cancel")
    assert requested.status == "running"
    assert requested.cancel_requested is True
    assert store.cancellation_requested("job-cancel") is True

    cancelled = store.mark_cancelled("job-cancel")
    assert cancelled.status == "cancelled"
    assert cancelled.error == "Cancellation requested."


def test_queued_render_job_is_cancelled_without_being_claimed(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-queued-cancel")

    cancelled = store.request_cancel("job-queued-cancel")
    assert cancelled.status == "cancelled"
    assert store.cancellation_requested("job-queued-cancel") is False
    with pytest.raises(RenderJobConflict, match="cancelled"):
        store.claim("job-queued-cancel")


def test_completed_render_job_cannot_be_cancelled(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-done")
    store.claim("job-done")
    store.complete(
        "job-done",
        result_path="/renders/job-done.zip",
        result_sha256="abc",
        result_size_bytes=1,
    )
    with pytest.raises(RenderJobConflict, match="completed"):
        store.request_cancel("job-done")


def test_render_job_store_migrates_existing_database_for_cancellation(tmp_path):
    database = tmp_path / "legacy.sqlite3"
    connection = sqlite3.connect(database)
    connection.execute(
        """
        CREATE TABLE render_jobs (
            id TEXT PRIMARY KEY,
            kind TEXT NOT NULL CHECK (kind IN ('zip', 'mp4')),
            status TEXT NOT NULL CHECK (
                status IN ('queued', 'running', 'completed', 'failed')
            ),
            request_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_units INTEGER NOT NULL DEFAULT 0,
            total_units INTEGER,
            result_path TEXT,
            result_sha256 TEXT,
            result_size_bytes INTEGER,
            error TEXT
        )
        """
    )
    connection.execute(
        """
        INSERT INTO render_jobs (
            id, kind, status, request_json, created_at, updated_at
        ) VALUES ('legacy-job', 'zip', 'queued', '{}', '2026-01-01', '2026-01-01')
        """
    )
    connection.commit()
    connection.close()

    store = RenderJobStore(database)
    migrated = store.get("legacy-job")
    assert migrated.status == "queued"
    assert migrated.cancel_requested is False

    cancelled = store.request_cancel("legacy-job")
    assert cancelled.status == "cancelled"



def test_render_job_store_adds_result_column_to_existing_cancellable_database(tmp_path):
    database = tmp_path / "cancellable.sqlite3"
    connection = sqlite3.connect(database)
    connection.execute(
        """
        CREATE TABLE render_jobs (
            id TEXT PRIMARY KEY,
            kind TEXT NOT NULL CHECK (kind IN ('zip', 'mp4')),
            status TEXT NOT NULL CHECK (
                status IN ('queued', 'running', 'completed', 'failed', 'cancelled')
            ),
            request_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_units INTEGER NOT NULL DEFAULT 0,
            total_units INTEGER,
            result_path TEXT,
            result_sha256 TEXT,
            result_size_bytes INTEGER,
            error TEXT,
            cancel_requested INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    connection.execute(
        """
        INSERT INTO render_jobs (
            id, kind, status, request_json, created_at, updated_at
        ) VALUES ('pre-result-job', 'mp4', 'queued', '{}', '2026-01-01', '2026-01-01')
        """
    )
    connection.commit()
    connection.close()

    store = RenderJobStore(database)
    restored = store.get("pre-result-job")

    assert restored.status == "queued"
    assert restored.result is None
    with store._connection() as connection:
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(render_jobs)")
        }
    assert "result_json" in columns


def test_restart_recovery_preserves_cancellation_intent(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="job-restart-cancel")
    store.claim("job-restart-cancel")
    store.request_cancel("job-restart-cancel")

    assert store.recover_interrupted(reason="Server restarted.") == 1
    recovered = make_store(tmp_path).get("job-restart-cancel")
    assert recovered.status == "cancelled"
    assert recovered.error == "Cancellation requested before restart."



def test_expired_completed_jobs_can_be_listed_and_deleted(tmp_path):
    store = make_store(tmp_path)
    store.create("zip", {}, job_id="expired-job")
    store.claim("expired-job")
    store.complete(
        "expired-job",
        result_path="/renders/expired-job.zip",
        result_sha256="expired-hash",
        result_size_bytes=12,
    )
    with store._connection() as connection:
        connection.execute(
            "UPDATE render_jobs SET updated_at = ? WHERE id = ?",
            ("2020-01-01T00:00:00+00:00", "expired-job"),
        )

    expired = store.list_expired_completed(before="2021-01-01T00:00:00+00:00")
    assert [job.id for job in expired] == ["expired-job"]
    assert store.delete_completed("expired-job") is True
    assert store.delete_completed("expired-job") is False
    assert store.list_expired_completed(before="2021-01-01T00:00:00+00:00") == []
