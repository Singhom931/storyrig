import io
import ipaddress
import mimetypes
import os
import re
import secrets
import tempfile
import uuid
import wave
from collections.abc import Callable
from html import escape
from pathlib import Path
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Header,
    HTTPException,
    Request,
    Response,
    UploadFile,
)
from fastapi.responses import FileResponse
from PIL import Image
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

from storyrig.animation.clips import ClipSampleRequest, sample_clip
from storyrig.animation.timeline import (
    AnimationTimeline,
    ProjectTimelineRestoreRequest,
    ProjectTimelineUpdateRequest,
    TimelineSampleRequest,
    sample_timeline,
)
from storyrig.core.asset_catalog import AssetCatalog, AssetKind
from storyrig.core.asset_registry import get_image_asset, list_image_assets
from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset
from storyrig.core.catalog import motion_catalog
from storyrig.core.character_library import CharacterLibraryConflict, CharacterLibraryStore
from storyrig.core.charai_library import CharAICharacterLibrary
from storyrig.core.dialogue import DialogueTrack, SpeechSynthesisRequest
from storyrig.core.dialogue_store import DialogueTrackStore
from storyrig.core.director import (
    DirectorDraftApprovalRequest,
    DirectorDraftBranchRequest,
    DirectorDraftRestoreRequest,
    DirectorDraftUpdateRequest,
    DirectorDraftValidationRequest,
    DirectorProjectImportRequest,
    DirectorStoredApprovalRequest,
    DraftApprovalStatus,
    StoryBrief,
    StoryDraft,
    approve_story_draft,
    compile_approved_scenes,
    compile_approved_timeline,
    generate_story_draft,
    validate_story_continuity,
    validate_story_draft,
)
from storyrig.core.director_orchestrator import (
    AssetSourcingPolicies,
    DirectorPlanningError,
)
from storyrig.core.director_provider import create_director_provider_from_env
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
    DirectorStoreError,
    StoredDirectorDraft,
)
from storyrig.core.ik import IKConstraint
from storyrig.core.models import CharacterDefinition, ScenePlan, Vec2
from storyrig.core.production_audio import ProductionAudioMixStore
from storyrig.core.production_runtime import (
    ProductionRuntime,
    create_production_runtime_from_env,
)
from storyrig.core.prop_library import PropLibraryConflict, PropLibraryStore
from storyrig.core.props import PropDefinition
from storyrig.core.rig import build_default_rig
from storyrig.core.scene_composer import compose_story_scenes
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.core.scene_library import (
    SceneTemplateDefinition,
    SceneTemplateLibraryConflict,
    SceneTemplateLibraryStore,
)
from storyrig.core.speech_provider import (
    create_speech_provider_from_env,
    measure_wav_duration,
    normalize_streaming_wav,
)
from storyrig.core.story_parser import StoryTextParseRequest, parse_story_text
from storyrig.core.story_timeline import build_story_timeline
from storyrig.core.validation import validate_scene, validate_world
from storyrig.core.world import WorldDefinition
from storyrig.render.archive import export_scene_zip
from storyrig.render.audio_waveform import generate_audio_waveform
from storyrig.render.contact_sheet import (
    SceneContactSheetRequest,
    render_scene_contact_sheet,
)
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import (
    AudioTrack,
    EnvironmentLayer,
    EnvironmentShape,
    SceneFrameRequest,
    ScenePreviewCharacter,
    ScenePreviewRequest,
    SceneRenderRequest,
    camera_viewport_bounds,
    render_scene_frame,
    render_scene_sequence,
    render_scene_svg,
)
from storyrig.render.video import export_scene_video

router = APIRouter(prefix="/api/v1")


def _merge_saved_charai_cast(
    existing: ScenePreviewRequest, generated: ScenePreviewRequest
) -> ScenePreviewRequest:
    """Add newly selected saved CharAI cast while preserving manual scene work."""
    generated_by_id = {
        character.id: character for character in generated.charai_characters
    }
    existing_charai = {
        character.id: character for character in existing.charai_characters
    }
    existing_charai.update(generated_by_id)
    selected_ids = set(generated_by_id)
    legacy_characters = [
        character
        for character in existing.characters
        if character.definition.id not in selected_ids
    ]
    return existing.model_copy(
        update={
            "characters": legacy_characters,
            "charai_characters": list(existing_charai.values()),
        }
    )


def _scene_composition_store() -> SceneCompositionStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return SceneCompositionStore(database_path)


def _production_audio_mix_store() -> ProductionAudioMixStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return ProductionAudioMixStore(database_path)


def _character_library_store() -> CharacterLibraryStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return CharacterLibraryStore(database_path)


def _charai_character_library_store() -> CharAICharacterLibrary:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return CharAICharacterLibrary(database_path)


def _prop_library_store() -> PropLibraryStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return PropLibraryStore(database_path)


def _scene_template_library_store() -> SceneTemplateLibraryStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return SceneTemplateLibraryStore(database_path)


class SceneAssetAttachRequest(BaseModel):
    asset_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    expected_version: int = Field(ge=0)
    updated_by: str = Field(min_length=1, max_length=120)
    x: float = Field(default=0, ge=-7680, le=7680)
    y: float = Field(default=0, ge=-4320, le=4320)
    width: float | None = Field(default=None, gt=0, le=7680)
    height: float | None = Field(default=None, gt=0, le=4320)
    layer_z_index: int = Field(default=-100, ge=-1000, le=1000)
    opacity: float = Field(default=1, ge=0, le=1)
    parallax_factor: float = Field(default=1, ge=0, le=2)


class CharacterLibraryUpdateRequest(BaseModel):
    character: CharacterDefinition
    expected_version: int = Field(ge=1)


class CharacterLibraryDeleteRequest(BaseModel):
    expected_version: int = Field(ge=1)


class PropLibraryUpdateRequest(BaseModel):
    prop: PropDefinition
    expected_version: int = Field(ge=1)


class PropLibraryDeleteRequest(BaseModel):
    expected_version: int = Field(ge=1)


class SceneTemplateLibraryUpdateRequest(BaseModel):
    template: SceneTemplateDefinition
    expected_version: int = Field(ge=1)


class SceneTemplateLibraryDeleteRequest(BaseModel):
    expected_version: int = Field(ge=1)


class SceneCompositionUpdateRequest(BaseModel):
    scene_requests: dict[str, ScenePreviewRequest]
    expected_version: int = Field(ge=0)
    updated_by: str = Field(min_length=1, max_length=120)

class AutoComposeScenesRequest(BaseModel):
    expected_version: int = Field(ge=0)
    updated_by: str = Field(default="autonomous-composer", min_length=1, max_length=120)
    overwrite_existing: bool = False
    asset_policies: AssetSourcingPolicies = Field(default_factory=AssetSourcingPolicies)

class AutonomousProductionRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10_000)
    asset_policies: AssetSourcingPolicies | None = None
    workflow_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )


class DialogueTrackUpdateRequest(BaseModel):
    track: DialogueTrack
    expected_version: int = Field(ge=0)
    updated_by: str = Field(min_length=1, max_length=120)


class DialogueTrackRestoreRequest(BaseModel):
    source_version: int = Field(ge=1)
    expected_version: int = Field(ge=0)
    restored_by: str = Field(min_length=1, max_length=120)


class DialogueCueSynthesisRequest(BaseModel):
    expected_version: int = Field(ge=0)
    voice_id: str | None = Field(default=None, min_length=1, max_length=128)
    speaking_rate: float | None = Field(default=None, ge=0.5, le=2.0)
    synthesized_by: str = Field(min_length=1, max_length=120)


class DialogueBatchSynthesisRequest(BaseModel):
    expected_version: int = Field(ge=0)
    cue_ids: list[str] | None = Field(default=None, max_length=25)
    voice_id: str | None = Field(default=None, min_length=1, max_length=128)
    speaking_rate: float | None = Field(default=None, ge=0.5, le=2.0)
    synthesized_by: str = Field(min_length=1, max_length=120)


def _is_local_studio_approval_request(request: Request) -> bool:
    """Allow one-click approval only from the same-origin local Studio."""
    if request.client is None:
        return False
    try:
        remote = ipaddress.ip_address(request.client.host)
    except ValueError:
        return False
    if not remote.is_loopback:
        return False
    origin = request.headers.get("origin")
    if not origin:
        return False
    try:
        parsed_origin = urlsplit(origin)
        origin_port = parsed_origin.port or (443 if parsed_origin.scheme == "https" else 80)
        request_port = request.url.port or (443 if request.url.scheme == "https" else 80)
    except ValueError:
        return False
    origin_host = (parsed_origin.hostname or "").lower()
    request_host = (request.url.hostname or "").lower()
    if not origin_host or origin_host != request_host:
        return False
    if origin_host != "localhost":
        try:
            if not ipaddress.ip_address(origin_host).is_loopback:
                return False
        except ValueError:
            return False
    if parsed_origin.scheme != request.url.scheme or origin_port != request_port:
        return False
    if parsed_origin.username or parsed_origin.password:
        return False
    return True


