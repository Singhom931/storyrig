from __future__ import annotations

import json

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.scene_compositions import SceneCompositionStore


class FakeDirectorProvider:
    def generate_structured(
        self, *, system_prompt, user_prompt, output_schema, schema_name
    ):
        if schema_name.startswith("storyrig_") and schema_name.endswith("_asset"):
            from storyrig.core.models import CharacterDefinition
            from storyrig.core.props import PropDefinition
            from storyrig.core.scene_library import SceneTemplateDefinition
            from storyrig.render.scene_svg import ScenePreviewRequest

            fields = {
                line.split(":", 1)[0].strip(): line.split(":", 1)[1].strip()
                for line in user_prompt.splitlines()
                if ":" in line
            }
            stable_id = fields["stable id"]
            name = fields["name"]
            kind = schema_name.removeprefix("storyrig_").removesuffix("_asset")
            if kind == "character":
                return CharacterDefinition(
                    id=stable_id, name=name, hair_style="curly", clothing_style="coat"
                ).model_dump(mode="json")
            if kind == "scene":
                return SceneTemplateDefinition(
                    id=stable_id,
                    name=name,
                    scene=ScenePreviewRequest(id=stable_id, title=name),
                ).model_dump(mode="json")
            if kind in {"prop", "object"}:
                return PropDefinition(
                    id=stable_id, name=name, material="metal"
                ).model_dump(mode="json")
        if schema_name == "storyrig_world_definition":
            from storyrig.core.models import CharacterDefinition
            from storyrig.core.world import (
                WorldDefinition,
                WorldLocation,
                WorldRegion,
                WorldSceneDefinition,
            )

            brief_json = user_prompt.split("Story brief:\\n", 1)[1].split(
                "\\n\\nStory draft:", 1
            )[0]
            draft_json = user_prompt.split("Story draft:\\n", 1)[1].split(
                "\\n\\nReturn", 1
            )[0]
            brief = json.loads(brief_json)
            draft = json.loads(draft_json)
            location_ids = brief["location_ids"]
            region_id = "story-region"
            return WorldDefinition(
                id=brief["story_id"],
                name=brief["title"],
                characters=[
                    CharacterDefinition(id=item, name=item.title())
                    for item in brief["cast_ids"]
                ],
                regions=[WorldRegion(
                    id=region_id,
                    name="Story Region",
                    location_ids=location_ids,
                )],
                locations=[
                    WorldLocation(
                        id=location_id,
                        name=location_id.replace("_", " ").title(),
                        region_id=region_id,
                    )
                    for location_id in location_ids
                ],
                scenes=[
                    WorldSceneDefinition(
                        scene_id=scene["scene_id"],
                        location_id=scene.get("location_id") or location_ids[0],
                        environment_description=scene["summary"],
                    )
                    for scene in draft["scenes"]
                ],
            ).model_dump(mode="json")
        if schema_name == "director_production_plan":
            prompt = json.loads(user_prompt)["creative_prompt"]
            return {
                "title": "The Lantern Fox",
                "source_prompt": prompt,
                "asset_policies": {
                    "scenes": "mixed",
                    "characters": "mixed",
                    "props": "mixed",
                    "objects": "mixed",
                },
                "tasks": [
                    {
                        "id": "story",
                        "kind": "story.generate",
                        "input": {
                            "prompt": prompt,
                            "story_id": "lantern-fox",
                            "scene_ids": ["opening"],
                        },
                    },
                    {
                        "id": "world",
                        "kind": "world.build",
                        "input": {
                            "story_id": {
                                "$task_output": {
                                    "task_id": "story",
                                    "path": "story_id",
                                }
                            }
                        },
                        "dependencies": ["story"],
                    },
                    {
                        "id": "scenes",
                        "kind": "scene.compose",
                        "input": {
                            "story_id": {
                                "$task_output": {
                                    "task_id": "story",
                                    "path": "story_id",
                                }
                            }
                        },
                        "dependencies": ["story", "world"],
                    },
                ],
            }
        story_id = next(
            line.split(":", 1)[1].strip()
            for line in user_prompt.splitlines()
            if line.startswith("story_id:")
        )
        return {
            "story_id": story_id,
            "title": "The Lantern Fox",
            "premise": "A fox follows lanterns through a snowy forest.",
            "genre": "fantasy",
            "tone": "hopeful",
            "target_duration_seconds": 8,
            "desired_scene_count": 1,
            "cast_ids": ["fox"],
            "location_ids": ["forest"],
        }

    def generate(self, brief: StoryBrief, *, output_schema):
        return StoryDraft(
            story_id=brief.story_id,
            title=brief.title,
            scenes=[
                DirectorSceneDraft(
                    scene_id="opening",
                    title="The lantern path",
                    summary="A fox discovers lanterns in a snowy forest.",
                    dramatic_purpose="Introduce the fox and its goal.",
                    duration_seconds=8,
                    character_ids=["fox"],
                    location_id="forest",
                )
            ],
        )


