from __future__ import annotations

import os
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from storyrig.animation.prompt_compiler import compile_prompt_animation
from storyrig.core.charai_library import CharAICharacterLibrary

router = APIRouter(prefix="/api/v1/animation", tags=["animation"])


class PromptAnimationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    prompt: str = Field(min_length=3, max_length=2000)
    duration_seconds: float = Field(default=6, gt=0, le=120)


def _library() -> CharAICharacterLibrary:
    return CharAICharacterLibrary(
        os.environ.get("STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3")
    )


@router.post("/compile")
def compile_animation_prompt(request: PromptAnimationRequest) -> dict[str, object]:
    """Compile a prompt against the saved actor's CharAI species and form."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
    try:
        result = compile_prompt_animation(
            request.prompt,
            form=character.definition.form,
            duration_seconds=request.duration_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "character_id": character.definition.id,
        "character_name": character.definition.name,
        "character_kind": character.definition.kind,
        "duration_seconds": result.duration_seconds,
        "prompt": result.prompt,
        "interpretation": result.interpretation,
        "actions": [item.model_dump(mode="json") for item in result.actions],
        "engine": "CharAI",
        "mode": "composed_charai_actions",
    }
