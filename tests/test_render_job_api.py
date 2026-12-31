import asyncio
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from storyrig.animation.timeline import AnimationTimeline, TimelineEvent
from storyrig.api import render_jobs
from storyrig.api.app import app
from storyrig.api.render_jobs import _execute_render_job
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.render_jobs import RenderJobNotFound, RenderJobStore
from storyrig.render.scene_svg import AudioTrack, ScenePreviewRequest, SceneRenderRequest


def make_request() -> SceneRenderRequest:
    return SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="job_scene", title="Job scene", width=320, height=180
        ),
        timeline=AnimationTimeline(id="job_timeline", duration_seconds=1),
        fps=2,
    )


def make_production_submission(tmp_path):
    brief = StoryBrief(
        story_id="job_production",
        title="Job production",
        premise="A small story prepared for production rendering.",
        genre="adventure",
        tone="hopeful",
        target_duration_seconds=5,
        desired_scene_count=1,
        cast_ids=["hero"],
    )
    draft = StoryDraft(
        story_id="job_production",
        title="Job production",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="A short opening.",
                dramatic_purpose="Introduce the scene.",
                duration_seconds=1,
                character_ids=["hero"],
            )
        ],
    )
    store = DirectorDraftStore(tmp_path / "director.sqlite3")
    store.create(brief, draft, actor="test")
    store.approve(
        "job_production", expected_version=1, approved_by="test-editor"
    )
    scene = ScenePreviewRequest(
        id="opening", title="Opening", width=320, height=180
    )
    return {
        "story_id": "job_production",
        "scene_requests": {"opening": scene.model_dump(mode="json")},
    }


def wait_for_status(client: TestClient, job_id: str, status: str) -> dict:
    deadline = time.monotonic() + 3
    latest = {}
    while time.monotonic() < deadline:
        response = client.get(f"/api/v1/render-jobs/{job_id}")
        assert response.status_code == 200
        latest = response.json()
        if latest["status"] == status:
            return latest
        time.sleep(0.01)
    raise AssertionError(f"Job did not reach {status}: {latest}")


def test_render_job_api_submits_tracks_progress_and_downloads_zip(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "outputs"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))

    def fake_export(request, output_path, **kwargs):
        path = Path(output_path)
        path.write_bytes(b"fake-zip")
        callback = kwargs["progress_callback"]
        callback(0, 3)
        callback(1, 3)
        callback(3, 3)
        return {
            "path": path,
            "sha256": "ziphash",
            "size_bytes": path.stat().st_size,
            "frame_count": 3,
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_scene_zip", fake_export
    )
    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/render-jobs",
            json={
                "kind": "zip",
                "request": make_request().model_dump(mode="json"),
            },
        )
        assert submitted.status_code == 202
        initial = submitted.json()
        assert initial["status"] in {"queued", "running", "completed"}
        completed = wait_for_status(client, initial["id"], "completed")

        assert completed["progress"] == 1
        assert completed["completed_units"] == 3
        assert completed["total_units"] == 3
        assert completed["download_url"].endswith("/download")

        download = client.get(completed["download_url"])
        assert download.status_code == 200
        assert download.headers["content-type"] == "application/zip"
        assert download.headers["etag"] == '"ziphash"'
        assert download.content == b"fake-zip"


def test_render_job_api_reports_missing_and_not_ready_jobs(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "outputs"))
    with TestClient(app) as client:
        missing = client.get("/api/v1/render-jobs/not-a-job")
        assert missing.status_code == 404