def _require_director_approval_key(
    request: Request,
    approval_key: Annotated[str | None, Header(alias="X-StoryRig-Approval-Key")] = None,
) -> None:
    """Allow local same-origin Studio clicks; require a secret for remote API clients."""
    if _is_local_studio_approval_request(request):
        return
    expected = os.environ.get("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "")
    if not expected:
        raise HTTPException(
            status_code=503,
            detail=(
                "Remote director approval is disabled. Open the local Studio at "
                "http://127.0.0.1:4310/studio or configure "
                "STORYRIG_DIRECTOR_APPROVAL_API_KEY for authenticated API clients."
            ),
        )
    if approval_key is None or not secrets.compare_digest(
        approval_key.encode("utf-8"), expected.encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="A valid director approval key is required for remote API access.",
            headers={"WWW-Authenticate": "APIKey"},
        )


def _director_store() -> DirectorDraftStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return DirectorDraftStore(database_path)

def _dialogue_store() -> DialogueTrackStore:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    # Ensure the parent project tables exist before dialogue-store foreign keys are used.
    _director_store()
    return DialogueTrackStore(database_path)


def _director_record_payload(record: StoredDirectorDraft) -> dict[str, object]:
    return {
        "story_id": record.story_id,
        "brief": record.brief,
        "draft": record.draft,
        "status": record.status,
        "version": record.version,
        "created_at": record.created_at,
        "updated_at": record.updated_at,
        "approved_by": record.approved_by,
        "approved_at": record.approved_at,
    }


def _autonomous_production_payload(
    runtime: ProductionRuntime, workflow_id: str
) -> dict[str, object]:
    progress = runtime.director.progress(workflow_id)
    tasks = runtime.task_store.list(workflow_id)
    if progress.total and progress.succeeded == progress.total:
        status = "completed"
    elif progress.failed or progress.blocked:
        status = "failed"
    elif progress.cancelled:
        status = "cancelled"
    elif progress.queued:
        status = "queued"
    else:
        status = "running"
    return {
        "workflow_id": workflow_id,
        "status": status,
        "progress": {
            "total": progress.total,
            "queued": progress.queued,
            "running": progress.running,
            "succeeded": progress.succeeded,
            "failed": progress.failed,
            "blocked": progress.blocked,
            "cancelled": progress.cancelled,
            "completed_ratio": progress.completed_ratio,
        },
        "tasks": [
            {
                "id": task.id,
                "kind": task.kind,
                "status": task.status,
                "attempts": task.attempts,
                "max_attempts": task.max_attempts,
                "output": task.output,
                "error": task.error,
            }
            for task in tasks
        ],
    }


@router.post("/production/director", status_code=201, tags=["production", "director"])
def create_autonomous_production(
    request: AutonomousProductionRequest,
) -> dict[str, object]:
    """Run the configured Director through story generation and scene composition."""
    try:
        runtime = create_production_runtime_from_env()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    try:
        submitted = runtime.director.submit_prompt(
            request.prompt,
            workflow_id=request.workflow_id,
            asset_policies=request.asset_policies,
        )
    except DirectorPlanningError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    runtime.director.run_until_quiescent(
        submitted.workflow_id,
        max_dispatches=1000,
    )
    return {
        "title": submitted.plan.title,
        "asset_policies": submitted.plan.asset_policies.model_dump(mode="json"),
        **_autonomous_production_payload(runtime, submitted.workflow_id),
    }


@router.get("/production/director/{workflow_id}", tags=["production", "director"])
def get_autonomous_production(workflow_id: str) -> dict[str, object]:
    """Read persisted task progress for an autonomous Director workflow."""
    try:
        runtime = create_production_runtime_from_env()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if not runtime.task_store.list(workflow_id):
        raise HTTPException(status_code=404, detail="Production workflow not found.")
    return _autonomous_production_payload(runtime, workflow_id)


@router.get("/catalog/motions", tags=["catalog"])
def get_motion_catalog() -> list[dict[str, str]]:
    return motion_catalog()


@router.post("/animation/sample", tags=["animation"])
def sample_animation(request: ClipSampleRequest) -> dict[str, object]:
    try:
        channels = sample_clip(request.clip, request.time_seconds)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "clip_id": request.clip.id,
        "time_seconds": request.time_seconds,
        "channels": channels,
    }


