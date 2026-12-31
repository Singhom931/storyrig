from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from threading import BoundedSemaphore, Lock
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field, model_validator
from starlette.background import BackgroundTask

from storyrig.animation.timeline import AnimationTimeline, _slice_motion_clip
from storyrig.api.routes import (
    _asset_root,
    _dialogue_store,
    _director_store,
    _render_cache_root,
    _scene_composition_store,
    _validate_scene_assets,
)
from storyrig.core.compat import UTC
from storyrig.core.dialogue import DialogueTrack
from storyrig.core.director import StoryDraft
from storyrig.core.director_store import DirectorDraftNotFound
from storyrig.core.production import ProductionManifest, compile_production_manifest
from storyrig.core.production_audio import ProductionAudioMixStore
from storyrig.core.render_diagnostics import (
    read_render_diagnostics,
    record_render_diagnostic,
)
from storyrig.core.render_jobs import (
    RenderJob,
    RenderJobConflict,
    RenderJobNotFound,
    RenderJobStore,
)
from storyrig.render.archive import _resolve_asset_urls, export_scene_zip
from storyrig.render.cancellation import RenderCancelledError
from storyrig.render.dialogue import (
    compile_dialogue_audio_tracks,
    compile_dialogue_viseme_clips,
)
from storyrig.render.production import (
    build_production_render_requests,
    export_production_video,
)
from storyrig.render.profiles import RenderProfileName, apply_render_profile
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import (
    AudioTrack,
    CameraState,
    SceneFrameRequest,
    ScenePreviewRequest,
    SceneRenderRequest,
    render_charai_svg_frames,
    render_scene_frame,
)
from storyrig.render.video import export_scene_video

router = APIRouter(prefix="/api/v1/render-jobs", tags=["render-jobs"])
_logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="storyrig-render")
_capacity = BoundedSemaphore(10)
_download_lock = Lock()
_active_downloads: dict[str, int] = {}


class RenderJobSubmission(BaseModel):
    kind: Literal["zip", "mp4"]
    request: SceneRenderRequest
    diagnostics: bool = True

    @model_validator(mode="after")
    def validate_audio_export_kind(self) -> RenderJobSubmission:
        if self.kind == "zip" and self.request.audio_tracks:
            raise ValueError("Audio tracks are only supported for MP4 exports.")
        return self


class ProductionRenderJobSubmission(BaseModel):
    story_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    scene_requests: dict[str, ScenePreviewRequest] | None = None
    audio_tracks: list[AudioTrack] | None = None
    render_profile: RenderProfileName = "standard"
    diagnostics: bool = True


def _bind_saved_project_timeline(manifest: ProductionManifest) -> ProductionManifest:
    """Use the same saved animation timeline that the Full-story preview samples."""
    record = _director_store().get_timeline(manifest.story_id)
    raw_timeline = record.get("timeline")
    if raw_timeline is None:
        return manifest

    timeline = AnimationTimeline.model_validate(raw_timeline)
    duration = manifest.duration_seconds
    if timeline.duration_seconds > duration:
        clipped_placements = []
        for placement in timeline.clips:
            if placement.start_seconds >= duration:
                continue
            if placement.end_seconds > duration:
                source_end = (duration - placement.start_seconds) * placement.speed
                clipped_clip = _slice_motion_clip(
                    placement.clip, 0.0, source_end, "production"
                )
                placement = placement.model_copy(update={"clip": clipped_clip})
            clipped_placements.append(placement)

        placements_by_id = {item.id: item for item in clipped_placements}
        transitions = []
        for transition in timeline.transitions:
            source = placements_by_id.get(transition.from_clip_id)
            target = placements_by_id.get(transition.to_clip_id)
            if source is None or target is None or transition.start_seconds >= duration:
                continue
            end = min(
                transition.end_seconds,
                duration,
                source.end_seconds,
                target.end_seconds,
            )
            if end > transition.start_seconds:
                transitions.append(transition.model_copy(update={"end_seconds": end}))

        timeline = AnimationTimeline.model_validate({
            **timeline.model_dump(),
            "duration_seconds": duration,
            "clips": [item.model_dump() for item in clipped_placements],
            "transitions": [item.model_dump() for item in transitions],
            "events": [
                item.model_dump()
                for item in timeline.events
                if item.time_seconds <= duration
            ],
        })
    elif timeline.duration_seconds < duration:
        # Match the preview's story-duration padding while retaining all authored
        # clips and events exactly as saved.
        timeline = timeline.model_copy(update={"duration_seconds": duration})

    return manifest.model_copy(update={"timeline": timeline})


