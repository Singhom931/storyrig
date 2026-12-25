from fastapi import APIRouter, HTTPException

from storyrig.animation.clips import ClipSampleRequest, sample_clip
from storyrig.animation.timeline import TimelineSampleRequest, sample_timeline
from storyrig.core.catalog import motion_catalog
from storyrig.core.models import ScenePlan
from storyrig.core.validation import validate_scene, validate_world
from storyrig.core.world import WorldDefinition
from storyrig.render.scene_svg import (
    SceneFrameRequest,
    ScenePreviewRequest,
    SceneRenderRequest,
    render_scene_frame,
    render_scene_sequence,
    render_scene_svg,
)

router = APIRouter(prefix="/api/v1")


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


@router.post("/scenes/preview", tags=["scenes"])
def preview_scene(request: ScenePreviewRequest) -> dict[str, object]:
    try:
        svg = render_scene_svg(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"scene_id": request.id, "svg": svg}


@router.post("/scenes/frame", tags=["scenes", "animation"])
def render_animation_frame(request: SceneFrameRequest) -> dict[str, object]:
    try:
        return render_scene_frame(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/scenes/render", tags=["scenes", "animation"])
def render_animation_sequence(request: SceneRenderRequest) -> dict[str, object]:
    try:
        return render_scene_sequence(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/scenes/validate", tags=["scenes"])
def validate_scene_plan(plan: ScenePlan) -> dict[str, object]:
    errors = validate_scene(plan)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    return {"valid": True, "scene_id": plan.id, "approval_status": plan.approval_status}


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