@router.post("/animation/timeline/sample", tags=["animation"])
def sample_animation_timeline(request: TimelineSampleRequest) -> dict[str, object]:
    try:
        return sample_timeline(
            request.timeline, request.time_seconds, request.previous_time_seconds
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc




def _validate_scene_assets(scene: ScenePreviewRequest) -> None:
    """Reject scene references to assets absent from the configured registry."""
    referenced: set[str] = set()
    sprite_regions: list[tuple[str, object]] = []
    for layer in scene.environment_layers:
        for shape in layer.shapes:
            if shape.asset_id:
                referenced.add(shape.asset_id)
    for character in scene.characters:
        if character.definition.asset_id:
            referenced.add(character.definition.asset_id)
        referenced.update(
            segment.asset_id for segment in character.rig.segments if segment.asset_id
        )
        sprite_regions.extend(
            (segment.asset_id, segment.sprite.region)
            for segment in character.rig.segments
            if segment.asset_id and segment.sprite and segment.sprite.region
        )
        if character.outfit and character.outfit.asset_id:
            referenced.add(character.outfit.asset_id)
        for material in character.materials.values():
            if material.asset_id:
                referenced.add(material.asset_id)
        for prop in character.prop_definitions.values():
            if prop.asset_id:
                referenced.add(prop.asset_id)
                if prop.sprite and prop.sprite.region:
                    sprite_regions.append((prop.asset_id, prop.sprite.region))
    missing = sorted(
        asset_id for asset_id in referenced
        if get_image_asset(_asset_root(), asset_id) is None
    )
    if missing:
        raise HTTPException(status_code=422, detail={"unknown_asset_ids": missing})
    invalid_regions = []
    for asset_id, region in sprite_regions:
        record = get_image_asset(_asset_root(), asset_id)
        if record is not None and (
            region.source_width != record.width or region.source_height != record.height
        ):
            invalid_regions.append(
                f"{asset_id}: region source is {region.source_width}x{region.source_height}; "
                f"registered asset is {record.width}x{record.height}"
            )
    if invalid_regions:
        raise HTTPException(
            status_code=422, detail={"invalid_asset_regions": invalid_regions}
        )



def _render_cache_root() -> Path:
    return Path(os.environ.get("STORYRIG_RENDER_CACHE_ROOT", ".storyrig/renders"))


def _resolve_svg_asset_urls(svg: str) -> str:
    """Resolve renderer-owned asset URLs to validated local originals for CairoSVG."""
    root = _asset_root().resolve()

    def resolve(match: re.Match[str]) -> str:
        asset_id = match.group(1)
        record = get_image_asset(root, asset_id)
        if record is None:
            raise HTTPException(status_code=422, detail={"unknown_asset_ids": [asset_id]})
        path = (root / record.original_path).resolve()
        if root not in path.parents or not path.is_file():
            raise HTTPException(status_code=422, detail={"missing_asset_files": [asset_id]})
        return f'href="{escape(path.as_uri(), quote=True)}"'

    return re.sub(r'href="/api/v1/assets/([a-zA-Z0-9_-]+)/file"', resolve, svg)


@router.post("/scenes/preview.png", tags=["scenes", "render"])
def preview_scene_png(request: ScenePreviewRequest) -> FileResponse:
    """Render a validated scene preview as a cached PNG image."""
    _validate_scene_assets(request)
    try:
        svg = _resolve_svg_asset_urls(render_scene_svg(request))
        rendered = rasterize_svg(
            svg,
            _render_cache_root(),
            width=request.width,
            height=request.height,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return FileResponse(
        rendered.path,
        media_type="image/png",
        filename=f"{request.id}.png",
        headers={
            "ETag": f'"{rendered.sha256}"',
            "Cache-Control": "private, max-age=0, must-revalidate",
            "X-StoryRig-Cache": "hit" if rendered.cache_hit else "miss",
        },
    )


@router.post("/scenes/preview", tags=["scenes"])
def preview_scene(request: ScenePreviewRequest) -> dict[str, object]:
    _validate_scene_assets(request)
    try:
        svg = render_scene_svg(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "scene_id": request.id,
        "svg": svg,
        "camera_viewport": camera_viewport_bounds(request),
    }


@router.post("/scenes/frame", tags=["scenes", "animation"])
def render_animation_frame(request: SceneFrameRequest) -> dict[str, object]:
    _validate_scene_assets(request.scene)
    try:
        return render_scene_frame(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/scenes/render", tags=["scenes", "animation"])
def render_animation_sequence(request: SceneRenderRequest) -> dict[str, object]:
    _validate_scene_assets(request.scene)
    try:
        return render_scene_sequence(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/scenes/contact-sheet.png", tags=["scenes", "render"])
def render_scene_contact_sheet_png(request: SceneContactSheetRequest) -> Response:
    """Render bounded, labeled timeline samples for fast visual review."""
    _validate_scene_assets(request.scene)

    def rasterize_contact_frame(svg: str, width: int, height: int) -> Image.Image:
        rendered = rasterize_svg(
            _resolve_svg_asset_urls(svg),
            _render_cache_root(),
            width=width,
            height=height,
        )
        with Image.open(rendered.path) as image:
            return image.copy()

    try:
        result = render_scene_contact_sheet(
            request,
            rasterize=rasterize_contact_frame,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return Response(
        content=result.image_png,
        media_type="image/png",
        headers={
            "Cache-Control": "private, no-store",
            "X-StoryRig-Sample-Count": str(len(result.sample_times)),
            "X-StoryRig-Sample-Times": ",".join(
                f"{time_seconds:.6f}" for time_seconds in result.sample_times
            ),
        },
    )


def _remove_export_file(path: str) -> None:
    Path(path).unlink(missing_ok=True)


@router.post("/scenes/render.zip", tags=["scenes", "render"])
def export_scene_frames_zip(request: SceneRenderRequest) -> FileResponse:
    """Export a bounded timeline as a ZIP of PNG frames and a JSON manifest."""
    _validate_scene_assets(request.scene)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix="storyrig-export-", suffix=".zip", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        exported = export_scene_zip(
            request,
            temporary_path,
            cache_root=_render_cache_root(),
            asset_root=_asset_root(),
        )
    except ValueError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise
    return FileResponse(
        exported["path"],
        media_type="application/zip",
        filename=f"{request.scene.id}.zip",
        background=BackgroundTask(_remove_export_file, str(exported["path"])),
        headers={
            "ETag": f'"{exported["sha256"]}"',
            "Cache-Control": "private, no-store",
            "X-StoryRig-Frame-Count": str(exported["frame_count"]),
            "X-StoryRig-Export-Bytes": str(exported["size_bytes"]),
        },
    )


@router.post("/scenes/render.mp4", tags=["scenes", "render"])
def export_scene_video_mp4(request: SceneRenderRequest) -> FileResponse:
    """Encode a bounded PNG timeline as an H.264 MP4 using FFmpeg."""
    _validate_scene_assets(request.scene)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix="storyrig-video-", suffix=".mp4", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        exported = export_scene_video(
            request,
            temporary_path,
            cache_root=_render_cache_root(),
            asset_root=_asset_root(),
            audio_root=Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")),
        )
    except ValueError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise
    return FileResponse(
        exported["path"],
        media_type="video/mp4",
        filename=f"{request.scene.id}.mp4",
        background=BackgroundTask(_remove_export_file, str(exported["path"])),
        headers={
            "ETag": f'"{exported["sha256"]}"',
            "Cache-Control": "private, no-store",
            "X-StoryRig-Frame-Count": str(exported["frame_count"]),
            "X-StoryRig-Export-Bytes": str(exported["size_bytes"]),
        },
    )


@router.post("/scenes/validate", tags=["scenes"])
def validate_scene_plan(plan: ScenePlan) -> dict[str, object]:
    errors = validate_scene(plan)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    return {"valid": True, "scene_id": plan.id, "approval_status": plan.approval_status}


@router.get("/studio/scenes/starter", tags=["studio"])
def get_studio_scene_starter() -> dict[str, object]:
    """Return a valid two-character scene payload to start visual composition."""
    characters = [
        ScenePreviewCharacter(
            definition=CharacterDefinition(id="hero", name="Hero"),
            rig=build_default_rig("hero"),
            ik_constraints=[
                IKConstraint(
                    id="left_hand",
                    root_segment_id="upper_arm_l",
                    mid_segment_id="forearm_l",
                    target=Vec2(x=-52, y=-28),
                    bend_direction=1,
                ),
                IKConstraint(
                    id="right_hand",
                    root_segment_id="upper_arm_r",
                    mid_segment_id="forearm_r",
                    target=Vec2(x=52, y=-28),
                    bend_direction=-1,
                ),
                IKConstraint(
                    id="left_foot",
                    root_segment_id="thigh_l",
                    mid_segment_id="shin_l",
                    target=Vec2(x=-12, y=112),
                    bend_direction=-1,
                ),
                IKConstraint(
                    id="right_foot",
                    root_segment_id="thigh_r",
                    mid_segment_id="shin_r",
                    target=Vec2(x=12, y=112),
                    bend_direction=1,
                ),
            ],
            position=Vec2(x=420, y=560),
            z_index=10,
        ),
        ScenePreviewCharacter(
            definition=CharacterDefinition(
                id="companion",
                name="Companion",
                skin_color="#C98F6B",
                outline_color="#20242B",
            ),
            rig=build_default_rig("companion"),
            ik_constraints=[
                IKConstraint(
                    id="left_hand",
                    root_segment_id="upper_arm_l",
                    mid_segment_id="forearm_l",
                    target=Vec2(x=-52, y=-28),
                    bend_direction=1,
                ),
                IKConstraint(
                    id="right_hand",
                    root_segment_id="upper_arm_r",
                    mid_segment_id="forearm_r",
                    target=Vec2(x=52, y=-28),
                    bend_direction=-1,
                ),
                IKConstraint(
                    id="left_foot",
                    root_segment_id="thigh_l",
                    mid_segment_id="shin_l",
                    target=Vec2(x=-12, y=112),
                    bend_direction=-1,
                ),
                IKConstraint(
                    id="right_foot",
                    root_segment_id="thigh_r",
                    mid_segment_id="shin_r",
                    target=Vec2(x=12, y=112),
                    bend_direction=1,
                ),
            ],
            position=Vec2(x=820, y=560),
            z_index=10,
        ),
    ]
    scene = ScenePreviewRequest(
        id="studio_scene",
        title="A new story scene",
        width=1280,
        height=720,
        ground_y=620,
        characters=characters,
    )
    return {"scene": scene.model_dump(mode="json")}


@router.post("/director/projects", tags=["director"], status_code=201)
def create_director_project(request: DirectorDraftValidationRequest) -> dict[str, object]:
    """Persist a validated story draft for later editing and approval."""
    pending = request.draft.model_copy(
        update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
    )
    errors = validate_story_draft(request.brief, pending)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    try:
        record = _director_store().create(request.brief, pending, actor="api")
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"project": _director_record_payload(record)}


@router.get("/director/projects", tags=["director"])
def list_director_projects(
    limit: int = 50,
    offset: int = 0,
    status: str | None = None,
    q: str | None = None,
) -> dict[str, object]:
    try:
        store = _director_store()
        records = store.list(limit=limit, offset=offset, status=status, query=q)
        total = store.count(status=status, query=q)
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "count": total,
        "limit": limit,
        "offset": offset,
        "projects": [_director_record_payload(record) for record in records],
    }


@router.post("/director/projects/import", tags=["director"], status_code=201)
def import_director_project(request: DirectorProjectImportRequest) -> dict[str, object]:
    try:
        project = request.package.get("project", {})
        revisions = request.package.get("revisions", [])
        if isinstance(project, dict):
            brief = StoryBrief.model_validate(project.get("brief"))
            draft = StoryDraft.model_validate(project.get("draft")).model_copy(
                update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
            )
            errors = validate_story_draft(brief, draft)
            if errors:
                raise DirectorStoreError("Invalid project draft: " + " ".join(errors))
        if isinstance(revisions, list):
            for revision in revisions:
                if not isinstance(revision, dict):
                    continue
                brief = StoryBrief.model_validate(revision.get("brief"))
                draft = StoryDraft.model_validate(revision.get("draft")).model_copy(
                    update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
                )
                errors = validate_story_draft(brief, draft)
                if errors:
                    raise DirectorStoreError(
                        f"Invalid revision {revision.get('version')}: " + " ".join(errors)
                    )
        record = _director_store().import_package(
            request.package,
            actor=request.imported_by,
            new_story_id=request.new_story_id,
        )
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=f"Invalid project export: {exc}") from exc
    return {"project": _director_record_payload(record)}


@router.get("/director/projects/{story_id}", tags=["director"])
def get_director_project(story_id: str) -> dict[str, object]:
    try:
        record = _director_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"project": _director_record_payload(record)}


@router.put("/director/projects/{story_id}", tags=["director"])
def update_director_project(
    story_id: str, request: DirectorDraftUpdateRequest
) -> dict[str, object]:
    pending = request.draft.model_copy(
        update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
    )
    errors = validate_story_draft(request.brief, pending)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    try:
        record = _director_store().update(
            story_id,
            request.brief,
            pending,
            expected_version=request.expected_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"project": _director_record_payload(record)}


@router.post("/director/projects/{story_id}/approve", tags=["director"])
def approve_persisted_director_project(
    story_id: str,
    request: DirectorStoredApprovalRequest,
    _: Annotated[None, Depends(_require_director_approval_key)],
) -> dict[str, object]:
    if request.confirmation is not True:
        raise HTTPException(status_code=409, detail="Explicit approval confirmation is required.")
    store = _director_store()
    try:
        current = store.get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if current.version != request.expected_version:
        raise HTTPException(
            status_code=409,
            detail=f"Stale draft version; current version is {current.version}.",
        )
    try:
        brief = StoryBrief.model_validate(current.brief)
        pending = StoryDraft.model_validate(current.draft).model_copy(
            update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail="Stored story data is invalid.") from exc
    errors = validate_story_draft(brief, pending)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    try:
        approved = store.approve(
            story_id,
            expected_version=request.expected_version,
            approved_by=request.approved_by,
        )
        approved_draft = StoryDraft.model_validate(approved.draft)
        scenes = compile_approved_scenes(approved_draft)
        timeline = compile_approved_timeline(approved_draft)
        dialogue_record = _dialogue_store().get(story_id)
        if dialogue_record["track"] is not None:
            from storyrig.render.dialogue import compile_dialogue_viseme_clips

            dialogue_track = DialogueTrack.model_validate(dialogue_record["track"])
            timeline = timeline.model_copy(
                update={
                    "clips": [
                        *timeline.clips,
                        *compile_dialogue_viseme_clips(
                            dialogue_track,
                            timeline_duration=timeline.duration_seconds,
                        ),
                    ]
                }
            )
        # Prepared autonomous workflows resume only after this persisted approval.
        from storyrig.api.production_workflows import notify_project_approved

        notify_project_approved(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "approved": True,
        "project": _director_record_payload(approved),
        "scenes": [scene.model_dump(mode="json") for scene in scenes],
        "timeline": timeline.model_dump(mode="json"),
    }


@router.get("/director/projects/{story_id}/scenes", tags=["director", "scenes"])
def get_director_project_scene_compositions(story_id: str) -> dict[str, object]:
    try:
        return _scene_composition_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.put("/director/projects/{story_id}/scenes", tags=["director", "scenes"])
def save_director_project_scene_compositions(
    story_id: str, request: SceneCompositionUpdateRequest
) -> dict[str, object]:
    for scene_id, scene in request.scene_requests.items():
        if scene.id != scene_id:
            raise HTTPException(
                status_code=422,
                detail="Scene composition keys must match each composition's id.",
            )
        _validate_scene_assets(scene)
    try:
        return _scene_composition_store().save(
            story_id,
            {
                scene_id: scene.model_dump(mode="json")
                for scene_id, scene in request.scene_requests.items()
            },
            expected_version=request.expected_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/director/projects/{story_id}/scenes/auto-compose",
    tags=["director", "scenes", "production"],
)
def auto_compose_director_project_scenes(
    story_id: str, request: AutoComposeScenesRequest
) -> dict[str, object]:
    """Create missing editable scene layouts without changing story approval state."""
    try:
        project = _director_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        brief = StoryBrief.model_validate(project.brief)
        draft = StoryDraft.model_validate(project.draft)
        errors = validate_story_draft(brief, draft)
        if errors:
            raise HTTPException(status_code=422, detail={"errors": errors})
        store = _scene_composition_store()
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise HTTPException(
                status_code=409,
                detail=f"Stale scene composition version; current version is {current['version']}.",
            )
        asset_resolution: list[dict[str, object]] = []
        generated = compose_story_scenes(
            draft,
            character_store=_character_library_store(),
            prop_store=_prop_library_store(),
            scene_template_store=_scene_template_library_store(),
            asset_policies=request.asset_policies.model_dump(),
            asset_resolution=asset_resolution,
            charai_store=_charai_character_library_store(),
            selected_charai_ids=set(brief.cast_profiles),
        )
        scene_ids = [scene.scene_id for scene in draft.scenes]
        existing = current["scene_requests"]
        preserved_scene_ids = (
            []
            if request.overwrite_existing
            else [scene_id for scene_id in scene_ids if scene_id in existing]
        )
        generated_scene_ids = (
            scene_ids
            if request.overwrite_existing
            else [scene_id for scene_id in scene_ids if scene_id not in existing]
        )
        merged = (
            generated
            if request.overwrite_existing
            else {
                scene_id: _merge_saved_charai_cast(
                    ScenePreviewRequest.model_validate(existing[scene_id]),
                    generated[scene_id],
                )
                if scene_id in existing
                else generated[scene_id]
                for scene_id in scene_ids
            }
        )
        for scene in merged.values():
            _validate_scene_assets(scene)
        if generated_scene_ids or set(existing) != set(scene_ids):
            saved = store.save(
                story_id,
                {
                    scene_id: scene.model_dump(mode="json")
                    for scene_id, scene in merged.items()
                },
                expected_version=request.expected_version,
                actor=request.updated_by,
            )
        else:
            saved = current
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        **saved,
        "generated_scene_ids": generated_scene_ids,
        "preserved_scene_ids": preserved_scene_ids,
        "asset_resolution": asset_resolution,
        "complete": set(saved["scene_requests"]) == set(scene_ids),
    }