def _retention_sweep_interval_seconds() -> int:
    try:
        interval = int(
            os.environ.get("STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS", "3600")
        )
    except ValueError as exc:
        raise RuntimeError(
            "STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS must be an integer."
        ) from exc
    if interval < 0:
        raise RuntimeError(
            "STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS cannot be negative."
        )
    return interval


async def run_retention_sweeper() -> None:
    """Periodically remove expired artifacts without blocking the event loop."""
    interval = _retention_sweep_interval_seconds()
    if interval == 0:
        return
    while True:
        await asyncio.sleep(interval)
        try:
            await asyncio.to_thread(_cleanup_expired_artifacts)
        except Exception:
            _logger.exception("Periodic render artifact cleanup failed.")


def _retention_seconds() -> int:
    try:
        seconds = int(os.environ.get("STORYRIG_RENDER_RETENTION_SECONDS", "604800"))
    except ValueError as exc:
        raise RuntimeError("STORYRIG_RENDER_RETENTION_SECONDS must be an integer.") from exc
    if seconds < 0:
        raise RuntimeError("STORYRIG_RENDER_RETENTION_SECONDS cannot be negative.")
    return seconds


def _release_download(job_id: str) -> None:
    with _download_lock:
        active = _active_downloads.get(job_id, 0)
        if active <= 1:
            _active_downloads.pop(job_id, None)
        else:
            _active_downloads[job_id] = active - 1


def _cleanup_expired_artifacts() -> int:
    retention = _retention_seconds()
    if retention == 0:
        return 0
    cutoff = (datetime.now(UTC) - timedelta(seconds=retention)).isoformat()
    store = _store()
    root = _output_root()
    removed = 0
    # The lock makes download registration and deletion mutually exclusive in
    # this single-process worker model.
    with _download_lock:
        for job in store.list_expired_completed(before=cutoff):
            if _active_downloads.get(job.id, 0):
                continue
            path = Path(job.result_path or "").resolve()
            if root not in path.parents:
                continue
            try:
                path.unlink(missing_ok=True)
            except OSError:
                continue
            if store.delete_completed(job.id):
                removed += 1
    return removed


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


def _validate_audio_track_files(tracks: list[AudioTrack]) -> None:
    audio_root = Path(
        os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
    ).resolve()
    for track in tracks:
        audio_path = (audio_root / track.file).resolve()
        if audio_root not in audio_path.parents or not audio_path.is_file():
            raise ValueError(
                f"Audio file is missing or outside STORYRIG_AUDIO_ROOT: {track.file}"
            )