def test_render_job_api_rejects_when_worker_queue_is_full(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setattr(
        "storyrig.api.render_jobs._schedule_render_job", lambda _: False
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/render-jobs",
            json={
                "kind": "zip",
                "request": make_request().model_dump(mode="json"),
            },
        )
        assert response.status_code == 503


def test_render_job_api_cancels_queued_job(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setattr(
        "storyrig.api.render_jobs._schedule_render_job", lambda _: True
    )
    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/render-jobs",
            json={
                "kind": "zip",
                "request": make_request().model_dump(mode="json"),
            },
        )
        assert submitted.status_code == 202
        job_id = submitted.json()["id"]

        cancelled = client.post(f"/api/v1/render-jobs/{job_id}/cancel")
        assert cancelled.status_code == 200
        assert cancelled.json()["status"] == "cancelled"

        repeated = client.post(f"/api/v1/render-jobs/{job_id}/cancel")
        assert repeated.status_code == 409


def test_render_job_api_cancel_unknown_job_returns_404(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    with TestClient(app) as client:
        response = client.post("/api/v1/render-jobs/missing/cancel")
        assert response.status_code == 404


def test_cancellation_winning_after_export_removes_orphaned_artifact(
    tmp_path, monkeypatch
):
    database = tmp_path / "jobs.sqlite3"
    output_root = tmp_path / "outputs"
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(output_root))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    store = RenderJobStore(database)
    store.create(
        "zip",
        make_request().model_dump(mode="json"),
        job_id="cancel-race",
    )

    def finish_then_cancel(request, output_path, **kwargs):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"finished-zip")
        RenderJobStore(database).request_cancel("cancel-race")
        return {
            "path": path,
            "sha256": "race-hash",
            "size_bytes": path.stat().st_size,
            "frame_count": 3,
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_scene_zip", finish_then_cancel
    )
    _execute_render_job("cancel-race")

    job = store.get("cancel-race")
    assert job.status == "cancelled"
    assert not (output_root / "cancel-race.zip").exists()



def test_cleanup_preserves_active_download_then_removes_expired_artifact(
    tmp_path, monkeypatch
):
    database = tmp_path / "jobs.sqlite3"
    output_root = tmp_path / "outputs"
    artifact = output_root / "expired-download.zip"
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"download-me")
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(output_root))
    monkeypatch.setenv("STORYRIG_RENDER_RETENTION_SECONDS", "60")
    store = RenderJobStore(database)
    store.create("zip", make_request().model_dump(mode="json"), job_id="expired-download")
    store.claim("expired-download")
    store.complete(
        "expired-download",
        result_path=str(artifact),
        result_sha256="download-hash",
        result_size_bytes=artifact.stat().st_size,
    )
    with store._connection() as connection:
        connection.execute(
            "UPDATE render_jobs SET updated_at = ? WHERE id = ?",
            ("2020-01-01T00:00:00+00:00", "expired-download"),
        )

    first_download = render_jobs.download_render_job("expired-download")
    second_download = render_jobs.download_render_job("expired-download")
    assert render_jobs._active_downloads["expired-download"] == 2
    assert render_jobs._cleanup_expired_artifacts() == 0
    assert artifact.exists()

    asyncio.run(first_download.background())
    assert render_jobs._active_downloads["expired-download"] == 1
    assert render_jobs._cleanup_expired_artifacts() == 0
    assert artifact.exists()

    asyncio.run(second_download.background())
    assert "expired-download" not in render_jobs._active_downloads
    assert render_jobs._cleanup_expired_artifacts() == 1
    assert not artifact.exists()
    with pytest.raises(RenderJobNotFound):
        store.get("expired-download")


def test_artifact_retention_zero_disables_cleanup(tmp_path, monkeypatch):
    database = tmp_path / "jobs.sqlite3"
    output_root = tmp_path / "outputs"
    artifact = output_root / "kept.zip"
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"keep")
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(output_root))
    monkeypatch.setenv("STORYRIG_RENDER_RETENTION_SECONDS", "0")
    store = RenderJobStore(database)
    store.create("zip", {}, job_id="kept")
    store.claim("kept")
    store.complete(
        "kept",
        result_path=str(artifact),
        result_sha256="keep-hash",
        result_size_bytes=4,
    )
    with store._connection() as connection:
        connection.execute(
            "UPDATE render_jobs SET updated_at = ? WHERE id = ?",
            ("2020-01-01T00:00:00+00:00", "kept"),
        )

    assert render_jobs._cleanup_expired_artifacts() == 0
    assert artifact.exists()
    assert store.get("kept").status == "completed"