@router.post(
    "/director/projects/{story_id}/scenes/{scene_id}/assets/background",
    tags=["director", "scenes", "assets"],
)
def attach_asset_to_director_scene_background(
    story_id: str, scene_id: str, request: SceneAssetAttachRequest
) -> dict[str, object]:
    """Attach an existing library image as a reusable scene environment layer."""
    try:
        project = _director_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    draft = StoryDraft.model_validate(project.draft)
    scene = next((item for item in draft.scenes if item.scene_id == scene_id), None)
    if scene is None:
        raise HTTPException(status_code=404, detail="Scene not found in this project.")
    asset = get_image_asset(_asset_root(), request.asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="Image asset not found.")

    store = _scene_composition_store()
    try:
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise DirectorDraftConflict(
                f"Stale scene composition version; current version is {current['version']}."
            )
        compositions = current["scene_requests"]
        if scene_id in compositions:
            composition = ScenePreviewRequest.model_validate(compositions[scene_id])
        else:
            composition = ScenePreviewRequest(id=scene_id, title=scene.title)
        layer_id = f"image_{request.asset_id}"
        if any(layer.id == layer_id for layer in composition.environment_layers):
            raise DirectorDraftConflict(
                f"Asset '{request.asset_id}' is already attached to this scene."
            )
        width = request.width or float(composition.width)
        height = request.height or float(composition.height)
        image_layer = EnvironmentLayer(
            id=layer_id,
            z_index=request.layer_z_index,
            opacity=request.opacity,
            parallax_factor=request.parallax_factor,
            shapes=[
                EnvironmentShape(
                    kind="image",
                    x=request.x,
                    y=request.y,
                    width=width,
                    height=height,
                    asset_id=request.asset_id,
                )
            ],
        )
        updated = composition.model_copy(
            update={
                "environment_layers": [
                    *composition.environment_layers,
                    image_layer,
                ]
            }
        )
        compositions[scene_id] = updated.model_dump(mode="json")
        saved = store.save(
            story_id,
            compositions,
            expected_version=request.expected_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        **saved,
        "attached_asset_id": request.asset_id,
        "scene_id": scene_id,
        "layer_id": layer_id,
    }


@router.get("/director/projects/{story_id}/scenes/revisions", tags=["director", "scenes"])
def get_director_project_scene_composition_revisions(story_id: str) -> dict[str, object]:
    try:
        return {"revisions": _scene_composition_store().revisions(story_id)}
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc



class ProductionAudioMixUpdateRequest(BaseModel):
    tracks: list[AudioTrack] = Field(default_factory=list)
    expected_version: int = Field(ge=0)
    updated_by: str = Field(min_length=1, max_length=120)