def _charai_diagnostic_positions(scene: ScenePreviewRequest) -> list[dict[str, object]]:
    """Describe CharAI placement without reading a nonexistent per-actor y field.

    CharAI actors are positioned horizontally; their vertical anchor is the
    scene ground line shared by the rendered CharAI stage.
    """
    return [
        {"id": item.id, "x": item.x, "ground_y": scene.ground_y}
        for item in scene.charai_characters
    ]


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
        "result": job.result,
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
        production_payload = "production_manifest" in job.request
        diagnostics_enabled = bool(job.request.get("diagnostics", False))
        def trace(stage: str, status: str, details: dict[str, object] | None = None) -> None:
            if diagnostics_enabled:
                record_render_diagnostic(job_id, stage, status, details)
        trace("worker", "started", {"kind": job.kind, "production": production_payload})
        if production_payload:
            manifest = ProductionManifest.model_validate(job.request["production_manifest"])
            dialogue_record = _dialogue_store().get(manifest.story_id)
            if dialogue_record["track"] is not None:
                saved_dialogue = DialogueTrack.model_validate(dialogue_record["track"])
                viseme_clips = compile_dialogue_viseme_clips(
                    saved_dialogue,
                    timeline_duration=manifest.duration_seconds,
                    use_rhubarb=True,
                )
                manifest = manifest.model_copy(
                    update={
                        "timeline": manifest.timeline.model_copy(
                            update={
                                "clips": [*manifest.timeline.clips, *viseme_clips]
                            }
                        )
                    }
                )
            audio_tracks = [
                AudioTrack.model_validate(value)
                for value in job.request.get("audio_tracks", [])
            ]
            scene_requests = {
                scene_id: ScenePreviewRequest.model_validate(value)
                for scene_id, value in job.request["scene_requests"].items()
            }
            trace("manifest", "ready", {
                "story_id": manifest.story_id,
                "duration_seconds": manifest.duration_seconds,
                "timeline_id": manifest.timeline.id,
                "timeline_clips": len(manifest.timeline.clips),
                "timeline_channels": sorted(
                    {
                        track.channel
                        for placement in manifest.timeline.clips
                        for track in placement.clip.tracks
                    }
                ),
                "scene_count": len(scene_requests),
            })
            requests = build_production_render_requests(manifest, scene_requests)
            trace("scene_composition", "ready", {
                "scenes": [{
                    "scene_id": request.scene.id,
                    "width": request.scene.width,
                    "height": request.scene.height,
                    "camera": {
                        "mode": request.scene.camera_mode,
                        "x": request.scene.camera_x,
                        "y": request.scene.camera_y,
                        "zoom": request.scene.camera_zoom,
                        "padding": request.scene.camera_padding,
                    },
                    "environment_layers": [
                        {"id": layer.id, "shape_count": len(layer.shapes)}
                        for layer in request.scene.environment_layers
                    ],
                    "rig_characters": [item.definition.id for item in request.scene.characters],
                    "charai_characters": _charai_diagnostic_positions(request.scene),
                    "props": [item.definition.id for item in request.scene.loose_props],
                    "timeline_offset_seconds": request.timeline_offset_seconds,
                    "render_duration_seconds": request.duration_seconds,
                } for request in requests]
            })
            requests, render_fps = apply_render_profile(
                requests, job.request.get("render_profile", "source")
            )
            scene_requests = {request.scene.id: request.scene for request in requests}
            for request in requests:
                _validate_scene_assets(request.scene)
            total_units = (
                sum(len(request.video_frame_times) + 1 for request in requests) + 1
            )
        else:
            request = SceneRenderRequest.model_validate(job.request)
            _validate_scene_assets(request.scene)
            total_frames = len(
                request.video_frame_times if job.kind == "mp4" else request.frame_times
            )
            total_units = total_frames + (1 if job.kind == "mp4" else 0)
        store.update_progress(job_id, completed_units=0, total_units=total_units)
        output = _output_root() / f"{job_id}.{job.kind}"

        def report_progress(completed: int, total: int) -> None:
            store.update_progress(
                job_id, completed_units=completed, total_units=total
            )

        def cancel_check() -> bool:
            return store.cancellation_requested(job_id)

        if production_payload:
            trace(
                "render_pipeline",
                "started",
                {
                    "scene_count": len(scene_requests),
                    "render_profile": job.request.get("render_profile", "source"),
                },
            )
            result = export_production_video(
                manifest,
                scene_requests,
                str(output),
                cache_root=str(_render_cache_root()),
                asset_root=str(_asset_root()),
                audio_tracks=audio_tracks,
                audio_root=str(Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio"))),
                fps=render_fps,
                timeout_seconds=max(
                    1,
                    int(os.environ.get("STORYRIG_PRODUCTION_RENDER_TIMEOUT_SECONDS", "7200")),
                ),
                progress_callback=report_progress,
                cancel_check=cancel_check,
            )
        elif job.kind == "zip":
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
                audio_root=Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")),
                progress_callback=report_progress,
                cancel_check=cancel_check,
            )
        trace(
            "render_pipeline",
            "completed",
            {
                key: result.get(key)
                for key in (
                    "scene_count",
                    "frame_count",
                    "fps",
                    "width",
                    "height",
                    "duration_seconds",
                    "video_encoder",
                    "video_encoders",
                    "raster_backend",
                    "raster_renderer",
                    "raster_gpu_verified",
                    "raster_gpu_devices",
                    "stage_timings_seconds",
                    "production_timings_seconds",
                )
                if key in result
            },
        )
        result_data = {
            key: result[key]
            for key in (
                "scene_count",
                "frame_count",
                "fps",
                "width",
                "height",
                "duration_seconds",
                "video_encoders",
                "video_encoder",
                "raster_backend",
                "raster_renderer",
                "raster_backends",
                "raster_renderers",
                "raster_gpu_verified",
                "raster_gpu_devices",
                "raster_cache",
                "raster_workers",
                "scene_render_workers",
                "frame_render_workers_per_scene",
                "scene_stage_timings",
                "stage_timings_seconds",
                "stage_throughput_fps",
                "quality",
            )
            if key in result
        }
        store.complete(
            job_id,
            result_path=str(result["path"]),
            result_sha256=str(result["sha256"]),
            result_size_bytes=int(result["size_bytes"]),
            result_data=result_data or None,
        )
    except Exception as exc:
        if "diagnostics_enabled" in locals() and diagnostics_enabled:
            record_render_diagnostic(
                job_id,
                "worker",
                "failed",
                {"error_type": type(exc).__name__, "error": str(exc)[:2000]},
            )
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
    _cleanup_expired_artifacts()
    store = _store()
    store.recover_interrupted()
    for job in store.list_queued(limit=100):
        if not _schedule_render_job(job.id):
            break