def test_autonomous_production_endpoint_runs_story_and_scene_specialists(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/production/director",
            json={
                "prompt": "A fox follows a trail of lanterns through a snowy forest.",
                "workflow_id": "lantern-fox-run",
            },
        )

        assert response.status_code == 201
        payload = response.json()
        assert payload["title"] == "The Lantern Fox"
        assert payload["status"] == "completed"
        assert payload["progress"]["succeeded"] == 3
        assert [task["status"] for task in payload["tasks"]] == [
            "succeeded",
            "succeeded",
            "succeeded",
        ]

        status = client.get("/api/v1/production/director/lantern-fox-run")
        assert status.status_code == 200
        assert status.json()["status"] == "completed"

    project = DirectorDraftStore(database).get("lantern-fox")
    assert project.status == "pending_approval"
    assert project.draft["title"] == "The Lantern Fox"
    composition = SceneCompositionStore(database).get("lantern-fox")
    assert composition["version"] == 1
    assert list(composition["scene_requests"]) == ["opening"]


def test_autonomous_production_status_returns_404_for_unknown_workflow(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/production/director/missing-workflow")

    assert response.status_code == 404



def test_autonomous_production_passes_saved_asset_policies_into_scene_composition(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime
    from storyrig.core.character_library import CharacterLibraryStore
    from storyrig.core.models import CharacterDefinition
    from storyrig.core.scene_library import SceneTemplateDefinition, SceneTemplateLibraryStore
    from storyrig.render.scene_svg import ScenePreviewRequest

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )
    CharacterLibraryStore(database).save(
        CharacterDefinition(id="fox", name="Fox", hair_style="long", clothing_style="robe")
    )
    SceneTemplateLibraryStore(database).save(
        SceneTemplateDefinition(
            id="opening",
            name="The lantern path",
            description="A snowy forest path lit by lanterns.",
            scene=ScenePreviewRequest(
                id="opening",
                title="Saved lantern forest",
                width=1600,
                height=900,
                background_color="#102030",
                ground_y=588,
                camera_x=135,
                camera_y=475,
                camera_zoom=1.15,
                camera_mode="manual",
                camera_padding=0.1,
                camera_min_zoom=0.2,
                camera_max_zoom=1.6,
            ),
        )
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/production/director",
            json={
                "prompt": "A fox follows a trail of lanterns through a snowy forest.",
                "workflow_id": "saved-lantern-fox",
                "asset_policies": {
                    "scenes": "saved_only",
                    "characters": "saved_only",
                    "props": "mixed",
                    "objects": "mixed",
                },
            },
        )

    assert response.status_code == 201
    payload = response.json()
    scene_task = next(task for task in payload["tasks"] if task["kind"] == "scene.compose")
    assert scene_task["status"] == "succeeded"
    resolved = {item["asset_id"] for item in scene_task["output"]["asset_resolution"]}
    assert {"scene:opening", "character:fox"} <= resolved
    composition = SceneCompositionStore(database).get("lantern-fox")
    scene = composition["scene_requests"]["opening"]
    assert scene["background_color"] == "#102030"
    assert scene["ground_y"] == 588
    assert scene["width"] == 1600
    assert scene["height"] == 900
    assert scene["camera_x"] == 135
    assert scene["camera_y"] == 475
    assert scene["camera_zoom"] == 1.15
    assert scene["camera_mode"] == "manual"
    assert scene["camera_padding"] == 0.1
    assert scene["camera_min_zoom"] == 0.2
    assert scene["camera_max_zoom"] == 1.6
    assert scene["characters"][0]["definition"]["hair_style"] == "long"


def test_autonomous_production_resolves_scene_scoped_prop_before_composition(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime
    from storyrig.core.prop_library import PropLibraryStore
    from storyrig.core.props import PropDefinition

    class SceneAssetProvider(FakeDirectorProvider):
        def generate_structured(
            self, *, system_prompt, user_prompt, output_schema, schema_name
        ):
            if schema_name == "director_production_plan":
                prompt = json.loads(user_prompt)["creative_prompt"]
                return {
                    "title": "The Lantern Fox",
                    "source_prompt": prompt,
                    "asset_policies": {
                        "scenes": "mixed",
                        "characters": "mixed",
                        "props": "saved_only",
                        "objects": "mixed",
                    },
                    "tasks": [
                        {
                            "id": "story",
                            "kind": "story.generate",
                            "input": {
                                "prompt": prompt,
                                "story_id": "lantern-fox-assets",
                                "scene_ids": ["opening"],
                            },
                        },
                        {
                            "id": "world",
                            "kind": "world.build",
                            "input": {
                                "story_id": {
                                    "$task_output": {
                                        "task_id": "story",
                                        "path": "story_id",
                                    }
                                }
                            },
                            "dependencies": ["story"],
                        },
                        {
                            "id": "lantern",
                            "kind": "asset.resolve",
                            "input": {
                                "kind": "prop",
                                "name": "Lantern",
                                "scene_id": "opening",
                            },
                            "dependencies": ["world"],
                        },
                        {
                            "id": "compose",
                            "kind": "scene.compose",
                            "input": {
                                "story_id": {
                                    "$task_output": {
                                        "task_id": "story",
                                        "path": "story_id",
                                    }
                                }
                            },
                            "dependencies": ["story", "world", "lantern"],
                        },
                    ],
                }
            return super().generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=output_schema,
                schema_name=schema_name,
            )

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: SceneAssetProvider(),
    )
    PropLibraryStore(database).save(
        PropDefinition(
            id="lantern",
            name="Lantern",
            width=30,
            height=48,
            color="#E9B44C",
            material="metal",
        )
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/production/director",
            json={
                "prompt": "A fox discovers a lantern in a snowy forest.",
                "workflow_id": "scene-scoped-lantern",
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "completed"
    scene_task = next(task for task in payload["tasks"] if task["id"] == "compose")
    assert scene_task["status"] == "succeeded"
    assert scene_task["output"]["scene_ids"] == ["opening"]
    composition = SceneCompositionStore(database).get("lantern-fox-assets")
    scene = composition["scene_requests"]["opening"]
    assert [item["definition"]["id"] for item in scene["loose_props"]] == ["lantern"]
    assert scene["loose_props"][0]["definition"]["color"] == "#E9B44C"



def test_autonomous_production_generates_and_persists_scene_scoped_prop(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime
    from storyrig.core.prop_library import PropLibraryStore

    class GeneratedAssetProvider(FakeDirectorProvider):
        def generate_structured(
            self, *, system_prompt, user_prompt, output_schema, schema_name
        ):
            if schema_name == "director_production_plan":
                prompt = json.loads(user_prompt)["creative_prompt"]
                return {
                    "title": "The Lantern Fox",
                    "source_prompt": prompt,
                    "asset_policies": {
                        "scenes": "mixed",
                        "characters": "mixed",
                        "props": "generate_new",
                        "objects": "mixed",
                    },
                    "tasks": [
                        {
                            "id": "story",
                            "kind": "story.generate",
                            "input": {
                                "prompt": prompt,
                                "story_id": "generated-lantern-fox",
                                "scene_ids": ["opening"],
                            },
                        },
                        {
                            "id": "world",
                            "kind": "world.build",
                            "input": {
                                "story_id": {
                                    "$task_output": {
                                        "task_id": "story",
                                        "path": "story_id",
                                    }
                                }
                            },
                            "dependencies": ["story"],
                        },
                        {
                            "id": "lantern",
                            "kind": "asset.resolve",
                            "input": {
                                "kind": "prop",
                                "name": "Moonlit Lantern",
                                "description": "A brass lantern with warm amber glass.",
                                "scene_id": "opening",
                            },
                            "dependencies": ["world"],
                        },
                        {
                            "id": "compose",
                            "kind": "scene.compose",
                            "input": {
                                "story_id": {
                                    "$task_output": {
                                        "task_id": "story",
                                        "path": "story_id",
                                    }
                                }
                            },
                            "dependencies": ["story", "world", "lantern"],
                        },
                    ],
                }
            if schema_name == "storyrig_prop_asset":
                return {
                    "id": next(
                        line.split(":", 1)[1].strip()
                        for line in user_prompt.splitlines()
                        if line.startswith("stable id:")
                    ),
                    "name": "Moonlit Lantern",
                    "width": 34,
                    "height": 52,
                    "color": "#D9A441",
                    "material": "metal",
                }
            return super().generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=output_schema,
                schema_name=schema_name,
            )

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: GeneratedAssetProvider(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/production/director",
            json={
                "prompt": "A fox discovers a moonlit lantern in a snowy forest.",
                "workflow_id": "generated-scene-lantern",
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "completed"
    asset_task = next(task for task in payload["tasks"] if task["id"] == "lantern")
    assert asset_task["status"] == "succeeded"
    assert asset_task["output"]["reused"] is False
    assert asset_task["output"]["version"] == 1
    assert asset_task["output"]["payload"]["material"] == "metal"

    generated_id = asset_task["output"]["asset_id"].removeprefix("prop:")
    stored = PropLibraryStore(database).get(generated_id)
    assert stored is not None
    assert stored.definition.name == "Moonlit Lantern"
    assert stored.definition.color == "#D9A441"

    composition = SceneCompositionStore(database).get("generated-lantern-fox")
    scene = composition["scene_requests"]["opening"]
    assert any(
        item["definition"]["id"] == generated_id
        for item in scene["loose_props"]
    )