def test_periodic_retention_sweeper_repeats_and_cancels_cleanly(monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS", "1")
    calls = []
    original_sleep = asyncio.sleep

    async def quick_sleep(_seconds):
        await original_sleep(0.01)

    async def run_inline(function):
        function()

    monkeypatch.setattr(render_jobs.asyncio, "sleep", quick_sleep)
    monkeypatch.setattr(render_jobs.asyncio, "to_thread", run_inline)

    async def exercise():
        task = asyncio.create_task(render_jobs.run_retention_sweeper())
        await original_sleep(0.06)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    monkeypatch.setattr(render_jobs, "_cleanup_expired_artifacts", lambda: calls.append(True))
    asyncio.run(exercise())
    assert len(calls) >= 2


def test_periodic_retention_sweeper_can_be_disabled(monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS", "0")
    asyncio.run(render_jobs.run_retention_sweeper())


def test_production_render_job_api_queues_multiscene_mp4_and_downloads(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "outputs"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_PRODUCTION_MAX_TOTAL_PIXELS", "100")

    captured = {}

    def fake_export(manifest, scene_requests, output_path, **kwargs):
        from storyrig.render.production import build_production_render_requests

        captured["fps"] = kwargs["fps"]
        captured["dimensions"] = {
            (scene.width, scene.height) for scene in scene_requests.values()
        }
        requests = build_production_render_requests(
            manifest, scene_requests, fps=kwargs["fps"]
        )
        total = sum(len(request.video_frame_times) + 1 for request in requests) + 1
        path = Path(output_path)
        path.write_bytes(b"production-mp4")
        callback = kwargs["progress_callback"]
        callback(2, total)
        callback(total, total)
        return {
            "path": path,
            "sha256": "production-hash",
            "size_bytes": path.stat().st_size,
            "frame_count": 2,
            "scene_count": len(scene_requests),
            "fps": 24,
            "width": 320,
            "height": 180,
            "duration_seconds": 1,
            "video_encoders": ["h264_nvenc"],
            "raster_backends": ["skia-opengl"],
            "raster_renderers": ["NVIDIA GeForce RTX Test"],
            "raster_gpu_verified": True,
            "raster_gpu_devices": ["NVIDIA GeForce RTX Test"],
            "raster_cache": {"hits": 2, "misses": 10, "hit_rate": 0.1667},
            "raster_workers": 1,
            "scene_render_workers": 1,
            "frame_render_workers_per_scene": 1,
            "scene_stage_timings": [
                {
                    "scene_index": 0,
                    "raster_backend": "skia-opengl",
                    "raster_renderer": "NVIDIA GeForce RTX Test",
                    "stage_timings_seconds": {
                        "svg_rasterization_and_png_cache": 0.5,
                        "ffmpeg_encode": 0.25,
                    },
                }
            ],
            "stage_timings_seconds": {
                "parallel_scene_render_total": 0.8,
                "concat_and_audio_mix": 0.1,
                "final_validation_and_finalize": 0.2,
                "sha256": 0.01,
            },
            "stage_throughput_fps": {
                "svg_rasterization_and_png_cache": 48.0,
                "ffmpeg_encode": 96.0,
            },
            "quality": {
                "black_segments": [],
                "silence_segments": [],
                "peak_level_dbfs": -2.0,
                "clipping_detected": False,
                "warnings": [],
            },
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_production_video", fake_export
    )
    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/render-jobs/production", json=make_production_submission(tmp_path)
        )
        assert submitted.status_code == 202
        initial = submitted.json()
        completed = wait_for_status(client, initial["id"], "completed")

        assert completed["kind"] == "mp4"
        assert completed["progress"] == 1
        assert completed["result"]["scene_count"] == 1
        assert captured["fps"] == 24
        assert captured["dimensions"] == {(1280, 720)}
        assert completed["result"]["quality"]["peak_level_dbfs"] == -2.0
        assert completed["result"]["quality"]["warnings"] == []
        assert completed["result"]["raster_backends"] == ["skia-opengl"]
        assert completed["result"]["raster_renderers"] == ["NVIDIA GeForce RTX Test"]
        assert completed["result"]["raster_gpu_verified"] is True
        assert completed["result"]["raster_gpu_devices"] == ["NVIDIA GeForce RTX Test"]
        assert completed["result"]["raster_cache"]["hits"] == 2
        assert completed["result"]["scene_stage_timings"][0]["stage_timings_seconds"][
            "svg_rasterization_and_png_cache"
        ] == 0.5
        assert completed["result"]["stage_timings_seconds"]["parallel_scene_render_total"] == 0.8
        assert completed["result"]["stage_throughput_fps"]["ffmpeg_encode"] == 96.0
        download = client.get(completed["download_url"])
        assert download.status_code == 200
        assert download.headers["content-type"] == "video/mp4"
        assert download.headers["etag"] == '"production-hash"'
        assert download.content == b"production-mp4"


def test_production_render_job_rejects_missing_scene_compositions(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    submission = make_production_submission(tmp_path)
    submission["scene_requests"] = {}

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/render-jobs/production", json=submission
        )

    assert response.status_code == 422
    assert "Missing scene compositions" in response.text


def test_production_render_job_accepts_unapproved_director_project(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    brief = StoryBrief(
        story_id="pending_production",
        title="Pending production",
        premise="A small story that has not been approved yet.",
        genre="adventure",
        tone="hopeful",
        target_duration_seconds=5,
        desired_scene_count=1,
        cast_ids=["hero"],
    )
    draft = StoryDraft(
        story_id="pending_production",
        title="Pending production",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="A short opening.",
                dramatic_purpose="Introduce the scene.",
                duration_seconds=1,
                character_ids=["hero"],
            )
        ],
    )
    DirectorDraftStore(tmp_path / "director.sqlite3").create(
        brief, draft, actor="test"
    )
    scene = ScenePreviewRequest(
        id="opening", title="Opening", width=320, height=180
    )

    from storyrig.api import render_jobs

    monkeypatch.setattr(render_jobs, "_schedule_render_job", lambda job_id: True)
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/render-jobs/production",
            json={
                "story_id": "pending_production",
                "scene_requests": {"opening": scene.model_dump(mode="json")},
            },
        )

    assert response.status_code == 202
    assert response.json()["kind"] == "mp4"
    assert response.json()["status"] == "queued"