@router.post("", status_code=202)
def submit_render_job(submission: RenderJobSubmission) -> dict[str, object]:
    _cleanup_expired_artifacts()
    _validate_scene_assets(submission.request.scene)
    if submission.kind == "mp4":
        try:
            _validate_audio_track_files(submission.request.audio_tracks)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    job = _store().create(
        submission.kind,
        {**submission.request.model_dump(mode="json"), "diagnostics": submission.diagnostics},
    )
    if not _schedule_render_job(job.id):
        _store().delete_queued(job.id)
        raise HTTPException(
            status_code=503,
            detail="Render worker queue is full. Retry the submission shortly.",
        )
    return _serialize_job(job)


@router.post("/production", status_code=202)
def submit_production_render_job(
    submission: ProductionRenderJobSubmission,
) -> dict[str, object]:
    """Queue a director story for multi-scene MP4 export without an approval lock."""
    try:
        project = _director_store().get(submission.story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail="Director project not found.") from exc
    try:
        draft = StoryDraft.model_validate(project.draft)
        manifest = compile_production_manifest(draft, require_approval=False)
        manifest = _bind_saved_project_timeline(manifest)
        scene_requests = submission.scene_requests
        if scene_requests is None:
            stored = _scene_composition_store().get(submission.story_id)
            scene_requests = {
                scene_id: ScenePreviewRequest.model_validate(value)
                for scene_id, value in stored["scene_requests"].items()
            }
        if not scene_requests:
            raise ValueError(
                "Missing scene compositions: save the scene layouts before rendering."
            )
        requests = build_production_render_requests(manifest, scene_requests)
        requests, _ = apply_render_profile(
            requests, submission.render_profile
        )
        for request in requests:
            _validate_scene_assets(request.scene)
        audio_database = os.environ.get(
            "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
        )
        saved_mix = ProductionAudioMixStore(audio_database).get(submission.story_id)
        authored_tracks = (
            submission.audio_tracks
            if submission.audio_tracks is not None
            else [
                AudioTrack.model_validate(value)
                for value in saved_mix["tracks"]
            ]
        )
        dialogue_record = _dialogue_store().get(submission.story_id)
        saved_dialogue = (
            DialogueTrack.model_validate(dialogue_record["track"])
            if dialogue_record["track"] is not None
            else None
        )
        dialogue_tracks = compile_dialogue_audio_tracks(saved_dialogue)
        audio_tracks = [*authored_tracks, *dialogue_tracks]
        _validate_audio_track_files(audio_tracks)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    _cleanup_expired_artifacts()
    payload = {
        "production_manifest": manifest.model_dump(mode="json"),
        "scene_requests": {
            scene_id: scene.model_dump(mode="json")
            for scene_id, scene in scene_requests.items()
        },
        "audio_tracks": [
            track.model_dump(mode="json") for track in audio_tracks
        ],
        "render_profile": submission.render_profile,
        "diagnostics": submission.diagnostics,
    }
    job = _store().create("mp4", payload)
    if not _schedule_render_job(job.id):
        _store().delete_queued(job.id)
        raise HTTPException(
            status_code=503,
            detail="Render worker queue is full. Retry the submission shortly.",
        )
    return _serialize_job(job)


