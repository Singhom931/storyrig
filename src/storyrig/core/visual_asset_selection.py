from __future__ import annotations

import re
from collections.abc import Iterable

from storyrig.core.assets import AssetRecord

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


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", value.casefold())
        if len(token) > 2 and token not in _STOP_WORDS
    }


def _scene_terms(scene: object) -> set[str]:
    text = " ".join(
        str(getattr(scene, field, "") or "")
        for field in ("title", "summary", "dramatic_purpose", "location_id")
    )
    terms = _tokens(text)
    for group in _SYNONYMS.values():
        if terms.intersection(group):
            terms.update(group)
    return terms


def select_scene_background_asset(
    scene: object, assets: Iterable[AssetRecord]
) -> AssetRecord | None:
    """Choose the strongest relevant landscape asset without guessing on weak matches."""
    scene_terms = _scene_terms(scene)
    if not scene_terms:
        return None

    ranked: list[tuple[int, str, AssetRecord]] = []
    for asset in assets:
        tags = set(asset.tags)
        is_landscape = (
            asset.width >= asset.height * 1.2
            or bool(tags.intersection({"background", "environment", "landscape", "backdrop"}))
        )
        if not is_landscape:
            continue
        name_terms = _tokens(asset.name)
        tag_terms = set().union(*(_tokens(tag) for tag in tags)) if tags else set()
        name_matches = scene_terms.intersection(name_terms)
        tag_matches = scene_terms.intersection(tag_terms)
        score = len(name_matches) * 3 + len(tag_matches) * 2
        if tags.intersection({"background", "environment", "landscape", "backdrop"}):
            score += 2
        if score >= 3:
            ranked.append((score, asset.id, asset))
    if not ranked:
        return None
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return ranked[0][2]
