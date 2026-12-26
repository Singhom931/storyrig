from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from storyrig.core.assets import AssetRecord
from storyrig.core.environment_directives import (
    Biome,
    TimeOfDay,
    Weather,
    infer_scene_environment,
)

_STOP_WORDS = {
    "a", "an", "and", "are", "at", "by", "for", "from", "in", "into",
    "is", "near", "of", "on", "or", "the", "to", "with", "their", "they",
    "this", "that", "quiet", "old", "new", "small", "large", "scene",
}
_SYNONYMS = {
    "forest": {"forest", "wood", "woods", "woodland", "jungle", "grove", "tree", "trees"},
    "castle": {"castle", "fortress", "citadel", "palace", "keep", "stone"},
    "desert": {"desert", "dune", "dunes", "sand", "oasis"},
    "water": {"water", "ocean", "sea", "beach", "river", "lake", "island"},
    "city": {"city", "town", "village", "street", "urban", "market"},
    "night": {"night", "moon", "dark", "cave", "underground"},
}
_ROLE_TAGS = {"background", "environment", "landscape", "backdrop"}


class SceneAssetRequirements(BaseModel):
    """Structured, deterministic requirements for choosing a scene background."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    asset_role: Literal["background"] = "background"
    biome: Biome = "generic"
    time_of_day: TimeOfDay = "day"
    weather: Weather = "clear"
    match_terms: list[str] = Field(default_factory=list, max_length=64)
    preferred_tags: list[str] = Field(default_factory=list, max_length=16)


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 2 and token not in _STOP_WORDS
    }


def infer_scene_asset_requirements(scene: object) -> SceneAssetRequirements:
    """Translate story/environment direction into bounded asset-library search hints."""
    text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose", "location_id")
    )
    directive = infer_scene_environment(scene)
    terms = _tokens(text)
    for group in _SYNONYMS.values():
        if terms.intersection(group):
            terms.update(group)

    if directive.biome in _SYNONYMS:
        terms.update(_SYNONYMS[directive.biome])
    elif directive.biome != "generic":
        terms.add(directive.biome)
    if directive.time_of_day != "day":
        terms.add(directive.time_of_day)
    if directive.weather != "clear":
        terms.add(directive.weather)

    preferred = [*sorted(_ROLE_TAGS)]
    if directive.biome != "generic":
        preferred.append(directive.biome)
    if directive.time_of_day != "day":
        preferred.append(directive.time_of_day)
    if directive.weather != "clear":
        preferred.append(directive.weather)
    return SceneAssetRequirements(
        biome=directive.biome,
        time_of_day=directive.time_of_day,
        weather=directive.weather,
        match_terms=sorted(terms)[:64],
        preferred_tags=preferred[:16],
    )


def select_scene_background_asset(
    scene: object, assets: Iterable[AssetRecord]
) -> AssetRecord | None:
    """Choose the strongest relevant landscape asset without guessing on weak matches."""
    requirements = infer_scene_asset_requirements(scene)
    match_terms = set(requirements.match_terms)
    if not match_terms:
        return None

    ranked: list[tuple[int, str, AssetRecord]] = []
    for asset in assets:
        tags = set(asset.tags)
        is_landscape = (
            asset.width >= asset.height * 1.2
            or bool(tags.intersection(_ROLE_TAGS))
        )
        if not is_landscape:
            continue
        name_terms = _tokens(asset.name)
        tag_terms = set().union(*(_tokens(tag) for tag in tags)) if tags else set()
        name_matches = match_terms.intersection(name_terms)
        tag_matches = match_terms.intersection(tag_terms)
        score = len(name_matches) * 3 + len(tag_matches) * 2

        if requirements.biome in tags:
            score += 5
        if requirements.time_of_day in tags and requirements.time_of_day != "day":
            score += 3
        if requirements.weather in tags and requirements.weather != "clear":
            score += 3
        if tags.intersection(_ROLE_TAGS):
            score += 2

        if score >= 3:
            ranked.append((score, asset.id, asset))
    if not ranked:
        return None
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return ranked[0][2]
