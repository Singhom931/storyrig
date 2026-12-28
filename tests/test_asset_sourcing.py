from __future__ import annotations

import pytest

from storyrig.core.asset_sourcing import (
    AssetGenerationUnavailable,
    AssetSourceRequest,
    AssetSourceResolver,
    SavedAssetNotFound,
)
from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.models import CharacterDefinition
from storyrig.core.prop_library import PropLibraryStore
from storyrig.core.props import PropDefinition
from storyrig.core.scene_library import SceneTemplateLibraryStore


def _resolver(tmp_path, *, generator=None):
    return AssetSourceResolver(
        character_store=CharacterLibraryStore(tmp_path / "assets.sqlite3"),
        prop_store=PropLibraryStore(tmp_path / "assets.sqlite3"),
        scene_store=SceneTemplateLibraryStore(tmp_path / "assets.sqlite3"),
        generator=generator,
    )


def test_saved_only_reuses_exact_stable_id_without_calling_generator(tmp_path):
    resolver = _resolver(
        tmp_path,
        generator=lambda *_args: pytest.fail("saved_only must not generate"),
    )
    resolver.character_store.save(
        CharacterDefinition(id="hero", name="Mira", hair_style="long")
    )

    result = resolver.resolve(
        AssetSourceRequest(
            kind="character",
            policy="saved_only",
            name="Mira",
            stable_id="hero",
        )
    )

    assert result.asset_id == "character:hero"
    assert result.version == 1
    assert result.reused is True


def test_saved_only_fails_when_no_relevant_asset_exists(tmp_path):
    resolver = _resolver(tmp_path)

    with pytest.raises(SavedAssetNotFound):
        resolver.resolve(
            {
                "kind": "prop",
                "policy": "saved_only",
                "name": "ancient glass compass",
                "stable_id": "compass",
            }
        )


def test_mixed_reuses_relevant_saved_asset(tmp_path):
    resolver = _resolver(tmp_path)
    resolver.prop_store.save(
        PropDefinition(id="lantern", name="Glass Lantern", material="glass")
    )

    result = resolver.resolve(
        {
            "kind": "prop",
            "policy": "mixed",
            "name": "Glass Lantern",
            "description": "a glass lantern",
            "stable_id": "lantern-new",
        }
    )

    assert result.asset_id == "prop:lantern"
    assert result.reused is True


def test_generate_new_never_reuses_existing_matching_asset(tmp_path):
    generated_ids = []

    def generator(kind, stable_id, name, _description, _tags):
        generated_ids.append(stable_id)
        assert kind == "prop"
        return PropDefinition(id=stable_id, name=name, material="metal")

    resolver = _resolver(tmp_path, generator=generator)
    resolver.prop_store.save(
        PropDefinition(id="existing", name="Iron Key", material="metal")
    )

    result = resolver.resolve(
        {
            "kind": "prop",
            "policy": "generate_new",
            "name": "Iron Key",
            "stable_id": "new-iron-key",
        }
    )

    assert result.asset_id == "prop:new-iron-key"
    assert result.reused is False
    assert generated_ids == ["new-iron-key"]


def test_mixed_generates_and_persists_when_no_match_exists(tmp_path):
    def generator(kind, stable_id, name, _description, _tags):
        assert kind == "character"
        return CharacterDefinition(id=stable_id, name=name, hair_style="curly")

    resolver = _resolver(tmp_path, generator=generator)
    result = resolver.resolve(
        {
            "kind": "character",
            "policy": "mixed",
            "name": "Tavi",
            "description": "a curious curly-haired mechanic",
            "stable_id": "tavi",
        }
    )

    assert result.asset_id == "character:tavi"
    assert result.version == 1
    assert result.reused is False
    assert resolver.character_store.get("tavi") is not None


def test_generation_without_planner_id_uses_deterministic_retry_safe_id(tmp_path):
    generated_ids = []

    def generator(kind, stable_id, name, description, _tags):
        generated_ids.append(stable_id)
        assert kind == "prop"
        return PropDefinition(id=stable_id, name=name, material="metal")

    resolver = _resolver(tmp_path, generator=generator)
    request = {
        "kind": "prop",
        "policy": "generate_new",
        "name": "Moonlit Compass",
        "description": "A brass compass with a blue glass face.",
    }

    first = resolver.resolve(request)
    retry = resolver.resolve(request)
    changed_design = resolver.resolve(
        {**request, "description": "A silver compass with a red glass face."}
    )

    assert first.asset_id.startswith("prop:generated-")
    assert first.asset_id == retry.asset_id
    assert first.reused is False
    assert retry.reused is True
    assert changed_design.asset_id != first.asset_id
    assert generated_ids == [
        first.asset_id.removeprefix("prop:"),
        changed_design.asset_id.removeprefix("prop:"),
    ]


