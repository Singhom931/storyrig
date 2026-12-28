from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from storyrig.core.character_library import CharacterLibraryStore, StoredCharacter
from storyrig.core.models import CharacterDefinition
from storyrig.core.prop_library import PropLibraryStore, StoredProp
from storyrig.core.props import PropDefinition
from storyrig.core.scene_library import (
    SceneTemplateDefinition,
    SceneTemplateLibraryStore,
    StoredSceneTemplate,
)

AssetKind = Literal["scene", "character", "prop", "object"]
AssetSourcingMode = Literal["saved_only", "generate_new", "mixed"]
AssetDefinition = CharacterDefinition | PropDefinition | SceneTemplateDefinition
StoredAsset = StoredCharacter | StoredProp | StoredSceneTemplate
AssetGenerator = Callable[
    [AssetKind, str, str, str, tuple[str, ...]], AssetDefinition
]


class AssetSourceError(ValueError):
    """Base error for policy-aware reusable asset resolution."""


class SavedAssetNotFound(AssetSourceError):
    """Raised when saved_only cannot find a sufficiently relevant asset."""


class AssetGenerationUnavailable(AssetSourceError):
    """Raised when a generation policy is selected without a generator."""


class AssetSourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: AssetKind
    policy: AssetSourcingMode = "mixed"
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=1200)
    tags: list[str] = Field(default_factory=list, max_length=32)
    stable_id: str | None = Field(
        default=None, min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$"
    )


class AssetSourceResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: AssetKind
    asset_id: str
    name: str
    version: int
    reused: bool
    payload: dict[str, object]


@dataclass(frozen=True, slots=True)
class _Candidate:
    asset_id: str
    name: str
    searchable_text: str
    version: int
    payload: AssetDefinition


def _tokens(value: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 1
    }


