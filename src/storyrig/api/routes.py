from fastapi import APIRouter, HTTPException

from storyrig.core.catalog import motion_catalog
from storyrig.core.models import ScenePlan
from storyrig.core.validation import validate_scene

router = APIRouter(prefix="/api/v1")


@router.get("/catalog/motions", tags=["catalog"])
def get_motion_catalog() -> list[dict[str, str]]:
    return motion_catalog()


@router.post("/scenes/validate", tags=["scenes"])
def validate_scene_plan(plan: ScenePlan) -> dict[str, object]:
    errors = validate_scene(plan)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    return {"valid": True, "scene_id": plan.id, "approval_status": plan.approval_status}