def test_production_render_job_uses_saved_scene_compositions(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "outputs"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    (audio_root / "theme.mp3").write_bytes(b"audio")
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))

    database = tmp_path / "director.sqlite3"
    brief = StoryBrief(
        story_id="saved-production",
        title="Saved production",
        premise="A story with saved scene layouts.",
        genre="adventure",
        tone="hopeful",
        target_duration_seconds=5,
        desired_scene_count=1,
        cast_ids=["hero"],
    )
    draft = StoryDraft(
        story_id="saved-production",
        title="Saved production",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="The opening scene.",
                dramatic_purpose="Introduce the story.",
                duration_seconds=1,
                character_ids=["hero"],
            )
        ],
    )
    director_store = DirectorDraftStore(database)
    director_store.create(brief, draft, actor="test")
    from storyrig.core.production_audio import ProductionAudioMixStore
    from storyrig.core.scene_compositions import SceneCompositionStore
    from storyrig.render.scene_svg import AudioDucking, AudioTrack

    composition = ScenePreviewRequest(
        id="opening", title="Opening", width=320, height=180
    )
    SceneCompositionStore(database).save(
        "saved-production",
        {"opening": composition.model_dump(mode="json")},
        expected_version=0,
        actor="studio",
    )
    ProductionAudioMixStore(database).save(
        "saved-production",
        [AudioTrack(file="theme.mp3", start_seconds=0.5, volume=0.7,
                    role="music", ducking=AudioDucking(ratio=6))],
        expected_version=0,
        actor="studio",
    )
    director_store.approve(
        "saved-production", expected_version=1, approved_by="reviewer"
    )
    studio_timeline = AnimationTimeline(
        id="saved-studio-timeline",
        duration_seconds=1,
        events=[
            TimelineEvent(
                id="studio-camera-marker",
                time_seconds=0.5,
                name="camera.preview-authored",
            )
        ],
    )
    director_store.save_timeline(
        "saved-production",
        studio_timeline,
        expected_version=0,
        actor="studio",
    )

    seen = {}

    def fake_export(manifest, scene_requests, output_path, **kwargs):
        seen["scene_ids"] = sorted(scene_requests)
        seen["audio_tracks"] = kwargs["audio_tracks"]
        seen["timeline_id"] = manifest.timeline.id
        seen["timeline_events"] = [event.name for event in manifest.timeline.events]
        path = Path(output_path)
        path.write_bytes(b"saved-production-mp4")
        total = sum(
            len(request.video_frame_times) + 1
            for request in __import__(
                "storyrig.render.production", fromlist=["build_production_render_requests"]
            ).build_production_render_requests(
                manifest, scene_requests, fps=kwargs["fps"]
            )
        ) + 1
        kwargs["progress_callback"](total, total)
        return {
            "path": path,
            "sha256": "saved-production-hash",
            "size_bytes": path.stat().st_size,
            "frame_count": 2,
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_production_video", fake_export
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/render-jobs/production",
            json={"story_id": "saved-production"},
        )
        assert response.status_code == 202
        completed = wait_for_status(client, response.json()["id"], "completed")
        assert completed["status"] == "completed"
        assert seen["scene_ids"] == ["opening"]
        assert seen["timeline_id"] == "saved-studio-timeline"
        assert seen["timeline_events"] == ["camera.preview-authored"]
        assert seen["audio_tracks"][0].file == "theme.mp3"
        assert seen["audio_tracks"][0].start_seconds == 0.5
        assert seen["audio_tracks"][0].role == "music"
        assert seen["audio_tracks"][0].ducking.ratio == 6


