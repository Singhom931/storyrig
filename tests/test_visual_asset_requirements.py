from types import SimpleNamespace

from storyrig.core.assets import AssetLicense, AssetProvenance, AssetRecord
from storyrig.core.visual_asset_selection import (
    SceneAssetRequirements,
    infer_scene_asset_requirements,
    select_scene_background_asset,
)


def _asset(asset_id: str, name: str, tags: list[str]) -> AssetRecord:
    return AssetRecord(
        id=asset_id,
        name=name,
        filename=f"{asset_id}.png",
        media_type="image/png",
        sha256="a" * 64,
        size_bytes=1024,
        width=1600,
        height=900,
        thumbnail_path=f"{asset_id}/thumbnail.webp",
        original_path=f"{asset_id}/original.png",
        tags=tags,
        provenance=AssetProvenance(source_kind="user_upload", creator="test"),
        license=AssetLicense(license_name="CC0-1.0"),
    )


def test_scene_asset_requirements_include_environment_and_story_terms():
    scene = SimpleNamespace(
        title="Storm over the forest at night",
        summary="Lightning flashes above an ancient woodland.",
        dramatic_purpose="Create danger.",
        location_id="old_woods",
    )

    requirements = infer_scene_asset_requirements(scene)

    assert isinstance(requirements, SceneAssetRequirements)
    assert requirements.asset_role == "background"
    assert requirements.biome == "forest"
    assert requirements.time_of_day == "night"
    assert requirements.weather == "storm"
    assert {"forest", "woodland", "night", "storm"}.issubset(
        set(requirements.match_terms)
    )
    assert {"background", "environment", "landscape", "forest", "night", "storm"}.issubset(
        set(requirements.preferred_tags)
    )


def test_asset_selector_prefers_matching_environment_metadata():
    scene = SimpleNamespace(
        title="Storm over the forest at night",
        summary="Rain and lightning flash through the trees.",
        dramatic_purpose="Create danger.",
        location_id="old_woods",
    )
    generic = _asset("a-generic", "Forest background", ["background", "forest"])
    contextual = _asset(
        "z-contextual",
        "Woodland environment",
        ["background", "landscape", "forest", "night", "storm"],
    )

    assert select_scene_background_asset(scene, [generic, contextual]) == contextual


def test_asset_selector_keeps_safe_fallback_when_no_relevant_match_exists():
    scene = SimpleNamespace(
        title="A conversation",
        summary="Two friends talk.",
        dramatic_purpose="Build trust.",
        location_id="inn",
    )
    unrelated = _asset("desert", "Desert dunes", ["background", "desert"])

    assert select_scene_background_asset(scene, [unrelated]) is None