@router.get("/director/projects/{story_id}/audio-mix", tags=["director", "audio"])
def get_director_project_audio_mix(story_id: str) -> dict[str, object]:
    try:
        return _production_audio_mix_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.put("/director/projects/{story_id}/audio-mix", tags=["director", "audio"])
def save_director_project_audio_mix(
    story_id: str, request: ProductionAudioMixUpdateRequest
) -> dict[str, object]:
    try:
        return _production_audio_mix_store().save(
            story_id, request.tracks,
            expected_version=request.expected_version, actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/director/projects/{story_id}/audio-mix/revisions", tags=["director", "audio"])
def get_director_project_audio_mix_revisions(story_id: str) -> dict[str, object]:
    try:
        return {"revisions": _production_audio_mix_store().revisions(story_id)}
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

@router.get("/director/projects/{story_id}/audio-waveform", tags=["director", "audio"])
def get_director_project_audio_waveform(story_id: str, file: str) -> dict[str, object]:
    try:
        mix = _production_audio_mix_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if file not in {track["file"] for track in mix["tracks"]}:
        raise HTTPException(
            status_code=404, detail="Audio file is not in this project's saved mix."
        )
    audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
    audio_path = (audio_root / file).resolve()
    if audio_path == audio_root or audio_root not in audio_path.parents:
        raise HTTPException(status_code=422, detail="Audio path escapes STORYRIG_AUDIO_ROOT.")
    if not audio_path.is_file():
        raise HTTPException(status_code=404, detail="Saved audio file was not found.")
    if audio_path.stat().st_size > 100 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file exceeds the 100 MiB preview limit.")
    try:
        return generate_audio_waveform(audio_path)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/director/projects/{story_id}/audio-preview", tags=["director", "audio"])
def get_director_project_audio_preview(story_id: str, file: str) -> FileResponse:
    """Stream a saved project audio asset for in-browser listening."""
    try:
        mix = _production_audio_mix_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if file not in {track["file"] for track in mix["tracks"]}:
        raise HTTPException(
            status_code=404, detail="Audio file is not in this project's saved mix."
        )
    audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
    audio_path = (audio_root / file).resolve()
    if audio_path == audio_root or audio_root not in audio_path.parents:
        raise HTTPException(status_code=422, detail="Audio path escapes STORYRIG_AUDIO_ROOT.")
    if not audio_path.is_file():
        raise HTTPException(status_code=404, detail="Saved audio file was not found.")
    if audio_path.stat().st_size > 100 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file exceeds the 100 MiB preview limit.")
    # Keep WAV responses consistent across Windows and POSIX mimetypes databases.
    media_type = (
        "audio/wav"
        if audio_path.suffix.lower() == ".wav"
        else mimetypes.guess_type(audio_path.name)[0] or "application/octet-stream"
    )
    return FileResponse(
        audio_path,
        media_type=media_type,
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/director/projects/{story_id}/timeline", tags=["director", "animation"])
def get_director_project_timeline(story_id: str) -> dict[str, object]:
    try:
        return _director_store().get_timeline(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/director/projects/{story_id}/story-timeline",
    tags=["director", "animation", "dialogue", "production"],
)
def get_director_project_story_timeline(story_id: str) -> dict[str, object]:
    """Return a read-only global-time index for every project media lane."""
    try:
        project = _director_store().get(story_id)
        draft = StoryDraft.model_validate(project.draft)
        timeline_record = _director_store().get_timeline(story_id)
        dialogue_record = _dialogue_store().get(story_id)
        audio_record = _production_audio_mix_store().get(story_id)
        animation_timeline = (
            AnimationTimeline.model_validate(timeline_record["timeline"])
            if timeline_record["timeline"] is not None
            else None
        )
        dialogue_track = (
            DialogueTrack.model_validate(dialogue_record["track"])
            if dialogue_record["track"] is not None
            else None
        )
        payload = build_story_timeline(
            draft,
            animation_timeline=animation_timeline,
            dialogue_track=dialogue_track,
            production_audio_tracks=audio_record["tracks"],
            versions={
                "draft": project.version,
                "animation": timeline_record["version"],
                "dialogue": dialogue_record["version"],
                "production_audio": audio_record["version"],
            },
        )
        if animation_timeline is None:
            preview_timeline = AnimationTimeline(
                id=f"{story_id}-story-preview",
                duration_seconds=max(float(payload["duration_seconds"]), 0.1),
            )
        else:
            preview_timeline = animation_timeline.model_copy(
                update={
                    "duration_seconds": max(
                        animation_timeline.duration_seconds,
                        float(payload["duration_seconds"]),
                    )
                }
            )
        payload["preview_timeline"] = preview_timeline.model_dump(mode="json")
        return payload
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Stored story timeline data is invalid: {exc}",
        ) from exc


@router.put("/director/projects/{story_id}/timeline", tags=["director", "animation"])
def save_director_project_timeline(
    story_id: str, request: ProjectTimelineUpdateRequest
) -> dict[str, object]:
    try:
        saved = _director_store().save_timeline(
            story_id,
            request.timeline,
            expected_version=request.expected_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return saved


@router.get(
    "/director/projects/{story_id}/timeline/revisions",
    tags=["director", "animation"],
)
def get_director_project_timeline_revisions(story_id: str) -> dict[str, object]:
    try:
        return {"revisions": _director_store().timeline_revisions(story_id)}
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/director/projects/{story_id}/timeline/restore",
    tags=["director", "animation"],
)
def restore_director_project_timeline(
    story_id: str, request: ProjectTimelineRestoreRequest
) -> dict[str, object]:
    try:
        return _director_store().restore_timeline(
            story_id,
            source_version=request.source_version,
            expected_version=request.expected_version,
            actor=request.restored_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/director/projects/{story_id}/dialogue", tags=["director", "dialogue"])
def get_director_project_dialogue(story_id: str) -> dict[str, object]:
    try:
        return _dialogue_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.put("/director/projects/{story_id}/dialogue", tags=["director", "dialogue"])
def save_director_project_dialogue(
    story_id: str, request: DialogueTrackUpdateRequest
) -> dict[str, object]:
    try:
        return _dialogue_store().save(
            story_id,
            request.track,
            expected_version=request.expected_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/director/projects/{story_id}/dialogue/cues/{cue_id}/synthesize",
    tags=["director", "dialogue"],
)
def synthesize_director_dialogue_cue(
    story_id: str, cue_id: str, request: DialogueCueSynthesisRequest
) -> dict[str, object]:
    """Generate WAV speech for one cue and save it as a new dialogue revision."""
    store = _dialogue_store()
    try:
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise HTTPException(
                status_code=409,
                detail=f"Stale dialogue version; current version is {current['version']}.",
            )
        if current["track"] is None:
            raise HTTPException(status_code=409, detail="Save a dialogue track before synthesis.")
        track = DialogueTrack.model_validate(current["track"])
        cue_index = next(
            (index for index, cue in enumerate(track.cues) if cue.id == cue_id),
            None,
        )
        if cue_index is None:
            raise HTTPException(status_code=404, detail="Dialogue cue not found.")
        cue = track.cues[cue_index]
        speaker = next((item for item in track.speakers if item.id == cue.speaker_id), None)
        voice_id = request.voice_id or cue.voice_id or (speaker.voice_id if speaker else None)
        if not voice_id:
            raise HTTPException(
                status_code=422,
                detail="Set a voice_id on the cue, its speaker preset, or the synthesis request.",
            )
        speaking_rate = (
            request.speaking_rate
            if request.speaking_rate is not None
            else cue.speaking_rate
            if cue.speaking_rate is not None
            else speaker.speaking_rate
            if speaker is not None
            else 1.0
        )
        provider = create_speech_provider_from_env()
        audio_bytes = provider.synthesize(
            SpeechSynthesisRequest(
                text=cue.text,
                voice_id=voice_id,
                speaking_rate=speaking_rate,
            )
        )
        try:
            with wave.open(io.BytesIO(audio_bytes), "rb") as audio_file:
                frames = audio_file.getnframes()
                sample_rate = audio_file.getframerate()
                if frames <= 0 or sample_rate <= 0:
                    raise ValueError("Generated WAV must contain audio frames.")
                duration = frames / sample_rate
        except (wave.Error, EOFError) as exc:
            raise ValueError("Speech provider returned an invalid WAV file.") from exc
        if duration > cue.end_seconds - cue.start_seconds:
            raise ValueError(
                "Generated speech is longer than the cue window; extend end_seconds and retry."
            )

        audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
        relative_path = Path("dialogue") / f"{uuid.uuid4().hex}.wav"
        destination = audio_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if audio_root not in destination.parent.resolve().parents:
            raise ValueError("Dialogue audio directory resolves outside STORYRIG_AUDIO_ROOT.")
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=destination.parent,
                prefix=".speech-",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                temporary.write(audio_bytes)
                temporary.flush()
                os.fsync(temporary.fileno())
                temporary_path = Path(temporary.name)
            os.replace(temporary_path, destination)
            updated_cues = list(track.cues)
            updated_cues[cue_index] = cue.model_copy(
                update={
                    "voice_id": voice_id,
                    "audio_file": relative_path.as_posix(),
                    "audio_duration_seconds": duration,
                }
            )
            updated_track = DialogueTrack.model_validate(
                track.model_copy(update={"cues": updated_cues}).model_dump(mode="python")
            )
            saved = store.save(
                story_id,
                updated_track,
                expected_version=request.expected_version,
                actor=request.synthesized_by,
            )
        except Exception:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            destination.unlink(missing_ok=True)
            raise
        return {
            **saved,
            "audio_duration_seconds": duration,
            "audio_file": relative_path.as_posix(),
        }
    except HTTPException:
        raise
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _synthesize_director_dialogue_batch_impl(
    story_id: str,
    request: DialogueBatchSynthesisRequest,
    *,
    progress_callback: Callable[[int, int], None] | None = None,
    cancellation_check: Callable[[], None] | None = None,
    allow_timing_overflow: bool = False,
) -> dict[str, object]:
    """Synthesize up to 25 unsynthesized cues, saving each as its own revision."""
    store = _dialogue_store()
    try:
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise HTTPException(
                status_code=409,
                detail=f"Stale dialogue version; current version is {current['version']}.",
            )
        if current["track"] is None:
            raise HTTPException(
                status_code=409, detail="Save a dialogue track before batch synthesis."
            )
        track = DialogueTrack.model_validate(current["track"])
        if request.cue_ids is not None:
            if len(set(request.cue_ids)) != len(request.cue_ids):
                raise HTTPException(status_code=422, detail="cue_ids must not contain duplicates.")
            missing = sorted(set(request.cue_ids) - {cue.id for cue in track.cues})
            if missing:
                raise HTTPException(status_code=404, detail={"missing_cue_ids": missing})
            candidates = [cue for cue in track.cues if cue.id in set(request.cue_ids)]
        else:
            candidates = [cue for cue in track.cues if not cue.audio_file][:25]
        candidates = [cue for cue in candidates if not cue.audio_file]
        provider = create_speech_provider_from_env()
        audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
        results: list[dict[str, object]] = []
        version = request.expected_version
        total_candidates = max(1, len(candidates))
        completed_candidates = 0
        if progress_callback is not None:
            progress_callback(0, total_candidates)
        if not candidates:
            completed_candidates = 1
            if progress_callback is not None:
                progress_callback(completed_candidates, total_candidates)
        for cue in candidates:
            if cancellation_check is not None:
                cancellation_check()
            speaker = next(
                (item for item in track.speakers if item.id == cue.speaker_id), None
            )
            voice_id = request.voice_id or cue.voice_id or (
                speaker.voice_id if speaker else None
            )
            if not voice_id:
                results.append(
                    {"cue_id": cue.id, "status": "skipped", "reason": "missing_voice"}
                )
                completed_candidates += 1
                if progress_callback is not None:
                    progress_callback(completed_candidates, total_candidates)
                continue
            speaking_rate = (
                request.speaking_rate
                if request.speaking_rate is not None
                else cue.speaking_rate
                if cue.speaking_rate is not None
                else speaker.speaking_rate
                if speaker is not None
                else 1.0
            )
            try:
                audio_bytes = provider.synthesize(
                    SpeechSynthesisRequest(
                        text=cue.text, voice_id=voice_id, speaking_rate=speaking_rate
                    )
                )
                if cancellation_check is not None:
                    cancellation_check()
                with wave.open(io.BytesIO(audio_bytes), "rb") as audio_file:
                    frames, sample_rate = audio_file.getnframes(), audio_file.getframerate()
                    if frames <= 0 or sample_rate <= 0:
                        raise ValueError("Generated WAV must contain audio frames.")
                    duration = frames / sample_rate
                if duration > cue.end_seconds - cue.start_seconds and not allow_timing_overflow:
                    raise ValueError(
                        "Generated speech is longer than the cue window; "
                        "extend end_seconds and retry."
                    )
                relative_path = Path("dialogue") / f"{uuid.uuid4().hex}.wav"
                destination = audio_root / relative_path
                destination.parent.mkdir(parents=True, exist_ok=True)
                if audio_root not in destination.parent.resolve().parents:
                    raise ValueError(
                        "Dialogue audio directory resolves outside STORYRIG_AUDIO_ROOT."
                    )
                temporary_path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        mode="wb", dir=destination.parent, prefix=".speech-",
                        suffix=".tmp", delete=False,
                    ) as temporary:
                        temporary.write(audio_bytes)
                        temporary.flush()
                        os.fsync(temporary.fileno())
                        temporary_path = Path(temporary.name)
                    os.replace(temporary_path, destination)
                    updated_cues = [
                        item.model_copy(update={
                            "voice_id": voice_id,
                            "audio_file": relative_path.as_posix(),
                            "audio_duration_seconds": duration,
                        }) if item.id == cue.id else item
                        for item in track.cues
                    ]
                    updated_track = DialogueTrack.model_validate(
                        track.model_copy(update={"cues": updated_cues}).model_dump(mode="python")
                    )
                    saved = store.save(
                        story_id, updated_track, expected_version=version,
                        actor=request.synthesized_by,
                    )
                except DirectorDraftConflict:
                    if temporary_path is not None:
                        temporary_path.unlink(missing_ok=True)
                    destination.unlink(missing_ok=True)
                    raise
                except Exception:
                    if temporary_path is not None:
                        temporary_path.unlink(missing_ok=True)
                    destination.unlink(missing_ok=True)
                    raise
                track = DialogueTrack.model_validate(saved["track"])
                version = saved["version"]
                results.append({
                    "cue_id": cue.id, "status": "synthesized",
                    "audio_file": relative_path.as_posix(),
                    "audio_duration_seconds": duration, "version": version,
                })
            except DirectorDraftConflict as exc:
                raise HTTPException(status_code=409, detail=str(exc)) from exc
            except (ValueError, OSError, wave.Error, EOFError, RuntimeError) as exc:
                results.append({"cue_id": cue.id, "status": "failed", "reason": str(exc)})
            completed_candidates += 1
            if progress_callback is not None:
                progress_callback(completed_candidates, total_candidates)
        return {
            "track": track.model_dump(mode="json"),
            "version": version,
            "results": results,
            "synthesized_count": sum(item["status"] == "synthesized" for item in results),
            "failed_count": sum(item["status"] == "failed" for item in results),
            "skipped_count": sum(item["status"] == "skipped" for item in results),
            "remaining_unsynthesized": sum(not cue.audio_file for cue in track.cues),
        }
    except HTTPException:
        raise
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/director/projects/{story_id}/dialogue/synthesize-batch",
    tags=["director", "dialogue"],
)
def synthesize_director_dialogue_batch(
    story_id: str, request: DialogueBatchSynthesisRequest
) -> dict[str, object]:
    """Synthesize a bounded batch synchronously for direct API clients."""
    return _synthesize_director_dialogue_batch_impl(story_id, request)


