from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import BoundedSemaphore
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from storyrig.api.routes import _asset_root, _render_cache_root, _validate_scene_assets
from storyrig.core.render_jobs import (
    RenderJob,
    RenderJobConflict,
    RenderJobNotFound,
    RenderJobStore,
)
from storyrig.render.archive import export_scene_zip
from storyrig.render.cancellation import RenderCancelledError
from storyrig.render.scene_svg import SceneRenderRequest
from storyrig.render.video import export_scene_video

router = APIRouter(prefix="/api/v1/render-jobs", tags=["render-jobs"])
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="storyrig-render")
_capacity = BoundedSemaphore(10)


class RenderJobSubmission(BaseModel):
    kind: Literal["zip", "mp4"]
    request: SceneRenderRequest


def _store() -> RenderJobStore:
    return RenderJobStore(
        os.environ.get("STORYRIG_RENDER_JOB_DB", ".storyrig/render-jobs.sqlite3")
    )


def _output_root() -> Path:
    root = Path(
        os.environ.get("STORYRIG_RENDER_OUTPUT_ROOT", ".storyrig/render-outputs")
    )
    root.mkdir(parents=True, exist_ok=True)
    return root.resolve()


def _serialize_job(job: RenderJob) -> dict[str, object]:
    return {
        "id": job.id,
        "kind": job.kind,
        "status": job.status,
        "cancel_requested": job.cancel_requested,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "completed_units": job.completed_units,
        "total_units": job.total_units,
        "progress": job.progress,
        "result_size_bytes": job.result_size_bytes,
        "error": job.error,
        "download_url": (
            f"/api/v1/render-jobs/{job.id}/download"
            if job.status == "completed"
            else None
        ),
    }


def _execute_render_job(job_id: str) -> None:
    store = _store()
    output: Path | None = None
    try:
        job = store.claim(job_id)
        request = SceneRenderRequest.model_validate(job.request)
        _validate_scene_assets(request.scene)
        total_frames = len(request.frame_times)
        total_units = total_frames + (1 if job.kind == "mp4" else 0)
        store.update_progress(
            job_id, completed_units=0, total_units=total_units
        )
        output = _output_root() / f"{job_id}.{job.kind}"

        def report_progress(completed: int, total: int) -> None:
            store.update_progress(
                job_id, completed_units=completed, total_units=total
            )

        def cancel_check() -> bool:
            return store.cancellation_requested(job_id)

        if job.kind == "zip":
            result = export_scene_zip(
                request,
                output,
                cache_root=_render_cache_root(),
                asset_root=_asset_root(),
                progress_callback=report_progress,
                cancel_check=cancel_check,
            )
        else:
            result = export_scene_video(
                request,
                output,
                cache_root=_render_cache_root(),
                asset_root=_asset_root(),
                progress_callback=report_progress,
                cancel_check=cancel_check,
            )
        store.complete(
            job_id,
            result_path=str(result["path"]),
            result_sha256=str(result["sha256"]),
            result_size_bytes=int(result["size_bytes"]),
        )
    except Exception as exc:
        try:
            current = store.get(job_id)
            if current.status == "running":
                if current.cancel_requested or isinstance(exc, RenderCancelledError):
                    if output is not None:
                        output.unlink(missing_ok=True)
                    store.mark_cancelled(job_id)
                else:
                    store.fail(job_id, error=f"{type(exc).__name__}: {exc}")
        except Exception:
            # The original render failure must not escape the worker thread.
            pass


def _schedule_render_job(job_id: str) -> bool:
    if not _capacity.acquire(blocking=False):
        return False

    def run() -> None:
        try:
            _execute_render_job(job_id)
        finally:
            _capacity.release()

    try:
        _executor.submit(run)
    except RuntimeError:
        _capacity.release()
        return False
    return True


def recover_and_schedule_render_jobs() -> None:
    """Recover interrupted jobs and resume queued work on single-process startup."""
    store = _store()
    store.recover_interrupted()
    for job in store.list_queued(limit=100):
        if not _schedule_render_job(job.id):
            break


@router.post("", status_code=202)
def submit_render_job(submission: RenderJobSubmission) -> dict[str, object]:
    _validate_scene_assets(submission.request.scene)
    job = _store().create(
        submission.kind,
        submission.request.model_dump(mode="json"),
    )
    if not _schedule_render_job(job.id):
        _store().delete_queued(job.id)
        raise HTTPException(
            status_code=503,
            detail="Render worker queue is full. Retry the submission shortly.",
        )
    return _serialize_job(job)


@router.post("/{job_id}/cancel")
def cancel_render_job(job_id: str) -> dict[str, object]:
    try:
        job = _store().request_cancel(job_id)
        return _serialize_job(job)
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc
    except RenderJobConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/{job_id}")
def read_render_job(job_id: str) -> dict[str, object]:
    try:
        return _serialize_job(_store().get(job_id))
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc


@router.get("/{job_id}/download")
def download_render_job(job_id: str) -> FileResponse:
    try:
        job = _store().get(job_id)
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc
    if job.status != "completed" or not job.result_path:
        raise HTTPException(status_code=409, detail="Render job is not completed.")
    root = _output_root()
    path = Path(job.result_path).resolve()
    if root not in path.parents or not path.is_file():
        raise HTTPException(status_code=404, detail="Render output is no longer available.")
    media_type = "application/zip" if job.kind == "zip" else "video/mp4"
    return FileResponse(
        path,
        media_type=media_type,
        filename=f"{job.id}.{job.kind}",
        headers={
            "ETag": f'"{job.result_sha256}"',
            "Cache-Control": "private, no-store",
            "X-StoryRig-Export-Bytes": str(job.result_size_bytes),
        },
    )