def test_mixed_generates_with_deterministic_id_when_no_saved_match_exists(tmp_path):
    calls = []

    def generator(kind, stable_id, name, _description, _tags):
        calls.append(stable_id)
        assert kind == "character"
        return CharacterDefinition(id=stable_id, name=name, hair_style="curly")

    resolver = _resolver(tmp_path, generator=generator)
    request = {
        "kind": "character",
        "policy": "mixed",
        "name": "Tavi",
        "description": "A curious curly-haired mechanic.",
    }

    first = resolver.resolve(request)
    retry = resolver.resolve(request)

    assert first.asset_id.startswith("character:generated-")
    assert first.asset_id == retry.asset_id
    assert first.reused is False
    assert retry.reused is True
    assert calls == [first.asset_id.removeprefix("character:")]


def test_generation_policy_requires_a_configured_generator(tmp_path):
    resolver = _resolver(tmp_path)

    with pytest.raises(AssetGenerationUnavailable):
        resolver.resolve(
            {
                "kind": "scene",
                "policy": "generate_new",
                "name": "Moonlit rooftop",
                "stable_id": "moonlit-rooftop",
            }
        )


def test_object_assets_are_stored_as_props_without_duplicate_library(tmp_path):
    resolver = _resolver(
        tmp_path,
        generator=lambda _kind, stable_id, name, *_: PropDefinition(
            id=stable_id, name=name
        ),
    )

    result = resolver.resolve(
        {
            "kind": "object",
            "policy": "generate_new",
            "name": "Stone pillar",
            "stable_id": "stone-pillar",
        }
    )

    assert result.kind == "object"
    assert result.asset_id == "prop:stone-pillar"
    assert resolver.prop_store.get("stone-pillar") is not None



def test_generate_new_is_idempotent_when_retried_after_library_write(tmp_path):
    calls = []

    def generator(kind, stable_id, name, _description, _tags):
        calls.append(stable_id)
        return PropDefinition(id=stable_id, name=name, material="wood")

    resolver = _resolver(tmp_path, generator=generator)
    request = {
        "kind": "prop",
        "policy": "generate_new",
        "name": "Wooden Crate",
        "stable_id": "workflow-crate",
    }

    first = resolver.resolve(request)
    second = resolver.resolve(request)

    assert first.asset_id == second.asset_id == "prop:workflow-crate"
    assert first.version == second.version == 1
    assert first.reused is False
    assert second.reused is True
    assert calls == ["workflow-crate"]



def test_long_story_description_does_not_dilute_an_exact_asset_name_match(tmp_path):
    resolver = _resolver(tmp_path)
    resolver.prop_store.save(
        PropDefinition(id="market-lantern", name="Market Lantern", material="glass")
    )
    description = (
        "A warm practical light used throughout the market at dusk. "
        "It hangs beside stalls, illuminates nearby faces, and contributes "
        "to the recurring visual identity of this location. "
    ) * 4

    result = resolver.resolve(
        {
            "kind": "prop",
            "policy": "saved_only",
            "name": "Market Lantern",
            "description": description,
        }
    )

    assert result.asset_id == "prop:market-lantern"
    assert result.reused is True


def test_asset_match_uses_context_to_rank_candidates_after_name_match(tmp_path):
    resolver = _resolver(tmp_path)
    resolver.prop_store.save(
        PropDefinition(id="wooden-lantern", name="Market Lantern", material="wood")
    )
    resolver.prop_store.save(
        PropDefinition(id="glass-lantern", name="Market Lantern", material="glass")
    )

    result = resolver.resolve(
        {
            "kind": "prop",
            "policy": "saved_only",
            "name": "Market Lantern",
            "description": "A glass lantern hanging above the market stalls.",
        }
    )

    assert result.asset_id == "prop:glass-lantern"
    assert result.reused is True