def test_production_render_job_rejects_missing_audio_before_queueing(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    submission = make_production_submission(tmp_path)
    submission["audio_tracks"] = [
        {"file": "missing-score.wav", "start_seconds": 0, "volume": 1}
    ]

    with TestClient(app) as client:
        response = client.post("/api/v1/render-jobs/production", json=submission)

    assert response.status_code == 422
    assert "Audio file is missing or outside STORYRIG_AUDIO_ROOT" in response.text


def test_single_scene_render_job_rejects_missing_audio_before_queueing(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    request = make_request().model_copy(
        update={"audio_tracks": [AudioTrack(file="missing-score.wav")]}
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/render-jobs",
            json={"kind": "mp4", "request": request.model_dump(mode="json")},
        )

    assert response.status_code == 422
    assert "Audio file is missing or outside STORYRIG_AUDIO_ROOT" in response.text


def test_zip_render_job_rejects_audio_tracks():
    from pydantic import ValidationError

    from storyrig.api.render_jobs import RenderJobSubmission

    request = make_request().model_copy(
        update={"audio_tracks": [AudioTrack(file="score.wav")]}
    )
    with pytest.raises(ValidationError, match="only supported for MP4"):
        RenderJobSubmission(kind="zip", request=request)

def test_render_job_event_stream_emits_terminal_snapshot(tmp_path, monkeypatch):
    database = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    store = RenderJobStore(database)
    store.create("zip", make_request().model_dump(mode="json"), job_id="event-stream")
    store.claim("event-stream")
    store.update_progress("event-stream", completed_units=1, total_units=1)
    store.complete(
        "event-stream",
        result_path=str(tmp_path / "event-stream.zip"),
        result_sha256="event-hash",
        result_size_bytes=10,
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/render-jobs/event-stream/events")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: render-job" in response.text
    assert '"status":"completed"' in response.text
    assert '"progress":1.0' in response.text
    assert '"download_url":"/api/v1/render-jobs/event-stream/download"' in response.text


def test_render_job_event_stream_returns_404_for_unknown_job(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    with TestClient(app) as client:
        response = client.get("/api/v1/render-jobs/missing/events")
    assert response.status_code == 404



def test_single_scene_mp4_render_job_progress_matches_encoded_frames(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "outputs"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))

    def fake_export(request, output_path, **kwargs):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"fake-mp4")
        total = len(request.video_frame_times) + 1
        kwargs["progress_callback"](total, total)
        return {
            "path": path,
            "sha256": "single-scene-mp4-hash",
            "size_bytes": path.stat().st_size,
            "frame_count": len(request.video_frame_times),
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_scene_video", fake_export
    )
    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/render-jobs",
            json={"kind": "mp4", "request": make_request().model_dump(mode="json")},
        )
        assert submitted.status_code == 202
        completed = wait_for_status(client, submitted.json()["id"], "completed")

    assert completed["completed_units"] == 3
    assert completed["total_units"] == 3
    assert completed["progress"] == 1

def test_frame_inspector_replays_camera_state_at_production_frame_cadence(
    tmp_path, monkeypatch
):
    database = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    request = make_request()
    store = RenderJobStore(database)
    store.create("zip", request.model_dump(mode="json"), job_id="camera-replay")
    store.claim("camera-replay")
    store.complete(
        "camera-replay",
        result_path=str(tmp_path / "camera-replay.zip"),
        result_sha256="camera-replay-hash",
        result_size_bytes=1,
    )

    observed = []

    def fake_render_scene_frame(frame_request, *, charai_svg=None):
        observed.append(frame_request)
        camera_x = float(len(observed))
        return {
            "camera_state": {"x": camera_x, "y": 90.0, "zoom": 1.0},
            "camera_viewport": {"x": camera_x, "y": 0.0, "width": 320.0,
                                "height": 180.0, "zoom": 1.0},
            "character_positions": {},
            "svg": f"<svg>{camera_x}</svg>",
        }

    monkeypatch.setattr(render_jobs, "render_scene_frame", fake_render_scene_frame)

    result = render_jobs.inspect_render_job_frame(
        "camera-replay", scene_id="job_scene", time_seconds=0.75
    )

    assert len(observed) == 3
    assert [item.time_seconds for item in observed] == [0.0, 0.5, 0.75]
    assert [item.previous_time_seconds for item in observed] == [-1, 0.0, 0.5]
    assert observed[0].previous_camera is None
    assert observed[1].previous_camera.x == 1.0
    assert observed[2].previous_camera.x == 2.0
    assert all(item.camera_smoothing_seconds == 0.35 for item in observed)
    assert all(item.camera_dead_zone == 0.06 for item in observed)
    assert result["camera_replay_frames"] == 3
    assert result["camera_state"]["x"] == 3.0
    assert result["svg"] == "<svg>3.0</svg>"


def test_frame_inspector_can_return_production_raster_png(tmp_path, monkeypatch):
    database = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    request = make_request()
    store = RenderJobStore(database)
    store.create("zip", request.model_dump(mode="json"), job_id="png-inspector")
    store.claim("png-inspector")
    store.complete(
        "png-inspector",
        result_path=str(tmp_path / "png-inspector.zip"),
        result_sha256="png-inspector-hash",
        result_size_bytes=1,
    )

    from storyrig.api import render_jobs

    png_path = tmp_path / "frame.png"
    png_path.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
    captured = {}

    def fake_rasterize(svg, cache_root, *, width, height):
        captured.update(svg=svg, width=width, height=height)
        return type(
            "Rasterized", (),
            {
                "path": png_path,
                "backend": "chromium",
                "renderer": "Chromium",
                "cache_hit": False,
            },
        )()

    monkeypatch.setattr(render_jobs, "render_scene_frame", lambda *args, **kwargs: {
        "camera_state": {"x": 0.0, "y": 90.0, "zoom": 1.0},
        "camera_viewport": {"x": 0.0, "y": 0.0, "width": 320.0,
                            "height": 180.0, "zoom": 1.0},
        "character_positions": {},
        "svg": '<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>',
    })
    monkeypatch.setattr(render_jobs, "rasterize_svg", fake_rasterize)
    monkeypatch.setattr(render_jobs, "_resolve_asset_urls", lambda svg, root: svg)

    response = render_jobs.inspect_render_job_frame(
        "png-inspector", scene_id="job_scene", time_seconds=0.0,
        output_format="png",
    )

    assert response.path == png_path
    assert response.media_type == "image/png"
    assert response.headers["X-StoryRig-Raster-Backend"] == "chromium"
    assert captured["width"] == request.scene.width
    assert captured["height"] == request.scene.height
    assert "<rect/>" in captured["svg"]


def test_frame_inspector_can_extract_encoded_mp4_frame(tmp_path, monkeypatch):
    database = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(database))
    request = make_request()
    video_path = tmp_path / "encoded.mp4"
    video_path.write_bytes(b"fixture")
    store = RenderJobStore(database)
    store.create("mp4", request.model_dump(mode="json"), job_id="mp4-inspector")
    store.claim("mp4-inspector")
    store.complete(
        "mp4-inspector",
        result_path=str(video_path),
        result_sha256="encoded-hash",
        result_size_bytes=video_path.stat().st_size,
    )

    from storyrig.api import render_jobs

    def fake_run(command, **kwargs):
        output_path = Path(command[-1])
        output_path.write_bytes(b"\\x89PNG\\r\\n\\x1a\\nfixture")
        return type("Completed", (), {"returncode": 0, "stderr": ""})()

    monkeypatch.setattr(render_jobs.subprocess, "run", fake_run)
    monkeypatch.setattr(render_jobs.shutil, "which", lambda executable: "ffmpeg")

    response = render_jobs.inspect_render_job_frame(
        "mp4-inspector",
        scene_id="job_scene",
        time_seconds=0.5,
        output_format="mp4",
    )

    assert response.media_type == "image/png"
    assert response.headers["X-StoryRig-Frame-Source"] == "encoded-mp4"
    assert response.filename.endswith("-mp4.png")