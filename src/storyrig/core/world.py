from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from storyrig.core.models import CharacterDefinition


class WorldRegion(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    description: str = ""
    location_ids: list[str] = Field(default_factory=list)


class WorldLocation(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    region_id: str
    description: str = ""
    scene_id: str | None = None
    connected_location_ids: list[str] = Field(default_factory=list)


class InteriorDefinition(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    location_id: str
    scene_id: str | None = None


class NPCDefinition(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    character_id: str
    location_id: str
    quest_ids: list[str] = Field(default_factory=list)
    description: str = ""


class QuestDefinition(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=140)
    description: str = ""
    prerequisite_quest_ids: list[str] = Field(default_factory=list)
    giver_npc_id: str | None = None
    target_interactable_ids: list[str] = Field(default_factory=list)


class InteractableDefinition(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    kind: Literal["door", "chest", "lever", "portal", "custom"] = "custom"
    location_id: str
    target_location_id: str | None = None
    quest_id: str | None = None
    description: str = ""


class WorldSceneDefinition(BaseModel):
    """Canonical visual brief for one story scene in the production world."""

    model_config = ConfigDict(extra="forbid")

    scene_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    location_id: str
    environment_description: str = Field(default="", max_length=2000)
    architecture_description: str = Field(default="", max_length=1200)
    terrain_description: str = Field(default="", max_length=1200)
    lighting_description: str = Field(default="", max_length=1200)
    palette: list[str] = Field(default_factory=list, max_length=12)
    set_dressing: list[str] = Field(default_factory=list, max_length=40)
    required_interactable_ids: list[str] = Field(default_factory=list, max_length=40)


class WorldObjectPlacement(BaseModel):
    """A canonical scene-space placement for a world interactable."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    interactable_id: str
    scene_id: str
    x: float
    y: float
    z_index: int = 0
    purpose: str = Field(default="", max_length=500)


class WorldDefinition(BaseModel):
    """Serializable world graph with validated IDs and cross-collection references."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    starting_location_id: str | None = None
    characters: list[CharacterDefinition] = Field(default_factory=list)
    regions: list[WorldRegion] = Field(default_factory=list)
    locations: list[WorldLocation] = Field(default_factory=list)
    interiors: list[InteriorDefinition] = Field(default_factory=list)
    npcs: list[NPCDefinition] = Field(default_factory=list)
    quests: list[QuestDefinition] = Field(default_factory=list)
    interactables: list[InteractableDefinition] = Field(default_factory=list)
    scenes: list[WorldSceneDefinition] = Field(default_factory=list, max_length=40)
    object_placements: list[WorldObjectPlacement] = Field(default_factory=list, max_length=200)

    @model_validator(mode="after")
    def validate_graph(self) -> WorldDefinition:
        collections = {
            "character": [item.id for item in self.characters],
            "region": [item.id for item in self.regions],
            "location": [item.id for item in self.locations],
            "interior": [item.id for item in self.interiors],
            "NPC": [item.id for item in self.npcs],
            "quest": [item.id for item in self.quests],
            "interactable": [item.id for item in self.interactables],
            "scene": [item.scene_id for item in self.scenes],
            "object placement": [item.id for item in self.object_placements],
        }
        for label, identifiers in collections.items():
            if len(identifiers) != len(set(identifiers)):
                raise ValueError(f"{label} IDs must be unique.")

        known = {label: set(values) for label, values in collections.items()}
        if self.starting_location_id and self.starting_location_id not in known["location"]:
            raise ValueError(f"Unknown starting location '{self.starting_location_id}'.")

        locations = {item.id: item for item in self.locations}
        regions = {item.id: item for item in self.regions}
        for region in self.regions:
            self._require_refs(region.location_ids, known["location"], "region location")
            if len(region.location_ids) != len(set(region.location_ids)):
                raise ValueError(f"Region '{region.id}' contains duplicate location IDs.")
            for location_id in region.location_ids:
                if locations[location_id].region_id != region.id:
                    raise ValueError(
                        f"Location '{location_id}' does not point back to region '{region.id}'."
                    )
        for location in self.locations:
            if location.region_id not in known["region"]:
                raise ValueError(
                    f"Location '{location.id}' references unknown region '{location.region_id}'."
                )
            if location.id not in regions[location.region_id].location_ids:
                raise ValueError(
                    f"Region '{location.region_id}' must list location '{location.id}'."
                )
            self._require_refs(
                location.connected_location_ids, known["location"], "connected location"
            )
            if location.id in location.connected_location_ids:
                raise ValueError(f"Location '{location.id}' cannot connect to itself.")

        for interior in self.interiors:
            self._require_ref(interior.location_id, known["location"], "interior location")
        for npc in self.npcs:
            self._require_ref(npc.character_id, known["character"], "NPC character")
            self._require_ref(npc.location_id, known["location"], "NPC location")
            self._require_refs(npc.quest_ids, known["quest"], "NPC quest")
        for quest in self.quests:
            self._require_refs(
                quest.prerequisite_quest_ids, known["quest"], "prerequisite quest"
            )
            if quest.id in quest.prerequisite_quest_ids:
                raise ValueError(f"Quest '{quest.id}' cannot depend on itself.")
            if quest.giver_npc_id:
                self._require_ref(quest.giver_npc_id, known["NPC"], "quest giver NPC")
            self._require_refs(
                quest.target_interactable_ids, known["interactable"], "quest target interactable"
            )
        scenes = {item.scene_id: item for item in self.scenes}
        for scene in self.scenes:
            self._require_ref(scene.location_id, known["location"], "scene location")
            self._require_refs(
                scene.required_interactable_ids,
                known["interactable"],
                "scene required interactable",
            )
            if len(scene.required_interactable_ids) != len(
                set(scene.required_interactable_ids)
            ):
                raise ValueError(
                    f"Scene '{scene.scene_id}' contains duplicate required interactables."
                )
            for interactable_id in scene.required_interactable_ids:
                if next(
                    item for item in self.interactables if item.id == interactable_id
                ).location_id != scene.location_id:
                    raise ValueError(
                        f"Scene '{scene.scene_id}' requires interactable '{interactable_id}' "
                        "from a different location."
                    )
        for placement in self.object_placements:
            self._require_ref(
                placement.interactable_id, known["interactable"], "placement interactable"
            )
            self._require_ref(placement.scene_id, known["scene"], "placement scene")
            interactable = next(
                item for item in self.interactables if item.id == placement.interactable_id
            )
            if interactable.location_id != scenes[placement.scene_id].location_id:
                raise ValueError(
                    f"Placement '{placement.id}' puts interactable '{placement.interactable_id}' "
                    "in a scene at a different location."
                )

        for scene in self.scenes:
            placed_interactables = {
                placement.interactable_id
                for placement in self.object_placements
                if placement.scene_id == scene.scene_id
            }
            missing_placements = sorted(
                set(scene.required_interactable_ids) - placed_interactables
            )
            if missing_placements:
                raise ValueError(
                    f"Scene '{scene.scene_id}' is missing placements for required "
                    "interactables: " + ", ".join(missing_placements)
                )

        for interactable in self.interactables:
            self._require_ref(interactable.location_id, known["location"], "interactable location")
            if interactable.target_location_id:
                self._require_ref(
                    interactable.target_location_id,
                    known["location"],
                    "interactable target location",
                )
            if interactable.quest_id:
                self._require_ref(interactable.quest_id, known["quest"], "interactable quest")

        self._validate_quest_cycles()
        return self

    @staticmethod
    def _require_ref(identifier: str, known: set[str], label: str) -> None:
        if identifier not in known:
            raise ValueError(f"Unknown {label} reference '{identifier}'.")

    @classmethod
    def _require_refs(cls, identifiers: list[str], known: set[str], label: str) -> None:
        for identifier in identifiers:
            cls._require_ref(identifier, known, label)

    def _validate_quest_cycles(self) -> None:
        dependencies = {
            quest.id: quest.prerequisite_quest_ids for quest in self.quests
        }
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(quest_id: str) -> None:
            if quest_id in visiting:
                raise ValueError(f"Quest prerequisite cycle detected at '{quest_id}'.")
            if quest_id in visited:
                return
            visiting.add(quest_id)
            for dependency in dependencies[quest_id]:
                visit(dependency)
            visiting.remove(quest_id)
            visited.add(quest_id)

        for quest_id in dependencies:
            visit(quest_id)
