from __future__ import annotations

import os
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from storyrig.api.routes import _validate_scene_assets
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
)
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.core.scene_library import (
    SceneTemplateLibraryConflict,
    SceneTemplateLibraryStore,
)
from storyrig.render.scene_svg import ScenePreviewRequest

router = APIRouter(prefix="/api/v1", tags=["scene-templates"])


class SceneTemplateApplicationRequest(BaseModel):
    template_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    scene_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    expected_version: int = Field(ge=0)
    expected_project_version: int = Field(ge=1)
    expected_template_version: int = Field(ge=1)
    updated_by: str = Field(min_length=1, max_length=120)


def _database_path() -> str:
    return os.environ.get("STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3")


@router.post("/director/projects/{story_id}/scenes/apply-template")
def apply_scene_template(
    story_id: str, request: SceneTemplateApplicationRequest
) -> dict[str, Any]:
    """Copy a saved template into one pending scene without changing its identity or cast."""
    templates = SceneTemplateLibraryStore(_database_path())
    compositions = SceneCompositionStore(_database_path())

    stored = templates.get(request.template_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Scene template was not found.")
    if stored.version != request.expected_template_version:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Stale scene template version; current version is {stored.version}. "
                "Reload the template before applying it."
            ),
        )

    try:
        project = DirectorDraftStore(_database_path()).get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if project.status != "pending_approval":
        raise HTTPException(
            status_code=409,
            detail="Approved story projects cannot receive scene templates.",
        )
    if project.version != request.expected_project_version:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Stale story project version; current version is {project.version}. "
                "Reload the project before applying the template."
            ),
        )
    if request.scene_id not in {scene.id for scene in project.draft.scenes}:
        raise HTTPException(status_code=404, detail="Target scene is not part of this story.")

    try:
        snapshot = compositions.get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    current_scenes = snapshot["scene_requests"]
    current_scene = current_scenes.get(request.scene_id)
    if current_scene is None:
        raise HTTPException(
            status_code=409,
            detail=(
                "The target scene has no saved composition. Auto-compose or save its "
                "current layout first so StoryRig can preserve its story character identities."
            ),
        )

    # The template is a composition preset, not a replacement story. Keep the
    # target scene's identity, title, and exact story-character definitions.
    applied_scene = stored.definition.scene.model_dump(mode="json")
    applied_scene["id"] = request.scene_id
    applied_scene["title"] = current_scene.get("title", applied_scene["title"])
    applied_scene["characters"] = current_scene.get("characters", [])

    try:
        _validate_scene_assets(ScenePreviewRequest.model_validate(applied_scene))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    updated_scenes = dict(current_scenes)
    updated_scenes[request.scene_id] = applied_scene
    try:
        saved = compositions.save(
            story_id,
            updated_scenes,
            expected_version=request.expected_version,
            expected_project_version=request.expected_project_version,
            actor=request.updated_by,
        )
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (DirectorDraftConflict, SceneTemplateLibraryConflict) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "story_id": story_id,
        "scene_id": request.scene_id,
        "template_id": request.template_id,
        "version": saved["version"],
        "scene_requests": saved["scene_requests"],
        "preserved_character_count": len(applied_scene["characters"]),
        "approval_status": project.status,
    }
