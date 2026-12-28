from __future__ import annotations

# ruff: noqa: I001

import typing

from pydantic import BaseModel, ConfigDict, Field

from storyrig.core.asset_registry import list_image_assets
from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.prop_library import PropLibraryStore
from storyrig.core.scene_library import SceneTemplateLibraryStore


AssetKind = typing.Literal["scene", "character", "prop", "object", "image"]


class AssetCatalogEntry(BaseModel):
    """Common searchable envelope; payload remains in its existing domain store."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    asset_id: str = Field(min_length=1, max_length=180)
    kind: AssetKind
    source_id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=1200)
    tags: tuple[str, ...] = ()
    version: int = Field(ge=1)
    updated_at: str | None = None
    payload_ref: str = Field(min_length=1, max_length=240)
    preview_ref: str | None = None
    provenance: dict[str, object] | None = None
    license: dict[str, object] | None = None
    sha256: str | None = None
    media_type: str | None = None
    size_bytes: int | None = None
    width: int | None = None
    height: int | None = None


class AssetCatalog:
    """Read-only unified index over StoryRig's existing versioned asset stores.

    This facade deliberately does not copy payloads into a second database.
    Domain stores remain authoritative until a later migration explicitly
    introduces a shared persistence layer.
    """

    def __init__(
        self,
        *,
        character_store: CharacterLibraryStore,
        prop_store: PropLibraryStore,
        scene_store: SceneTemplateLibraryStore,
        image_root: str,
    ) -> None:
        self.character_store = character_store
        self.prop_store = prop_store
        self.scene_store = scene_store
        self.image_root = image_root

    @staticmethod
    def _catalog_id(kind: str, source_id: str) -> str:
        return f"{kind}:{source_id}"

    def list(
        self,
        *,
        query: str | None = None,
        kinds: set[AssetKind] | None = None,
        tags: set[str] | None = None,
    ) -> list[AssetCatalogEntry]:
        """Return deterministic, filtered summaries across all existing libraries."""
        wanted_kinds = (
            kinds
            if kinds is not None
            else {"scene", "character", "prop", "object", "image"}
        )
        wanted_tags = {tag.strip().casefold() for tag in (tags or set()) if tag.strip()}
        search = (query or "").strip().casefold()
        entries: list[AssetCatalogEntry] = []

        if "character" in wanted_kinds:
            for stored in self.character_store.list():
                definition = stored.definition
                traits = (
                    f"{definition.hair_style} hair",
                    f"{definition.clothing_style} clothing",
                    f"{definition.shape.value} style",
                )
                entries.append(AssetCatalogEntry(
                    asset_id=self._catalog_id("character", definition.id),
                    kind="character",
                    source_id=definition.id,
                    name=definition.name,
                    description=", ".join(traits),
                    tags=("character", definition.hair_style, definition.clothing_style),
                    version=stored.version,
                    updated_at=stored.updated_at,
                    payload_ref=f"character:{definition.id}",
                    preview_ref=(
                        f"image:{definition.asset_id}" if definition.asset_id else None
                    ),
                ))

        if "prop" in wanted_kinds:
            for stored in self.prop_store.list():
                definition = stored.definition
                entries.append(AssetCatalogEntry(
                    asset_id=self._catalog_id("prop", definition.id),
                    kind="prop",
                    source_id=definition.id,
                    name=definition.name,
                    description=(
                        f"{definition.material} object, "
                        f"{definition.width:g} by {definition.height:g}"
                    ),
                    tags=("prop", definition.material),
                    version=stored.version,
                    updated_at=stored.updated_at,
                    payload_ref=f"prop:{definition.id}",
                    preview_ref=(
                        f"image:{definition.asset_id}" if definition.asset_id else None
                    ),
                ))

        if "scene" in wanted_kinds:
            for stored in self.scene_store.list():
                definition = stored.definition
                entries.append(AssetCatalogEntry(
                    asset_id=self._catalog_id("scene", definition.id),
                    kind="scene",
                    source_id=definition.id,
                    name=definition.name,
                    description=definition.description or definition.scene.title,
                    tags=("scene", "template"),
                    version=stored.version,
                    updated_at=stored.updated_at,
                    payload_ref=f"scene-template:{definition.id}",
                ))

        if "image" in wanted_kinds:
            for record in list_image_assets(self.image_root):
                entries.append(AssetCatalogEntry(
                    asset_id=self._catalog_id("image", record.id),
                    kind="image",
                    source_id=record.id,
                    name=record.name,
                    description=record.filename,
                    tags=tuple(record.tags),
                    version=1,
                    payload_ref=f"image:{record.id}",
                    preview_ref=f"thumbnail:{record.id}",
                    provenance=record.provenance.model_dump(mode="json"),
                    license=record.license.model_dump(mode="json"),
                    sha256=record.sha256,
                    media_type=record.media_type,
                    size_bytes=record.size_bytes,
                    width=record.width,
                    height=record.height,
                ))

        # "object" is a reserved distinct category. Existing attachable objects
        # are currently represented by the prop library and are not duplicated.
        filtered = []
        for entry in entries:
            searchable = f"{entry.name} {entry.description} {entry.source_id}".casefold()
            if search and search not in searchable:
                continue
            entry_tags = {tag.casefold() for tag in entry.tags}
            if wanted_tags and not wanted_tags.issubset(entry_tags):
                continue
            filtered.append(entry)
        return sorted(filtered, key=lambda item: (item.kind, item.name.casefold(), item.asset_id))

    def get(self, asset_id: str) -> AssetCatalogEntry | None:
        """Resolve a namespaced catalogue ID without guessing across stores."""
        try:
            kind, source_id = asset_id.split(":", 1)
        except ValueError:
            return None
        if not source_id or kind not in {"scene", "character", "prop", "image"}:
            return None
        if kind == "character":
            stored = self.character_store.get(source_id)
            if stored is None:
                return None
            return next(
                (item for item in self.list(kinds={"character"}) if item.asset_id == asset_id),
                None,
            )
        if kind == "prop":
            stored = self.prop_store.get(source_id)
            if stored is None:
                return None
            return next(
                (item for item in self.list(kinds={"prop"}) if item.asset_id == asset_id),
                None,
            )
        if kind == "scene":
            stored = self.scene_store.get(source_id)
            if stored is None:
                return None
            return next(
                (item for item in self.list(kinds={"scene"}) if item.asset_id == asset_id),
                None,
            )
        return next(
            (item for item in self.list(kinds={"image"}) if item.asset_id == asset_id),
            None,
        )


class AssetSourcingMode(str):
    SAVED_ONLY = "saved_only"
    GENERATE_NEW = "generate_new"
    MIXED = "mixed"


class AssetSourcingPolicies(BaseModel):
    """Independent source policy for each reusable visual asset category."""

    model_config = ConfigDict(extra="forbid")

    scenes: typing.Literal["saved_only", "generate_new", "mixed"] = "mixed"
    characters: typing.Literal["saved_only", "generate_new", "mixed"] = "mixed"
    props: typing.Literal["saved_only", "generate_new", "mixed"] = "mixed"
    objects: typing.Literal["saved_only", "generate_new", "mixed"] = "mixed"
