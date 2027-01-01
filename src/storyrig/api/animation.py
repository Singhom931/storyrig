from __future__ import annotations

import hashlib
import os

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.animation.prompt_compiler import (
    PromptAnimationCompilation,
    compile_prompt_animation,
)
from storyrig.core.charai_library import CharAICharacterLibrary
from storyrig.core.charai_performance_library import (
    CharAIPerformanceConflict,
    CharAIPerformanceDefinition,
    CharAIPerformanceLibrary,
)
from storyrig.core.director_provider import create_director_provider_from_env
from storyrig.core.director_store import (
    DirectorDraftConflict,
    DirectorDraftNotFound,
    DirectorDraftStore,
)
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.render.charai_renderer import (
    CharAIActionKeyframe,
    CharAIRenderCharacter,
    charai_action_catalog,
    render_charai_svg_frames,
)
from storyrig.render.scene_svg import ScenePreviewRequest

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


@router.post("/preview")
def preview_animation_prompt(request: PromptAnimationRequest) -> dict[str, object]:
    """Compile and render a small contact sheet of the requested CharAI performance."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
    try:
        result = compile_prompt_animation(
            request.prompt,
            form=character.definition.form,
            duration_seconds=request.duration_seconds,
        )
        render_character = CharAIRenderCharacter(
            id=character.definition.id,
            form=character.definition.form,
            name=character.definition.name,
            base_character=character.definition.base_character,
            definition=character.definition.definition,
            actions=result.actions,
        )
        sample_count = min(8, max(2, int(request.duration_seconds * 2) + 1))
        times = [
            round(index * request.duration_seconds / (sample_count - 1), 3)
            for index in range(sample_count)
        ]
        frames = render_charai_svg_frames(
            [render_character],
            times,
            duration_seconds=request.duration_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {
        "character_id": character.definition.id,
        "character_name": character.definition.name,
        "interpretation": result.interpretation,
        "times": times,
        "frames": frames,
        "engine": "CharAI",
    }




class ManualActionPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    duration_seconds: float = Field(default=6, gt=0, le=120)
    actions: list[CharAIActionKeyframe] = Field(min_length=1, max_length=40)

    @model_validator(mode="after")
    def validate_action_times(self) -> ManualActionPreviewRequest:
        if any(item.time_seconds > self.duration_seconds for item in self.actions):
            raise ValueError("Every action time must fall within the preview duration.")
        return self


@router.post("/actions/preview")
def preview_manual_charai_actions(
    request: ManualActionPreviewRequest,
) -> dict[str, object]:
    """Render a manually authored, schema-validated CharAI action timeline."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
    try:
        render_character = CharAIRenderCharacter(
            id=character.definition.id,
            form=character.definition.form,
            name=character.definition.name,
            base_character=character.definition.base_character,
            definition=character.definition.definition,
            actions=request.actions,
        )
        sample_count = min(12, max(3, int(request.duration_seconds * 2) + 1))
        times = [
            round(index * request.duration_seconds / (sample_count - 1), 3)
            for index in range(sample_count)
        ]
        frames = render_charai_svg_frames(
            [render_character],
            times,
            duration_seconds=request.duration_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {
        "character_id": character.definition.id,
        "character_name": character.definition.name,
        "actions": [item.model_dump(mode="json") for item in request.actions],
        "times": times,
        "frames": frames,
        "engine": "CharAI",
        "mode": "manual_action_timeline",
    }


class AttachPromptAnimationRequest(PromptAnimationRequest):
    expected_version: int = Field(ge=0)
    start_seconds: float = Field(default=0, ge=0)
    updated_by: str = Field(default="animation-studio", min_length=1, max_length=120)


def _director_database_path() -> str:
    return os.environ.get("STORYRIG_DIRECTOR_DB", ".storyrig/director.sqlite3")


@router.post("/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach")
def attach_prompt_animation_to_scene(
    story_id: str,
    scene_id: str,
    character_id: str,
    request: AttachPromptAnimationRequest,
) -> dict[str, object]:
    """Append a compiled CharAI performance to a saved actor in a project scene."""
    if request.character_id != character_id:
        raise HTTPException(
            status_code=422,
            detail="The path character_id must match the request character_id.",
        )
    database_path = _director_database_path()
    try:
        project = DirectorDraftStore(database_path).get(story_id)
        scene_draft = next(
            (
                item for item in project.draft.get("scenes", [])
                if item.get("scene_id") == scene_id
            ),
            None,
        )
        if scene_draft is None:
            raise HTTPException(status_code=404, detail="Story scene not found.")
        scene_duration = float(scene_draft.get("duration_seconds", 0))
        if request.start_seconds + request.duration_seconds > scene_duration:
            raise HTTPException(
                status_code=422,
                detail="Animation interval must fit inside the selected scene duration.",
            )
        library_character = _library().get(character_id)
        if library_character is None:
            raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
        result = compile_prompt_animation(
            request.prompt,
            form=library_character.definition.form,
            duration_seconds=request.duration_seconds,
        )
        store = SceneCompositionStore(database_path)
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise DirectorDraftConflict(
                f"Stale scene composition version; current version is {current['version']}."
            )
        scene_payload = current["scene_requests"].get(scene_id)
        if scene_payload is None:
            raise HTTPException(
                status_code=404,
                detail="Scene composition not found. Create the scene composition first.",
            )
        scene = ScenePreviewRequest.model_validate(scene_payload)
        actor_index = next(
            (
                index for index, actor in enumerate(scene.charai_characters)
                if actor.id == character_id
            ),
            None,
        )
        if actor_index is None:
            raise HTTPException(
                status_code=404,
                detail="The selected saved CharAI character is not placed in this scene.",
            )
        actor = scene.charai_characters[actor_index]
        if actor.form != library_character.definition.form:
            raise HTTPException(
                status_code=409,
                detail="The scene actor form no longer matches the saved CharAI character.",
            )
        appended = [
            item.model_copy(
                update={
                    "time_seconds": round(
                        item.time_seconds + request.start_seconds, 3
                    )
                }
            )
            for item in result.actions
        ]
        combined = sorted([*actor.actions, *appended], key=lambda item: item.time_seconds)
        if len(combined) > 40:
            raise HTTPException(
                status_code=422,
                detail=(
                    "CharAI actor already has 40 action keyframes; "
                    "remove or consolidate actions first."
                ),
            )
        updated_actor = actor.model_copy(
            update={
                "actions": combined,
                "action": combined[0].action if combined else actor.action,
            }
        )
        actors = list(scene.charai_characters)
        actors[actor_index] = updated_actor
        updated_scene = scene.model_copy(update={"charai_characters": actors})
        scene_requests = dict(current["scene_requests"])
        scene_requests[scene_id] = updated_scene.model_dump(mode="json")
        saved = store.save(
            story_id,
            scene_requests,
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
        "story_id": story_id,
        "scene_id": scene_id,
        "character_id": character_id,
        "character_name": library_character.definition.name,
        "scene_composition_version": saved["version"],
        "attached_actions": [item.model_dump(mode="json") for item in appended],
        "total_actor_actions": len(combined),
        "status": "attached",
    }


class SavePromptPerformanceRequest(PromptAnimationRequest):
    performance_id: str = Field(
        min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$"
    )
    name: str = Field(min_length=1, max_length=120)



class ManualActionSaveRequest(ManualActionPreviewRequest):
    performance_id: str = Field(
        min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$"
    )
    name: str = Field(min_length=1, max_length=120)


@router.post("/library/actions", status_code=201)
def save_manual_charai_performance(
    request: ManualActionSaveRequest,
) -> dict[str, object]:
    """Persist a manually authored and validated CharAI action timeline."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
    try:
        definition = CharAIPerformanceDefinition(
            id=request.performance_id,
            name=request.name,
            form=character.definition.form,
            prompt="Manually authored CharAI action timeline.",
            duration_seconds=request.duration_seconds,
            interpretation=[
                item.action.split("(", 1)[0].replace("_", " ")
                for item in request.actions
            ],
            actions=request.actions,
        )
        stored = _performance_store().save(definition)
    except CharAIPerformanceConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _stored_performance_payload(stored)


class DeletePerformanceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)


class UpdatePerformanceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=120)
    prompt: str = Field(min_length=3, max_length=2000)
    duration_seconds: float = Field(gt=0, le=120)
    interpretation: list[str] = Field(min_length=1, max_length=20)
    actions: list[dict[str, object]] = Field(min_length=1, max_length=40)


def _performance_store():
    return CharAIPerformanceLibrary(_director_database_path())


def _stored_performance_payload(stored) -> dict[str, object]:
    return {
        "definition": stored.definition.model_dump(mode="json"),
        "version": stored.version,
        "updated_at": stored.updated_at,
    }


class GeneratedActionSequence(BaseModel):
    """LLM-authored action sequence, validated against the installed safe DSL."""

    model_config = ConfigDict(extra="forbid")
    interpretation: list[str] = Field(min_length=1, max_length=20)
    actions: list[CharAIActionKeyframe] = Field(min_length=1, max_length=40)

    @model_validator(mode="after")
    def validate_sequence(self) -> GeneratedActionSequence:
        times = [item.time_seconds for item in self.actions]
        if times != sorted(times) or len(times) != len(set(times)):
            raise ValueError("Generated action times must be unique and ordered.")
        return self


def _compile_or_generate_action_performance(
    prompt: str, *, form: str, duration_seconds: float
) -> PromptAnimationCompilation:
    """Compose installed primitives first, then use an explicitly configured LLM."""
    try:
        return compile_prompt_animation(
            prompt, form=form, duration_seconds=duration_seconds
        )
    except ValueError as compile_error:
        if "could not identify a supported movement" not in str(compile_error):
            raise

    provider = create_director_provider_from_env()
    if provider is None:
        raise ValueError(
            "This action is not in the preloaded prompt compiler. Configure an "
            "explicit StoryRig LLM provider to author a reusable safe performance."
        )
    if not hasattr(provider, "generate_structured"):
        raise ValueError("The configured director provider cannot author action performances.")

    schema = GeneratedActionSequence.model_json_schema()
    system_prompt = (
        "You are StoryRig's character-performance specialist. Create a short, "
        "production-ready sequence for the requested character action. Use only "
        "the supplied installed CharAI action names and safe named arguments. "
        "Do not emit code, scripts, new action names, or external actions. "
        "Return actions in strictly increasing time order, within the requested "
        "duration. Use species-compatible actions for the requested character form. "
        "Prefer a small sequence of existing primitives that clearly communicates "
        "the requested beat. Installed safe action names: "
        + ", ".join(charai_action_catalog())
    )
    raw = provider.generate_structured(
        system_prompt=system_prompt,
        user_prompt=(
            f"Character form: {form}\n"
            f"Duration seconds: {duration_seconds}\n"
            f"Requested performance: {prompt}"
        ),
        output_schema=schema,
        schema_name="storyrig_action_performance",
    )
    generated = GeneratedActionSequence.model_validate(raw)
    if generated.actions[-1].time_seconds > duration_seconds:
        raise ValueError("Generated action exceeds the requested performance duration.")
    return PromptAnimationCompilation(
        prompt=prompt,
        duration_seconds=duration_seconds,
        form=form,
        actions=generated.actions,
        interpretation=generated.interpretation,
    )


class ResolvePromptPerformanceRequest(PromptAnimationRequest):
    """Compile a missing action sequence once and reuse it from the persistent library."""


@router.post("/library/resolve", status_code=200)
def resolve_prompt_charai_performance(
    request: ResolvePromptPerformanceRequest,
) -> dict[str, object]:
    """Reuse a matching performance or compile, validate, and persist it on demand."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")

    identity = (
        f"{character.definition.form}|{request.duration_seconds:.3f}|"
        f"{request.prompt.strip().casefold()}"
    )
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
    performance_id = f"generated_{digest}"
    store = _performance_store()
    existing = store.get(performance_id)
    if existing is not None:
        if existing.definition.form != character.definition.form:
            raise HTTPException(
                status_code=409,
                detail="Cached performance is incompatible with this character form.",
            )
        return {
            **_stored_performance_payload(existing),
            "performance_id": performance_id,
            "reused": True,
        }

    try:
        compiled = _compile_or_generate_action_performance(
            request.prompt,
            form=character.definition.form,
            duration_seconds=request.duration_seconds,
        )
        definition = CharAIPerformanceDefinition(
            id=performance_id,
            name=("Generated: " + request.prompt.strip())[:120],
            form=character.definition.form,
            prompt=compiled.prompt,
            duration_seconds=compiled.duration_seconds,
            interpretation=compiled.interpretation,
            actions=compiled.actions,
        )
        try:
            stored = store.save(definition)
            reused = False
        except CharAIPerformanceConflict:
            # Another request may have compiled the same prompt concurrently.
            stored = store.get(performance_id)
            if stored is None:
                raise
            reused = True
    except CharAIPerformanceConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        **_stored_performance_payload(stored),
        "performance_id": performance_id,
        "reused": reused,
    }