@router.get(
    "/director/projects/{story_id}/dialogue/revisions",
    tags=["director", "dialogue"],
)
def get_director_project_dialogue_revisions(story_id: str) -> dict[str, object]:
    try:
        return {"revisions": _dialogue_store().revisions(story_id)}
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/director/projects/{story_id}/dialogue/restore",
    tags=["director", "dialogue"],
)
def restore_director_project_dialogue(
    story_id: str, request: DialogueTrackRestoreRequest
) -> dict[str, object]:
    try:
        return _dialogue_store().restore(
            story_id,
            source_version=request.source_version,
            expected_version=request.expected_version,
            actor=request.restored_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/director/projects/{story_id}/export", tags=["director"])
def export_director_project(story_id: str) -> dict[str, object]:
    try:
        return _director_store().export_package(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/director/projects/{story_id}/revisions", tags=["director"])
def get_director_project_revisions(story_id: str) -> dict[str, object]:
    try:
        revisions = _director_store().revisions(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"revisions": revisions}


@router.post("/director/projects/{story_id}/restore", tags=["director"])
def restore_director_project_revision(
    story_id: str, request: DirectorDraftRestoreRequest
) -> dict[str, object]:
    try:
        record = _director_store().restore(
            story_id,
            source_version=request.source_version,
            expected_version=request.expected_version,
            actor=request.restored_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"project": _director_record_payload(record)}


@router.post("/director/projects/{story_id}/branches", tags=["director"], status_code=201)
def branch_director_project(
    story_id: str, request: DirectorDraftBranchRequest
) -> dict[str, object]:
    try:
        record = _director_store().branch(
            story_id,
            new_story_id=request.new_story_id,
            source_version=request.source_version,
            actor=request.branched_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DirectorStoreError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"project": _director_record_payload(record)}


@router.get("/director/projects/{story_id}/events", tags=["director"])
def get_director_project_events(story_id: str) -> dict[str, object]:
    try:
        events = _director_store().events(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"events": events}


@router.post("/director/brief/parse", tags=["director"])
def parse_director_story_brief(request: StoryTextParseRequest) -> dict[str, object]:
    """Turn raw story text into an editable, unapproved scene outline."""
    try:
        brief, draft, notes = parse_story_text(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "parser": {"mode": "deterministic_heuristic", "notes": notes},
        "approval_required": True,
        "brief": brief.model_dump(mode="json"),
        "draft": draft.model_dump(mode="json"),
    }


@router.post("/director/drafts/generate", tags=["director"])
def generate_director_draft(brief: StoryBrief) -> dict[str, object]:
    """Generate a bounded, schema-constrained draft with the configured provider."""
    try:
        provider = create_director_provider_from_env()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if provider is None:
        raise HTTPException(
            status_code=503,
            detail="Configure STORYRIG_LLM_MODEL to enable story director generation.",
        )
    try:
        draft = generate_story_draft(brief, provider)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    try:
        project = _director_store().create(brief, draft, actor="director")
    except DirectorDraftConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "approval_required": True,
        "draft": draft.model_dump(mode="json"),
        "project": _director_record_payload(project),
    }


@router.post("/director/drafts/validate", tags=["director"])
def validate_director_draft(request: DirectorDraftValidationRequest) -> dict[str, object]:
    """Validate a generated draft and return it in a non-approved state."""
    pending = request.draft.model_copy(
        update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
    )
    errors = validate_story_draft(request.brief, pending)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    continuity = validate_story_continuity(request.brief, pending)
    return {
        "valid": True,
        "approval_required": True,
        "draft": pending.model_dump(mode="json"),
        "continuity": {
            "valid": continuity.valid,
            "warnings": [
                issue.model_dump(mode="json") for issue in continuity.warnings
            ],
        },
    }


@router.post("/director/drafts/continuity", tags=["director"])
def check_director_draft_continuity(
    request: DirectorDraftValidationRequest,
) -> dict[str, object]:
    """Return deterministic cross-scene continuity errors and review warnings."""
    pending = request.draft.model_copy(
        update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
    )
    report = validate_story_continuity(request.brief, pending)
    return {
        "valid": report.valid,
        "approval_required": True,
        "errors": [issue.model_dump(mode="json") for issue in report.errors],
        "warnings": [issue.model_dump(mode="json") for issue in report.warnings],
    }


@router.post("/director/drafts/approve", tags=["director"])
def approve_director_draft(
    request: DirectorDraftApprovalRequest,
    _: Annotated[None, Depends(_require_director_approval_key)],
) -> dict[str, object]:
    """Approve a validated draft through an explicit human-triggered API action."""
    pending = request.draft.model_copy(
        update={"approval_status": DraftApprovalStatus.PENDING_APPROVAL}
    )
    errors = validate_story_draft(request.brief, pending)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    try:
        approved = approve_story_draft(
            pending,
            approved_by=request.approved_by,
            confirmation=request.confirmation,
        )
        scenes = compile_approved_scenes(approved)
        timeline = compile_approved_timeline(approved)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "approved": True,
        "approved_by": request.approved_by.strip(),
        "draft": approved.model_dump(mode="json"),
        "scenes": [scene.model_dump(mode="json") for scene in scenes],
        "timeline": timeline.model_dump(mode="json"),
    }


