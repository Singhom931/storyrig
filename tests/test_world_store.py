from __future__ import annotations

import pytest

from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftConflict, DirectorDraftStore
from storyrig.core.world import (
    WorldDefinition,
    WorldLocation,
    WorldRegion,
    WorldSceneDefinition,
)
from storyrig.core.world_store import WorldDefinitionStore


def _create_project(database):
    brief = StoryBrief(
        story_id="world-project",
        title="The Lantern Path",
        premise="A courier follows a trail of lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id=brief.story_id,
        title=brief.title,
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)


def _world():
    return WorldDefinition(
        id="world-project",
        name="The Lantern Forest",
        regions=[
            WorldRegion(id="north", name="Northern woods", location_ids=["forest"])
        ],
        locations=[
            WorldLocation(id="forest", name="Winter forest", region_id="north")
        ],
        scenes=[
            WorldSceneDefinition(
                scene_id="opening",
                location_id="forest",
                environment_description="Snow-covered pines and warm lantern light.",
            )
        ],
    )


def test_world_definition_store_versions_and_snapshots_canonical_world(tmp_path):
    database = tmp_path / "world.sqlite3"
    _create_project(database)
    store = WorldDefinitionStore(database)

    empty = store.get("world-project")
    assert empty == {
        "world_definition": None,
        "version": 0,
        "updated_at": None,
    }

    saved = store.save(
        "world-project", _world(), expected_version=0, actor="world-builder"
    )
    assert saved["version"] == 1
    assert saved["world_definition"]["scenes"][0]["scene_id"] == "opening"

    unchanged = store.save(
        "world-project", _world(), expected_version=1, actor="world-builder"
    )
    assert unchanged["version"] == 1
    assert len(store.revisions("world-project")) == 1

    with pytest.raises(DirectorDraftConflict, match="Stale world definition version"):
        store.save(
            "world-project", _world(), expected_version=0, actor="stale-world-builder"
        )


def test_world_definition_store_rejects_world_for_another_project(tmp_path):
    database = tmp_path / "world.sqlite3"
    _create_project(database)
    store = WorldDefinitionStore(database)

    with pytest.raises(ValueError, match="must match its story ID"):
        store.save(
            "another-project", _world(), expected_version=0, actor="world-builder"
        )