@router.get("/library")
def list_saved_charai_performances(q: str | None = None) -> dict[str, object]:
    """List reusable CharAI performances, optionally filtered by name or prompt."""
    items = _performance_store().list(q)
    return {
        "count": len(items),
        "performances": [_stored_performance_payload(item) for item in items],
    }


@router.post("/library", status_code=201)
def save_prompt_charai_performance(
    request: SavePromptPerformanceRequest,
) -> dict[str, object]:
    """Compile a prompt and persist it as a reusable CharAI performance."""
    character = _library().get(request.character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
    try:
        compiled = compile_prompt_animation(
            request.prompt,
            form=character.definition.form,
            duration_seconds=request.duration_seconds,
        )
        definition = CharAIPerformanceDefinition(
            id=request.performance_id,
            name=request.name,
            form=character.definition.form,
            prompt=compiled.prompt,
            duration_seconds=compiled.duration_seconds,
            interpretation=compiled.interpretation,
            actions=compiled.actions,
        )
        stored = _performance_store().save(definition)
    except CharAIPerformanceConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _stored_performance_payload(stored)


@router.put("/library/{performance_id}")
def update_saved_charai_performance(
    performance_id: str, request: UpdatePerformanceRequest
) -> dict[str, object]:
    """Replace editable performance timing/actions with optimistic version checks."""
    store = _performance_store()
    current = store.get(performance_id)
    if current is None:
        raise HTTPException(status_code=404, detail="CharAI performance not found.")
    try:
        definition = CharAIPerformanceDefinition(
            id=performance_id,
            name=request.name,
            form=current.definition.form,
            prompt=request.prompt,
            duration_seconds=request.duration_seconds,
            interpretation=request.interpretation,
            actions=request.actions,
        )
        stored = store.save(definition, expected_version=request.expected_version)
    except CharAIPerformanceConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _stored_performance_payload(stored)


@router.get("/library/{performance_id}")
def get_saved_charai_performance(performance_id: str) -> dict[str, object]:
    stored = _performance_store().get(performance_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="CharAI performance not found.")
    return _stored_performance_payload(stored)


@router.delete("/library/{performance_id}", status_code=204)
def delete_saved_charai_performance(
    performance_id: str, request: DeletePerformanceRequest
):
    try:
        deleted = _performance_store().delete(
            performance_id, expected_version=request.expected_version
        )
    except CharAIPerformanceConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="CharAI performance not found.")
    return Response(status_code=204)



class AttachSavedPerformanceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=0)
    start_seconds: float = Field(default=0, ge=0)
    updated_by: str = Field(default="animation-studio", min_length=1, max_length=120)


@router.post(
    "/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach-saved/{performance_id}"
)
def attach_saved_charai_performance(
    story_id: str,
    scene_id: str,
    character_id: str,
    performance_id: str,
    request: AttachSavedPerformanceRequest,
) -> dict[str, object]:
    """Apply a saved reusable performance to a compatible actor in a scene."""
    database_path = _director_database_path()
    try:
        project = DirectorDraftStore(database_path).get(story_id)
        scene_draft = next(
            (
                item for item in project.draft.get("scenes", [])
                if item.get("scene_id") == scene_id
            ),
            None,
        )
        if scene_draft is None:
            raise HTTPException(status_code=404, detail="Story scene not found.")
        character = _library().get(character_id)
        if character is None:
            raise HTTPException(status_code=404, detail="Saved CharAI character not found.")
        performance = CharAIPerformanceLibrary(database_path).get(performance_id)
        if performance is None:
            raise HTTPException(status_code=404, detail="CharAI performance not found.")
        definition = performance.definition
        if definition.form != character.definition.form:
            raise HTTPException(
                status_code=409,
                detail="Saved performance form is incompatible with this character.",
            )
        if request.start_seconds + definition.duration_seconds > float(
            scene_draft.get("duration_seconds", 0)
        ):
            raise HTTPException(
                status_code=422,
                detail="Performance interval must fit inside the selected scene duration.",
            )
        store = SceneCompositionStore(database_path)
        current = store.get(story_id)
        if current["version"] != request.expected_version:
            raise DirectorDraftConflict(
                f"Stale scene composition version; current version is {current['version']}."
            )
        scene_payload = current["scene_requests"].get(scene_id)
        if scene_payload is None:
            raise HTTPException(
                status_code=404,
                detail="Scene composition not found. Create the scene composition first.",
            )
        scene = ScenePreviewRequest.model_validate(scene_payload)
        actor_index = next(
            (
                index for index, actor in enumerate(scene.charai_characters)
                if actor.id == character_id
            ),
            None,
        )
        if actor_index is None:
            raise HTTPException(
                status_code=404,
                detail="The selected saved CharAI character is not placed in this scene.",
            )
        actor = scene.charai_characters[actor_index]
        if actor.form != definition.form:
            raise HTTPException(
                status_code=409,
                detail="The scene actor form is incompatible with this performance.",
            )
        appended = [
            item.model_copy(
                update={"time_seconds": round(item.time_seconds + request.start_seconds, 3)}
            )
            for item in definition.actions
        ]
        combined = sorted(
            [*actor.actions, *appended], key=lambda item: item.time_seconds
        )
        if len(combined) > 40:
            raise HTTPException(
                status_code=422,
                detail="CharAI actor already has 40 action keyframes.",
            )
        actors = list(scene.charai_characters)
        actors[actor_index] = actor.model_copy(
            update={
                "actions": combined,
                "action": combined[0].action if combined else actor.action,
            }
        )
        scene_requests = dict(current["scene_requests"])
        scene_requests[scene_id] = scene.model_copy(
            update={"charai_characters": actors}
        ).model_dump(mode="json")
        saved = store.save(
            story_id,
            scene_requests,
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
        "story_id": story_id,
        "scene_id": scene_id,
        "character_id": character_id,
        "performance_id": performance_id,
        "performance_name": definition.name,
        "scene_composition_version": saved["version"],
        "attached_actions": [item.model_dump(mode="json") for item in appended],
        "total_actor_actions": len(combined),
        "status": "attached",
    }
