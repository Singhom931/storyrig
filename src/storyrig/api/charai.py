from __future__ import annotations

import os

from fastapi import APIRouter, HTTPException, Response

from storyrig.core.charai_library import (
    CharAICharacterDefinition,
    CharAICharacterDeleteRequest,
    CharAICharacterLibrary,
    CharAICharacterUpdateRequest,
    CharAILibraryConflict,
)
from storyrig.render.charai_renderer import (
    charai_action_catalog_details,
    charai_choreography_templates,
)

router = APIRouter(prefix="/api/v1/library/charai-characters", tags=["CharAI characters"])


@router.get("/actions", tags=["CharAI actions"])
def list_charai_actions(
    q: str | None = None, category: str | None = None
) -> dict[str, object]:
    """List the validated CharAI action library and parameter metadata."""
    actions = list(charai_action_catalog_details())
    if q:
        needle = q.casefold().strip()
        actions = [
            item
            for item in actions
            if needle in str(item["name"]).casefold()
            or needle in str(item["category"]).casefold()
            or needle in str(item["example"]).casefold()
        ]
    if category:
        selected_category = category.casefold().strip()
        actions = [
            item for item in actions if item["category"] == selected_category
        ]
    return {
        "count": len(actions),
        "categories": sorted({str(item["category"]) for item in actions}),
        "actions": actions,
    }



@router.get("/actions/templates", tags=["CharAI actions"])
def list_charai_choreography_templates(
    form: str | None = None,
) -> dict[str, object]:
    """List curated action sequences compatible with the requested CharAI rig."""
    if form is not None and form not in {"skin", "puppet"}:
        raise HTTPException(status_code=422, detail="Form must be 'skin' or 'puppet'.")
    templates = list(charai_choreography_templates(form))
    return {
        "count": len(templates),
        "categories": sorted({str(item["category"]) for item in templates}),
        "templates": templates,
    }


def _store() -> CharAICharacterLibrary:
    return CharAICharacterLibrary(
        os.environ.get("STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3")
    )


def _payload(stored) -> dict[str, object]:
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


@router.get("")
def list_charai_characters(q: str | None = None) -> dict[str, object]:
    characters = _store().list(q)
    return {"count": len(characters), "characters": [_payload(item) for item in characters]}


@router.post("", status_code=201)
def create_charai_character(
    definition: CharAICharacterDefinition, response: Response
) -> dict[str, object]:
    store = _store()
    try:
        return _payload(store.save(definition))
    except CharAILibraryConflict as exc:
        # Generation can retry a create after the character was already saved.
        # Reuse the canonical saved design rather than failing or overwriting it.
        existing = store.get(definition.id)
        if existing is None:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        response.status_code = 200
        return _payload(existing)


@router.get("/{character_id}")
def get_charai_character(character_id: str) -> dict[str, object]:
    stored = _store().get(character_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="CharAI character not found.")
    return _payload(stored)


@router.put("/{character_id}")
def update_charai_character(
    character_id: str, request: CharAICharacterUpdateRequest
) -> dict[str, object]:
    if request.character.id != character_id:
        raise HTTPException(status_code=422, detail="Path and character IDs must match.")
    try:
        return _payload(
            _store().save(request.character, expected_version=request.expected_version)
        )
    except CharAILibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete("/{character_id}", status_code=204)
def delete_charai_character(
    character_id: str, request: CharAICharacterDeleteRequest
) -> Response:
    try:
        deleted = _store().delete(character_id, expected_version=request.expected_version)
    except CharAILibraryConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="CharAI character not found.")
    return Response(status_code=204)