@router.get("/{job_id}/inspect-frame", response_model=None)
def inspect_render_job_frame(
    job_id: str,
    scene_id: str,
    time_seconds: float = 0.0,
    output_format: Literal["svg", "png", "mp4"] = "svg",
) -> dict[str, object] | FileResponse:
    """Render one on-demand diagnostic frame using the production timeline."""
    import math

    if not math.isfinite(time_seconds) or time_seconds < 0:
        raise HTTPException(status_code=422, detail="time_seconds must be finite and non-negative.")
    try:
        job = _store().get(job_id)
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc
    if job.status not in {"completed", "failed"}:
        raise HTTPException(
            status_code=409,
            detail="Frame inspection is available after rendering finishes.",
        )

    try:
        if "production_manifest" in job.request:
            manifest = ProductionManifest.model_validate(job.request["production_manifest"])
            scene_requests = {
                key: ScenePreviewRequest.model_validate(value)
                for key, value in job.request["scene_requests"].items()
            }
            requests = build_production_render_requests(manifest, scene_requests)
            requests, _ = apply_render_profile(
                requests, job.request.get("render_profile", "source")
            )
        else:
            request = SceneRenderRequest.model_validate(job.request)
            requests = [request]

        selected = next((item for item in requests if item.scene.id == scene_id), None)
        if selected is None:
            raise HTTPException(status_code=404, detail="Scene not found in this render job.")
        if time_seconds > selected.duration_seconds:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"time_seconds must not exceed this scene's duration "
                    f"({selected.duration_seconds:.3f})."
                ),
            )
        # Reproduce the production camera's temporal state. A single isolated
        # frame has no previous camera and can therefore disagree with the MP4.
        frame_times = [
            index / selected.fps
            for index in range(int(time_seconds * selected.fps) + 1)
        ]
        if not frame_times or frame_times[-1] < time_seconds - 1e-9:
            frame_times.append(time_seconds)

        absolute_frame_times = [
            selected.timeline_offset_seconds + local_time
            for local_time in frame_times
        ]
        charai_frames = (
            render_charai_svg_frames(
                selected.scene.charai_characters,
                absolute_frame_times,
                duration_seconds=selected.timeline.duration_seconds,
                width=selected.scene.width,
                ground_y=(
                    selected.scene.ground_y
                    if selected.scene.ground_y is not None else 560.0
                ),
                props=selected.scene.charai_props,
            )
            if selected.scene.charai_characters
            else []
        )
        previous_time = -1.0
        previous_camera: CameraState | None = None
        frame: dict[str, object] | None = None
        for index, local_time in enumerate(frame_times):
            absolute_time = absolute_frame_times[index]
            frame = render_scene_frame(
                SceneFrameRequest(
                    scene=selected.scene,
                    timeline=selected.timeline,
                    time_seconds=absolute_time,
                    previous_time_seconds=(
                        selected.timeline_offset_seconds + previous_time
                        if previous_time >= 0 else -1
                    ),
                    previous_camera=previous_camera,
                    camera_smoothing_seconds=0.35,
                    camera_dead_zone=0.06,
                ),
                charai_svg=charai_frames[index] if charai_frames else None,
            )
            camera_state = frame.get("camera_state")
            previous_camera = (
                CameraState.model_validate(camera_state)
                if isinstance(camera_state, dict)
                else None
            )
            previous_time = local_time

        if frame is None:
            raise HTTPException(
                status_code=422, detail="Could not resolve the requested frame."
            )
        absolute_time = selected.timeline_offset_seconds + time_seconds
        if output_format == "mp4":
            if job.kind != "mp4" or not job.result_path:
                raise HTTPException(
                    status_code=409,
                    detail="The selected render job has no completed MP4 artifact.",
                )
            video_path = Path(job.result_path).resolve()
            if not video_path.is_file():
                raise HTTPException(
                    status_code=404,
                    detail="The completed MP4 artifact is no longer available.",
                )
            ffmpeg = os.environ.get("STORYRIG_FFMPEG_PATH") or shutil.which("ffmpeg")
            if not ffmpeg:
                raise HTTPException(
                    status_code=503,
                    detail="FFmpeg is required to inspect an encoded MP4 frame.",
                )
            temporary = tempfile.NamedTemporaryFile(
                prefix="storyrig-mp4-inspect-", suffix=".png", delete=False
            )
            frame_path = Path(temporary.name)
            temporary.close()
            try:
                completed = subprocess.run(
                    [
                        str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
                        "-i", str(video_path),
                        "-ss", f"{absolute_time:.6f}",
                        "-frames:v", "1",
                        "-f", "image2", str(frame_path),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                if (
                    completed.returncode != 0
                    or not frame_path.is_file()
                    or frame_path.stat().st_size == 0
                ):
                    detail = (
                        completed.stderr
                        or "FFmpeg did not produce an inspection frame."
                    )[-1200:]
                    raise HTTPException(status_code=422, detail=detail)
                return FileResponse(
                    frame_path,
                    media_type="image/png",
                    filename=f"{job_id}-{scene_id}-{time_seconds:.3f}-mp4.png",
                    headers={"X-StoryRig-Frame-Source": "encoded-mp4"},
                    background=BackgroundTask(frame_path.unlink, missing_ok=True),
                )
            except subprocess.TimeoutExpired as exc:
                frame_path.unlink(missing_ok=True)
                raise HTTPException(
                    status_code=504,
                    detail="Extracting a frame from the encoded MP4 exceeded 30 seconds.",
                ) from exc
            except BaseException:
                frame_path.unlink(missing_ok=True)
                raise
        if output_format == "png":
            resolved_svg = _resolve_asset_urls(str(frame["svg"]), _asset_root())
            rasterized = rasterize_svg(
                resolved_svg,
                _render_cache_root(),
                width=selected.scene.width,
                height=selected.scene.height,
            )
            return FileResponse(
                rasterized.path,
                media_type="image/png",
                filename=f"{job_id}-{scene_id}-{time_seconds:.3f}.png",
                headers={
                    "X-StoryRig-Raster-Backend": rasterized.backend,
                    "X-StoryRig-Raster-Renderer": rasterized.renderer,
                    "X-StoryRig-Raster-Cache": "hit" if rasterized.cache_hit else "miss",
                },
            )
        return {
            "job_id": job_id,
            "scene_id": scene_id,
            "local_time_seconds": time_seconds,
            "timeline_time_seconds": absolute_time,
            "width": selected.scene.width,
            "height": selected.scene.height,
            "camera_state": frame["camera_state"],
            "camera_viewport": frame["camera_viewport"],
            "character_positions": frame["character_positions"],
            "svg": frame["svg"],
            "camera_replay_frames": len(frame_times),
        }
    except HTTPException:
        raise
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Could not inspect frame: {exc}") from exc


@router.get("/{job_id}/diagnostics")
def read_render_job_diagnostics(job_id: str) -> dict[str, object]:
    try:
        _store().get(job_id)
        return {"job_id": job_id, "events": read_render_diagnostics(job_id)}
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/recent")
def list_recent_render_jobs(limit: int = 30) -> dict[str, object]:
    if not 1 <= limit <= 100:
        raise HTTPException(status_code=422, detail="Limit must be between 1 and 100.")
    jobs = _store().list_recent(limit=limit)
    return {"jobs": [_serialize_job(job) for job in jobs]}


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


async def _render_job_event_stream(job_id: str, request: Request):
    """Yield changed render-job snapshots until the job reaches a terminal state."""
    last_payload: str | None = None
    terminal_states = {"completed", "failed", "cancelled"}
    while True:
        if await request.is_disconnected():
            return
        try:
            job = _store().get(job_id)
        except RenderJobNotFound:
            return
        payload = _serialize_job(job)
        serialized = json.dumps(payload, separators=(",", ":"), sort_keys=True)
        if serialized != last_payload:
            yield (
                f"id: {job.updated_at}\n"
                "event: render-job\n"
                f"data: {serialized}\n\n"
            )
            last_payload = serialized
        if job.status in terminal_states:
            return
        await asyncio.sleep(0.5)


@router.get("/{job_id}/events")
async def stream_render_job_events(job_id: str, request: Request) -> StreamingResponse:
    """Stream changed render-job snapshots; reconnecting clients get the latest state."""
    try:
        _store().get(job_id)
    except RenderJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Render job not found.") from exc
    return StreamingResponse(
        _render_job_event_stream(job_id, request),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{job_id}/download")
def download_render_job(job_id: str) -> FileResponse:
    # Re-read the job while holding the same lock used by cleanup. This closes
    # the race where cleanup removes an artifact between lookup and registration.
    with _download_lock:
        try:
            job = _store().get(job_id)
        except RenderJobNotFound as exc:
            raise HTTPException(status_code=404, detail="Render job not found.") from exc
        if job.status != "completed" or not job.result_path:
            raise HTTPException(status_code=409, detail="Render job is not completed.")
        root = _output_root()
        path = Path(job.result_path).resolve()
        if root not in path.parents or not path.is_file():
            raise HTTPException(
                status_code=404, detail="Render output is no longer available."
            )
        _active_downloads[job_id] = _active_downloads.get(job_id, 0) + 1
        try:
            return FileResponse(
                path,
                media_type="application/zip" if job.kind == "zip" else "video/mp4",
                filename=f"{job.id}.{job.kind}",
                headers={
                    "ETag": f'"{job.result_sha256}"',
                    "Cache-Control": "private, no-store",
                    "X-StoryRig-Export-Bytes": str(job.result_size_bytes),
                },
                background=BackgroundTask(_release_download, job_id),
            )
        except Exception:
            active = _active_downloads.get(job_id, 0)
            if active <= 1:
                _active_downloads.pop(job_id, None)
            else:
                _active_downloads[job_id] = active - 1
            raise
