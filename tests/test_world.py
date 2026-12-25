import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.api.app import app
from storyrig.core.models import CharacterDefinition
from storyrig.core.world import (
    InteractableDefinition,
    InteriorDefinition,
    NPCDefinition,
    QuestDefinition,
    WorldDefinition,
    WorldLocation,
    WorldRegion,
)

client = TestClient(app)


def make_world(**overrides):
    values = {
        "id": "demo",
        "name": "Demo World",
        "starting_location_id": "village",
        "characters": [CharacterDefinition(id="hero", name="Hero")],
        "regions": [WorldRegion(id="north", name="North", location_ids=["village", "cave"])],
        "locations": [
            WorldLocation(id="village", name="Village", region_id="north",
                          connected_location_ids=["cave"]),
            WorldLocation(id="cave", name="Cave", region_id="north"),
        ],
        "interiors": [InteriorDefinition(id="inn", name="Inn", location_id="village")],
        "npcs": [NPCDefinition(id="elder", name="Elder", character_id="hero",
                               location_id="village", quest_ids=["find_key"])],
        "quests": [QuestDefinition(id="find_key", title="Find the key",
                                   giver_npc_id="elder", target_interactable_ids=["chest"])],
        "interactables": [
            InteractableDefinition(id="chest", name="Old Chest", kind="chest",
                                   location_id="cave", quest_id="find_key")
        ],
    }
    values.update(overrides)
    return WorldDefinition(**values)


def test_world_schema_accepts_consistent_cross_references():
    world = make_world()
    assert world.starting_location_id == "village"
    assert world.locations[0].connected_location_ids == ["cave"]


def test_world_rejects_duplicate_ids_within_collection():
    with pytest.raises(ValidationError, match="region IDs must be unique"):
        make_world(regions=[
            WorldRegion(id="north", name="North", location_ids=["village", "cave"]),
            WorldRegion(id="north", name="Duplicate"),
        ])


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"starting_location_id": "missing"}, "Unknown starting location"),
        ({"regions": [WorldRegion(id="north", name="North", location_ids=["ghost"])]},
         "Unknown region location reference"),
        (
            {"regions": [], "locations": [
                WorldLocation(id="village", name="Village", region_id="ghost")
            ]},
            "unknown region",
        ),
        ({"interiors": [InteriorDefinition(id="inn", name="Inn", location_id="ghost")]},
         "Unknown interior location"),
        ({"npcs": [NPCDefinition(id="elder", name="Elder", character_id="ghost",
                                 location_id="village")]}, "Unknown NPC character"),
        ({"quests": [QuestDefinition(id="find_key", title="Find key",
                                     prerequisite_quest_ids=["ghost"])]},
         "Unknown prerequisite quest"),
        ({"interactables": [InteractableDefinition(id="chest", name="Chest",
                                                   location_id="ghost")]},
         "Unknown interactable location"),
    ],
)
def test_world_rejects_missing_cross_references(changes, message):
    with pytest.raises(ValidationError, match=message):
        make_world(**changes)


def test_world_rejects_region_location_membership_mismatch():
    with pytest.raises(ValidationError, match="must list location"):
        make_world(regions=[WorldRegion(id="north", name="North")])


def test_world_rejects_quest_prerequisite_cycles():
    with pytest.raises(ValidationError, match="cycle detected"):
        make_world(quests=[
            QuestDefinition(id="first", title="First", prerequisite_quest_ids=["second"]),
            QuestDefinition(id="second", title="Second", prerequisite_quest_ids=["first"]),
        ], npcs=[], interactables=[])


def test_world_validation_api_returns_world_summary():
    response = client.post("/api/v1/worlds/validate", json={
        "id": "demo",
        "name": "Demo World",
        "starting_location_id": "village",
        "regions": [{"id": "north", "name": "North", "location_ids": ["village"]}],
        "locations": [{"id": "village", "name": "Village", "region_id": "north"}],
    })
    assert response.status_code == 200
    assert response.json() == {
        "valid": True,
        "world_id": "demo",
        "regions": 1,
        "locations": 1,
        "npcs": 0,
        "quests": 0,
        "interactables": 0,
    }


def test_world_validation_api_rejects_invalid_graph():
    response = client.post("/api/v1/worlds/validate", json={
        "id": "demo",
        "name": "Demo World",
        "starting_location_id": "missing",
    })
    assert response.status_code == 422
