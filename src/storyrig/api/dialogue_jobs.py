from __future__ import annotations

import asyncio
import json
import os
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from storyrig.core.dialogue_jobs import (
    DialogueJobCancelled,
    DialogueJobNotFound,
    DialogueSynthesisJob,
    DialogueSynthesisJobStore,
)

router = APIRouter(
    prefix="/api/v1/director/projects/{story_id}/dialogue/synthesis-jobs",
    tags=["director", "dialogue", "jobs"],
)
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="storyrig-dialogue")
_capacity = BoundedSemaphore(2)


def _store() -> DialogueSynthesisJobStore:
    return DialogueSynthesisJobStore(
        os.environ.get(
            "STORYRIG_DIALOGUE_JOB_DB", ".storyrig/dialogue-jobs.sqlite3"
        )
    )


def _serialize(job: DialogueSynthesisJob) -> dict[str, object]:
    return {
        "id": job.id,
        "story_id": job.story_id,
        "status": job.status,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "completed_units": job.completed_units,
        "total_units": job.total_units,
        "progress": job.progress,
        "result": job.result,
        "error": job.error,
        "cancel_requested": job.cancel_requested,
    }


def _execute(job_id: str) -> None:
    store = _store()
    try:
        job = store.claim(job_id)
        # Import lazily so the API module can register this router without a cycle.
        from storyrig.api.routes import (
            DialogueBatchSynthesisRequest,
            _synthesize_director_dialogue_batch_impl,
        )

        request = DialogueBatchSynthesisRequest.model_validate(job.request)

        def report_progress(completed: int, total: int) -> None:
            store.update_progress(
                job_id, completed_units=completed, total_units=total
            )

        def check_cancelled() -> None:
            if store.is_cancel_requested(job_id):
                raise DialogueJobCancelled("Dialogue synthesis cancellation requested.")

        result = _synthesize_director_dialogue_batch_impl(
            job.story_id, request, progress_callback=report_progress,
            cancellation_check=check_cancelled,
        )
        store.complete(job_id, result)
    except DialogueJobCancelled:
        try:
            store.mark_cancelled(job_id)
        except Exception:
            pass
    except Exception as exc:
        try:
            current = store.get(job_id)
            if current.status == "running":
                detail = getattr(exc, "detail", str(exc))
                store.fail(job_id, f"{type(exc).__name__}: {detail}")
        except Exception:
            pass


def _schedule(job_id: str) -> bool:
    if not _capacity.acquire(blocking=False):
        return False

    def run() -> None:
        try:
            _execute(job_id)
        finally:
            _capacity.release()
            _schedule_next_queued()

    try:
        _executor.submit(run)
    except RuntimeError:
        _capacity.release()
        return False
    return True


def _schedule_next_queued() -> None:
    for pending in _store().list_queued(limit=1):
        _schedule(pending.id)


def recover_and_schedule_dialogue_jobs() -> None:
    """Fail interrupted in-flight work and resume durable queued jobs on startup."""
    store = _store()
    store.recover_interrupted()
    for job in store.list_queued(limit=100):
        if not _schedule(job.id):
            break


@router.post("", status_code=202)
def submit_dialogue_synthesis_job(story_id: str, request: dict) -> dict[str, object]:
    from storyrig.api.routes import (
        DialogueBatchSynthesisRequest,
        _dialogue_store,
        _director_store,
    )
    from storyrig.core.dialogue import DialogueTrack
    from storyrig.core.director_store import DirectorDraftNotFound

    try:
        validated = DialogueBatchSynthesisRequest.model_validate(request)
        project = _director_store().get(story_id)
        if project.status != "pending_approval":
            raise HTTPException(
                status_code=409, detail="Approved projects cannot synthesize dialogue."
            )
        current = _dialogue_store().get(story_id)
        if current["version"] != validated.expected_version:
            raise HTTPException(
                status_code=409,
                detail=f"Stale dialogue version; current version is {current['version']}.",
            )
        if current["track"] is None:
            raise HTTPException(
                status_code=409, detail="Save a dialogue track before batch synthesis."
            )
        track = DialogueTrack.model_validate(current["track"])
        if validated.cue_ids is not None:
            if len(set(validated.cue_ids)) != len(validated.cue_ids):
                raise HTTPException(
                    status_code=422, detail="cue_ids must not contain duplicates."
                )
            missing = sorted(set(validated.cue_ids) - {cue.id for cue in track.cues})
            if missing:
                raise HTTPException(
                    status_code=404, detail={"missing_cue_ids": missing}
                )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    job = _store().create(story_id, validated.model_dump(mode="json"))
    if not _schedule(job.id):
        _store().delete_queued(job.id)
        raise HTTPException(
            status_code=503,
            detail="Dialogue synthesis worker capacity is full. Retry shortly.",
        )
    return _serialize(job)


@router.get("")
def list_dialogue_synthesis_jobs(
    story_id: str, limit: int = 10
) -> dict[str, object]:
    try:
        jobs = _store().list_recent(story_id, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"jobs": [_serialize(job) for job in jobs]}


@router.post("/{job_id}/cancel")
def cancel_dialogue_synthesis_job(story_id: str, job_id: str) -> dict[str, object]:
    try:
        job = _store().get(job_id)
        if job.story_id != story_id:
            raise DialogueJobNotFound(job_id)
        return _serialize(_store().cancel(job_id))
    except DialogueJobNotFound as exc:
        raise HTTPException(status_code=404, detail="Dialogue synthesis job not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


async def _dialogue_job_event_stream(story_id: str, job_id: str, request: Request):
    """Yield changed dialogue-job snapshots until synthesis reaches a terminal state."""
    last_payload: str | None = None
    terminal_states = {"completed", "failed", "cancelled"}
    while True:
        if await request.is_disconnected():
            return
        try:
            job = _store().get(job_id)
        except DialogueJobNotFound:
            return
        if job.story_id != story_id:
            return
        payload = _serialize(job)
        serialized = json.dumps(payload, separators=(",", ":"), sort_keys=True)
        if serialized != last_payload:
            yield (
                f"id: {job.updated_at}\\n"
                "event: dialogue-job\\n"
                f"data: {serialized}\\n\\n"
            )
            last_payload = serialized
        if job.status in terminal_states:
            return
        await asyncio.sleep(0.5)


@router.get("/{job_id}/events")
async def stream_dialogue_synthesis_job_events(
    story_id: str, job_id: str, request: Request
) -> StreamingResponse:
    """Stream dialogue synthesis progress; reconnecting clients receive current state."""
    try:
        job = _store().get(job_id)
    except DialogueJobNotFound as exc:
        raise HTTPException(
            status_code=404, detail="Dialogue synthesis job not found."
        ) from exc
    if job.story_id != story_id:
        raise HTTPException(
            status_code=404, detail="Dialogue synthesis job not found."
        )
    return StreamingResponse(
        _dialogue_job_event_stream(story_id, job_id, request),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{job_id}")
def read_dialogue_synthesis_job(story_id: str, job_id: str) -> dict[str, object]:
    try:
        job = _store().get(job_id)
    except DialogueJobNotFound as exc:
        raise HTTPException(
            status_code=404, detail="Dialogue synthesis job not found."
        ) from exc
    if job.story_id != story_id:
        raise HTTPException(status_code=404, detail="Dialogue synthesis job not found.")
    return _serialize(job)