@router.get("/library/characters", tags=["characters"])
def list_library_characters(q: str | None = None) -> dict[str, object]:
    characters = _character_library_store().list(q)
    return {
        "count": len(characters),
        "characters": [
            {
                "definition": item.definition.model_dump(mode="json"),
                "version": item.version,
                "updated_at": item.updated_at,
            }
            for item in characters
        ],
    }


@router.post("/library/characters", tags=["characters"], status_code=201)
def create_library_character(definition: CharacterDefinition) -> dict[str, object]:
    try:
        stored = _character_library_store().save(definition)
    except CharacterLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.get("/library/characters/{character_id}", tags=["characters"])
def get_library_character(character_id: str) -> dict[str, object]:
    stored = _character_library_store().get(character_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Character not found.")
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.put("/library/characters/{character_id}", tags=["characters"])
def update_library_character(
    character_id: str, request: CharacterLibraryUpdateRequest
) -> dict[str, object]:
    if request.character.id != character_id:
        raise HTTPException(status_code=422, detail="Path and character IDs must match.")
    try:
        stored = _character_library_store().save(
            request.character, expected_version=request.expected_version
        )
    except CharacterLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.delete("/library/characters/{character_id}", tags=["characters"], status_code=204)
def delete_library_character(
    character_id: str,
    request: CharacterLibraryDeleteRequest,
) -> Response:
    try:
        deleted = _character_library_store().delete(
            character_id, expected_version=request.expected_version
        )
    except CharacterLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Character not found.")
    return Response(status_code=204)


@router.get("/library/props", tags=["props"])
def list_library_props(q: str | None = None) -> dict[str, object]:
    props = _prop_library_store().list(q)
    return {
        "count": len(props),
        "props": [
            {
                "definition": item.definition.model_dump(mode="json"),
                "version": item.version,
                "updated_at": item.updated_at,
            }
            for item in props
        ],
    }


@router.post("/library/props", tags=["props"], status_code=201)
def create_library_prop(definition: PropDefinition) -> dict[str, object]:
    try:
        stored = _prop_library_store().save(definition)
    except PropLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.get("/library/props/{prop_id}", tags=["props"])
def get_library_prop(prop_id: str) -> dict[str, object]:
    stored = _prop_library_store().get(prop_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Prop not found.")
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.put("/library/props/{prop_id}", tags=["props"])
def update_library_prop(
    prop_id: str, request: PropLibraryUpdateRequest
) -> dict[str, object]:
    if request.prop.id != prop_id:
        raise HTTPException(status_code=422, detail="Path and prop IDs must match.")
    try:
        stored = _prop_library_store().save(
            request.prop, expected_version=request.expected_version
        )
    except PropLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.delete("/library/props/{prop_id}", tags=["props"], status_code=204)
def delete_library_prop(
    prop_id: str, request: PropLibraryDeleteRequest
) -> Response:
    try:
        deleted = _prop_library_store().delete(
            prop_id, expected_version=request.expected_version
        )
    except PropLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Prop not found.")
    return Response(status_code=204)



def _asset_catalog() -> AssetCatalog:
    database_path = os.environ.get(
        "STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3"
    )
    return AssetCatalog(
        character_store=CharacterLibraryStore(database_path),
        prop_store=PropLibraryStore(database_path),
        scene_store=SceneTemplateLibraryStore(database_path),
        image_root=str(_asset_root()),
    )


@router.get("/library/assets", tags=["assets"])
def list_asset_catalog(
    q: str | None = None,
    kind: str | None = None,
    tags: str | None = None,
) -> dict[str, object]:
    """List reusable assets through one read-only catalogue API."""
    kinds: set[AssetKind] | None = None
    if kind:
        requested = {item.strip().lower() for item in kind.split(",") if item.strip()}
        allowed = {"scene", "character", "prop", "object", "image"}
        if not requested or not requested.issubset(allowed):
            raise HTTPException(
                status_code=422,
                detail="Asset kind must be one or more of: scene, character, prop, object, image.",
            )
        kinds = requested  # type: ignore[assignment]
    requested_tags = {
        item.strip() for item in (tags or "").split(",") if item.strip()
    }
    entries = _asset_catalog().list(
        query=q,
        kinds=kinds,
        tags=requested_tags,
    )
    return {
        "count": len(entries),
        "assets": [entry.model_dump(mode="json") for entry in entries],
    }


@router.get("/library/scene-templates", tags=["scene-templates"])
def list_scene_templates(q: str | None = None) -> dict[str, object]:
    templates = _scene_template_library_store().list(q)
    return {
        "count": len(templates),
        "templates": [
            {
                "definition": item.definition.model_dump(mode="json"),
                "version": item.version,
                "updated_at": item.updated_at,
            }
            for item in templates
        ],
    }


@router.post(
    "/library/scene-templates", tags=["scene-templates"], status_code=201
)
def create_scene_template(
    definition: SceneTemplateDefinition,
) -> dict[str, object]:
    try:
        stored = _scene_template_library_store().save(definition)
    except SceneTemplateLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.get("/library/scene-templates/{template_id}", tags=["scene-templates"])
def get_scene_template(template_id: str) -> dict[str, object]:
    stored = _scene_template_library_store().get(template_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Scene template not found.")
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.put("/library/scene-templates/{template_id}", tags=["scene-templates"])
def update_scene_template(
    template_id: str, request: SceneTemplateLibraryUpdateRequest
) -> dict[str, object]:
    if request.template.id != template_id:
        raise HTTPException(
            status_code=422, detail="Path and scene-template IDs must match."
        )
    try:
        stored = _scene_template_library_store().save(
            request.template, expected_version=request.expected_version
        )
    except SceneTemplateLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.delete(
    "/library/scene-templates/{template_id}",
    tags=["scene-templates"],
    status_code=204,
)
def delete_scene_template(
    template_id: str, request: SceneTemplateLibraryDeleteRequest
) -> Response:
    try:
        deleted = _scene_template_library_store().delete(
            template_id, expected_version=request.expected_version
        )
    except SceneTemplateLibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Scene template not found.")
    return Response(status_code=204)


@router.post("/worlds/validate", tags=["worlds"])
def validate_world_definition(world: WorldDefinition) -> dict[str, object]:
    errors = validate_world(world)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    return {
        "valid": True,
        "world_id": world.id,
        "regions": len(world.regions),
        "locations": len(world.locations),
        "npcs": len(world.npcs),
        "quests": len(world.quests),
        "interactables": len(world.interactables),
    }



_ASSET_MAX_BYTES = 50 * 1024 * 1024


def _asset_root() -> Path:
    return Path(os.environ.get("STORYRIG_ASSET_ROOT", ".storyrig/assets"))


@router.post("/assets", status_code=201, tags=["assets"])
async def upload_asset(
    file: Annotated[UploadFile, File()],
    name: Annotated[str, Form()],
    provenance: Annotated[str, Form()],
    license: Annotated[str, Form()],
    asset_id: Annotated[str | None, Form()] = None,
    tags: Annotated[str, Form()] = "",
) -> dict[str, object]:
    try:
        provenance_record = AssetProvenance.model_validate_json(provenance)
        license_record = AssetLicense.model_validate_json(license)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid provenance or license JSON.") from exc

    root = _asset_root()
    root.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    size = 0
    try:
        with tempfile.NamedTemporaryFile(dir=root, prefix=".upload-", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > _ASSET_MAX_BYTES:
                    raise HTTPException(status_code=413, detail="Image upload exceeds 50 MiB.")
                temporary.write(chunk)
        try:
            record = import_image_asset(
                temporary_path,
                root,
                asset_id=asset_id or uuid.uuid4().hex,
                name=name,
                tags=[tag for tag in tags.split(",") if tag.strip()],
                provenance=provenance_record,
                license=license_record,
            )
        except FileExistsError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except (ValueError, FileNotFoundError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return record.model_dump(mode="json")
    finally:
        await file.close()
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


@router.get("/assets", tags=["assets"])
def browse_assets(q: str | None = None, tag: list[str] | None = None) -> dict[str, object]:
    records = list_image_assets(_asset_root(), query=q, tags=tag)
    return {"count": len(records), "assets": [record.model_dump(mode="json") for record in records]}


@router.get("/assets/{asset_id}", tags=["assets"])
def read_asset(asset_id: str) -> dict[str, object]:
    try:
        record = get_image_asset(_asset_root(), asset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Asset not found.") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return record.model_dump(mode="json")


def _asset_file(asset_id: str, relative_path: str, media_type: str) -> FileResponse:
    try:
        record = get_image_asset(_asset_root(), asset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Asset not found.") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Asset not found.")
    root = _asset_root().resolve()
    path = (root / relative_path).resolve()
    if root not in path.parents or not path.is_file():
        raise HTTPException(status_code=404, detail="Asset file not found.")
    return FileResponse(
        path,
        media_type=media_type,
        headers={
            "Cache-Control": "public, max-age=31536000, immutable",
            "ETag": f'"{record.sha256}"',
        },
    )


@router.get("/assets/{asset_id}/thumbnail", tags=["assets"])
def read_asset_thumbnail(asset_id: str) -> FileResponse:
    try:
        record = get_image_asset(_asset_root(), asset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Asset not found.") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return _asset_file(asset_id, record.thumbnail_path, "image/webp")


@router.get("/assets/{asset_id}/file", tags=["assets"])
def download_asset_file(asset_id: str) -> FileResponse:
    try:
        record = get_image_asset(_asset_root(), asset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Asset not found.") from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return _asset_file(asset_id, record.original_path, record.media_type)



@router.get("/dialogue/voices", tags=["dialogue", "catalog"])
def list_dialogue_voices() -> dict[str, object]:
    """List voices from the configured local TTS provider; no credentials required."""
    try:
        provider = create_speech_provider_from_env()
        voices = provider.list_voices()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    runtime_info = getattr(provider, "runtime_info", None)
    runtime = runtime_info() if callable(runtime_info) else {
        "device": "cpu",
        "gpu_execution_enabled": False,
        "execution_providers": [],
        "gpu_providers": [],
    }
    return {
        "provider": getattr(provider, "provider_name", "espeak-ng"),
        "runtime": runtime,
        "voices": voices,
        "count": len(voices),
    }


@router.post("/dialogue/voices/preview", tags=["dialogue", "catalog"])
def preview_dialogue_voice(request: SpeechSynthesisRequest) -> Response:
    """Synthesize a disposable voice sample without changing any project data."""
    try:
        provider = create_speech_provider_from_env()
        audio_bytes = provider.synthesize(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if not audio_bytes or len(audio_bytes) > 25 * 1024 * 1024:
        raise HTTPException(
            status_code=422,
            detail="Voice preview audio is empty or exceeds 25 MiB.",
        )
    media_types = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg",
        "opus": "audio/opus",
        "aac": "audio/aac",
    }
    headers = {
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
    }
    if request.output_format.value == "wav":
        try:
            audio_bytes = normalize_streaming_wav(audio_bytes)
            headers["X-Audio-Duration"] = f"{measure_wav_duration(audio_bytes):.6f}"
        except (ValueError, wave.Error, EOFError) as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Speech provider returned an invalid WAV file: {exc}",
            ) from exc
    return Response(
        content=audio_bytes,
        media_type=media_types[request.output_format.value],
        headers=headers,
    )


@router.get(
    "/director/projects/{story_id}/dialogue/cues/{cue_id}/audio",
    tags=["director", "dialogue"],
)
def preview_director_dialogue_cue_audio(story_id: str, cue_id: str) -> Response:
    """Stream only the generated audio attached to a cue in the requested project."""
    try:
        current = _dialogue_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if current["track"] is None:
        raise HTTPException(status_code=404, detail="Dialogue track not found.")
    track = DialogueTrack.model_validate(current["track"])
    cue = next((item for item in track.cues if item.id == cue_id), None)
    if cue is None:
        raise HTTPException(status_code=404, detail="Dialogue cue not found.")
    if not cue.audio_file:
        raise HTTPException(status_code=404, detail="Dialogue cue has no generated audio.")
    audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
    audio_path = (audio_root / Path(cue.audio_file)).resolve()
    if audio_path == audio_root or audio_root not in audio_path.parents:
        raise HTTPException(
            status_code=422, detail="Dialogue audio path escapes STORYRIG_AUDIO_ROOT."
        )
    if not audio_path.is_file():
        raise HTTPException(status_code=404, detail="Generated dialogue audio file was not found.")
    media_types = {
        ".aac": "audio/aac", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
        ".opus": "audio/opus", ".wav": "audio/wav",
    }
    media_type = media_types.get(audio_path.suffix.lower())
    if media_type is None:
        raise HTTPException(status_code=422, detail="Unsupported dialogue audio format.")
    headers = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}
    if audio_path.suffix.lower() == ".wav":
        try:
            audio_bytes = normalize_streaming_wav(audio_path.read_bytes())
            headers["X-Audio-Duration"] = f"{measure_wav_duration(audio_bytes):.6f}"
        except (OSError, ValueError, wave.Error, EOFError) as exc:
            raise HTTPException(
                status_code=422, detail=f"Saved dialogue WAV is invalid: {exc}"
            ) from exc
        return Response(content=audio_bytes, media_type=media_type, headers=headers)
    return FileResponse(audio_path, media_type=media_type, headers=headers)