def _generated_stable_id(request: AssetSourceRequest) -> str:
    """Create a deterministic ID when a planner omits one for a new asset."""
    canonical = {
        "kind": "prop" if request.kind == "object" else request.kind,
        "name": " ".join(request.name.casefold().split()),
        "description": " ".join(request.description.casefold().split()),
        "tags": sorted({" ".join(tag.casefold().split()) for tag in request.tags}),
    }
    digest = hashlib.sha256(
        json.dumps(canonical, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:20]
    return f"generated-{digest}"


class AssetSourceResolver:
    """Resolve saved assets or generate and persist new versioned definitions.

    Existing domain libraries remain the source of truth. Objects currently use
    PropDefinition because StoryRig has no separate object-definition store yet.
    """

    def __init__(
        self,
        *,
        character_store: CharacterLibraryStore,
        prop_store: PropLibraryStore,
        scene_store: SceneTemplateLibraryStore,
        generator: AssetGenerator | None = None,
        minimum_match: float = 0.5,
    ) -> None:
        if not 0 < minimum_match <= 1:
            raise ValueError("minimum_match must be greater than 0 and at most 1.")
        self.character_store = character_store
        self.prop_store = prop_store
        self.scene_store = scene_store
        self.generator = generator
        self.minimum_match = minimum_match

    def _candidates(self, kind: AssetKind) -> list[_Candidate]:
        if kind == "character":
            stored_items = self.character_store.list()
            return [
                _Candidate(
                    asset_id=f"character:{item.definition.id}",
                    name=item.definition.name,
                    searchable_text=" ".join(
                        (
                            item.definition.name,
                            item.definition.hair_style,
                            item.definition.hair_color,
                            item.definition.face_shape,
                            item.definition.clothing_style,
                            item.definition.clothing_color,
                        )
                    ),
                    version=item.version,
                    payload=item.definition,
                )
                for item in stored_items
            ]
        if kind in {"prop", "object"}:
            stored_items = self.prop_store.list()
            return [
                _Candidate(
                    asset_id=f"prop:{item.definition.id}",
                    name=item.definition.name,
                    searchable_text=" ".join(
                        (
                            item.definition.name,
                            item.definition.material,
                            str(item.definition.width),
                            str(item.definition.height),
                        )
                    ),
                    version=item.version,
                    payload=item.definition,
                )
                for item in stored_items
            ]
        stored_items = self.scene_store.list()
        return [
            _Candidate(
                asset_id=f"scene:{item.definition.id}",
                name=item.definition.name,
                searchable_text=" ".join(
                    (
                        item.definition.name,
                        item.definition.description,
                        item.definition.scene.id,
                        item.definition.scene.title,
                    )
                ),
                version=item.version,
                payload=item.definition,
            )
            for item in stored_items
        ]

    def _best_saved_match(self, request: AssetSourceRequest) -> _Candidate | None:
        candidates = self._candidates(request.kind)
        if request.stable_id:
            exact_id = f"{'prop' if request.kind == 'object' else request.kind}:{request.stable_id}"
            exact = next((item for item in candidates if item.asset_id == exact_id), None)
            if exact is not None:
                return exact

        # Keep the planner's requested asset name authoritative. Long story
        # descriptions often contain many incidental words; treating every word
        # equally diluted otherwise exact prop/character matches and caused
        # duplicate generation. Context refines a name match rather than
        # overwhelming it.
        name_terms = _tokens(request.name)
        context_terms = _tokens(" ".join((request.description, *request.tags)))
        if not name_terms and not context_terms:
            return None
        ranked: list[tuple[float, str, _Candidate]] = []
        for candidate in candidates:
            candidate_tokens = _tokens(candidate.searchable_text)
            name_coverage = (
                len(name_terms & candidate_tokens) / len(name_terms)
                if name_terms else 0.0
            )
            context_coverage = (
                len(context_terms & candidate_tokens) / len(context_terms)
                if context_terms else 0.0
            )
            # A name-only request retains its previous intuitive behavior;
            # when context exists, 70% of the score comes from the asset name.
            score = (
                name_coverage
                if not context_terms
                else 0.7 * name_coverage + 0.3 * context_coverage
            )
            if score >= self.minimum_match:
                ranked.append((score, candidate.name.casefold(), candidate))
        if not ranked:
            return None
        ranked.sort(key=lambda item: (-item[0], item[1], item[2].asset_id))
        return ranked[0][2]

    def _generate(self, request: AssetSourceRequest) -> AssetDefinition:
        if not request.stable_id:
            raise AssetSourceError("A stable_id is required when generating a new asset.")
        if self.generator is None:
            raise AssetGenerationUnavailable(
                f"No asset generator is configured for {request.kind!r}."
            )
        definition = self.generator(
            request.kind,
            request.stable_id,
            request.name,
            request.description,
            tuple(request.tags),
        )
        if request.kind == "character" and not isinstance(definition, CharacterDefinition):
            raise AssetSourceError("Character generator returned the wrong definition type.")
        if request.kind in {"prop", "object"} and not isinstance(definition, PropDefinition):
            raise AssetSourceError("Prop/object generator returned the wrong definition type.")
        if request.kind == "scene" and not isinstance(definition, SceneTemplateDefinition):
            raise AssetSourceError("Scene generator returned the wrong definition type.")
        if definition.id != request.stable_id:
            raise AssetSourceError("Generated asset ID must match the requested stable_id.")
        return definition

    def _persist(self, request: AssetSourceRequest, definition: AssetDefinition) -> StoredAsset:
        if isinstance(definition, CharacterDefinition):
            return self.character_store.save(definition)
        if isinstance(definition, PropDefinition):
            return self.prop_store.save(definition)
        if isinstance(definition, SceneTemplateDefinition):
            return self.scene_store.save(definition)
        raise AssetSourceError("Unsupported generated asset definition.")

    def resolve(self, request: AssetSourceRequest | dict[str, object]) -> AssetSourceResult:
        value = AssetSourceRequest.model_validate(request)
        if value.policy in {"generate_new", "mixed"} and value.stable_id is None:
            value = value.model_copy(
                update={"stable_id": _generated_stable_id(value)}
            )
        saved = self._best_saved_match(value)
        if value.policy == "generate_new" and value.stable_id:
            # A deterministic ID makes a generation task safe to retry after the
            # library write succeeds but before its task acknowledgement is stored.
            exact_id = (
                f"{'prop' if value.kind == 'object' else value.kind}:{value.stable_id}"
            )
            saved = next(
                (item for item in self._candidates(value.kind) if item.asset_id == exact_id),
                None,
            )
            if saved is not None:
                return AssetSourceResult(
                    kind=value.kind,
                    asset_id=saved.asset_id,
                    name=saved.name,
                    version=saved.version,
                    reused=True,
                    payload=saved.payload.model_dump(mode="json"),
                )
        if value.policy != "generate_new":
            if saved is not None:
                return AssetSourceResult(
                    kind=value.kind,
                    asset_id=saved.asset_id,
                    name=saved.name,
                    version=saved.version,
                    reused=True,
                    payload=saved.payload.model_dump(mode="json"),
                )
            if value.policy == "saved_only":
                raise SavedAssetNotFound(
                    f"No saved {value.kind} asset sufficiently matches {value.name!r}."
                )

        if value.stable_id is None:
            value = value.model_copy(
                update={"stable_id": _generated_stable_id(value)}
            )
        generated = self._generate(value)
        stored = self._persist(value, generated)
        prefix = "prop" if value.kind == "object" else value.kind
        return AssetSourceResult(
            kind=value.kind,
            asset_id=f"{prefix}:{generated.id}",
            name=generated.name,
            version=stored.version,
            reused=False,
            payload=generated.model_dump(mode="json"),
        )
