from __future__ import annotations

from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.scene_composer import compose_story_scenes
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.render.scene_svg import ScenePreviewRequest


def _create_project(database):
    brief = StoryBrief(
        story_id="auto-compose",
        title="The Forest Gate",
        premise="Two travelers cross a forest and reach an old stone castle.",
        genre="fantasy",
        tone="hopeful",
        target_duration_seconds=12,
        desired_scene_count=2,
        cast_ids=["hero", "guide"],
        location_ids=["forest", "castle"],
    )
    draft = StoryDraft(
        story_id="auto-compose",
        title="The Forest Gate",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Forest path",
                summary="The travelers enter a quiet forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=6,
                character_ids=["hero", "guide"],
                location_id="forest",
            ),
            DirectorSceneDraft(
                scene_id="arrival",
                title="Castle arrival",
                summary="The travelers arrive at a stone castle.",
                dramatic_purpose="Reveal the destination.",
                duration_seconds=6,
                character_ids=["hero"],
                location_id="castle",
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")


def test_auto_compose_creates_all_scene_layouts_and_preserves_manual_work(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _create_project(database)

    manual = ScenePreviewRequest(
        id="opening",
        title="Hand-authored forest layout",
        width=640,
        height=360,
    ).model_dump(mode="json")
    SceneCompositionStore(database).save(
        "auto-compose",
        {"opening": manual},
        expected_version=0,
        actor="manual-editor",
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={
                "expected_version": 1,
                "updated_by": "autonomous-composer",
                "overwrite_existing": False,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["version"] == 2
    assert payload["generated_scene_ids"] == ["arrival"]
    assert payload["preserved_scene_ids"] == ["opening"]
    assert payload["complete"] is True
    assert payload["scene_requests"]["opening"]["title"] == "Hand-authored forest layout"

    forest = ScenePreviewRequest.model_validate(payload["scene_requests"]["opening"])
    castle = ScenePreviewRequest.model_validate(payload["scene_requests"]["arrival"])
    assert len(forest.characters) == 0
    assert castle.background_color != forest.background_color
    assert castle.characters[0].definition.id == "hero"
    assert castle.characters[0].rig.character_id == "hero"
    assert castle.environment_layers[0].id == "auto-distant"


def test_auto_compose_is_idempotent_and_checks_optimistic_version(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _create_project(database)

    with TestClient(app) as client:
        first = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={"expected_version": 0, "updated_by": "composer"},
        )
        assert first.status_code == 200
        assert first.json()["version"] == 1

        repeated = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={"expected_version": 1, "updated_by": "composer"},
        )
        assert repeated.status_code == 200
        assert repeated.json()["version"] == 1
        assert repeated.json()["generated_scene_ids"] == []
        assert len(repeated.json()["preserved_scene_ids"]) == 2

        stale = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={"expected_version": 0, "updated_by": "stale-tab"},
        )
        assert stale.status_code == 409


def test_auto_compose_remains_available_after_human_approval(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _create_project(database)
    DirectorDraftStore(database).approve(
        "auto-compose", expected_version=1, approved_by="reviewer"
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={"expected_version": 0, "updated_by": "composer"},
        )

    assert response.status_code == 200
    assert response.json()["version"] == 1
    assert response.json()["generated_scene_ids"]


def test_studio_exposes_autonomous_scene_composition_control():
    from storyrig.studio import studio_page

    html = studio_page().body.decode()
    assert 'id="sceneAutoCompose"' in html
    assert 'id="sceneAssetPolicy"' in html
    assert 'id="characterAssetPolicy"' in html
    policy_payload = (
        "asset_policies:{scenes:$('sceneAssetPolicy').value,"
        "characters:$('characterAssetPolicy').value}"
    )
    assert policy_payload in html
    assert "async function autoComposeProjectScenes()" in html
    assert "/scenes/auto-compose" in html



def test_auto_composition_keeps_character_appearance_stable_across_scene_order():
    draft = StoryDraft(
        story_id="stable-cast",
        title="The Changing Formation",
        scenes=[
            DirectorSceneDraft(
                scene_id="first",
                title="First scene",
                summary="The hero and guide enter together.",
                dramatic_purpose="Introduce both characters.",
                duration_seconds=6,
                character_ids=["hero", "guide"],
            ),
            DirectorSceneDraft(
                scene_id="second",
                title="Second scene",
                summary="The guide moves ahead of the hero.",
                dramatic_purpose="Change the staging without changing identities.",
                duration_seconds=6,
                character_ids=["guide", "hero"],
            ),
        ],
    )

    compositions = compose_story_scenes(draft)
    appearances = {
        scene_id: {
            character.definition.id: character.definition.model_dump()
            for character in composition.characters
        }
        for scene_id, composition in compositions.items()
    }

    assert appearances["first"]["hero"] == appearances["second"]["hero"]
    assert appearances["first"]["guide"] == appearances["second"]["guide"]
    assert appearances["first"]["hero"]["skin_color"] != appearances["first"]["guide"]["skin_color"]


def test_auto_composition_respects_director_starting_positions_and_facings():
    draft = StoryDraft(
        story_id="authored-blocking",
        title="The Meeting",
        scenes=[
            DirectorSceneDraft(
                scene_id="meeting",
                title="The meeting",
                summary="The hero approaches the guide.",
                dramatic_purpose="Stage the character interaction.",
                duration_seconds=8,
                character_ids=["hero", "guide"],
                starting_positions={
                    "hero": {"x": 220, "y": 540},
                    "guide": {"x": 980, "y": 500},
                },
                starting_facings={"hero": "left", "guide": "right"},
            )
        ],
    )

    composition = compose_story_scenes(draft)["meeting"]
    characters = {item.definition.id: item for item in composition.characters}

    assert characters["hero"].position.x == 220
    assert characters["hero"].position.y == 540
    assert characters["hero"].facing == "left"
    assert characters["guide"].position.x == 980
    assert characters["guide"].position.y == 500
    assert characters["guide"].facing == "right"


def test_auto_composition_uses_deterministic_fallback_for_unblocked_characters():
    draft = StoryDraft(
        story_id="default-blocking",
        title="The Arrival",
        scenes=[
            DirectorSceneDraft(
                scene_id="arrival",
                title="Arrival",
                summary="Two characters enter the scene.",
                dramatic_purpose="Introduce the cast.",
                duration_seconds=8,
                character_ids=["hero", "guide", "scout"],
                starting_positions={
                    "hero": {"x": 300, "y": 560},
                    "scout": {"x": 980, "y": 540},
                },
                starting_facings={"hero": "left"},
            )
        ],
    )

    composition = compose_story_scenes(draft)["arrival"]
    characters = {item.definition.id: item for item in composition.characters}

    assert characters["hero"].position.x == 300
    assert characters["hero"].facing == "left"
    assert characters["guide"].position.x == 640
    assert characters["guide"].position.y == 560
    assert characters["guide"].facing == "right"
    assert characters["scout"].position.x == 980
    assert characters["scout"].position.y == 540
    # Without an explicit facing, actors on opposite halves of the stage
    # default toward one another, including explicitly positioned actors.
    assert characters["scout"].facing == "left"



def test_auto_composition_reuses_saved_scene_template_and_character_design(tmp_path):
    from storyrig.core.character_library import CharacterLibraryStore
    from storyrig.core.models import CharacterDefinition
    from storyrig.core.prop_library import PropLibraryStore
    from storyrig.core.scene_library import SceneTemplateDefinition, SceneTemplateLibraryStore

    database = tmp_path / "library.sqlite3"
    characters = CharacterLibraryStore(database)
    props = PropLibraryStore(database)
    templates = SceneTemplateLibraryStore(database)
    saved_character = CharacterDefinition(
        id="hero",
        name="Hero",
        skin_color="#A86F52",
        hair_style="long",
        hair_color="#101820",
        clothing_style="robe",
        clothing_color="#7B3F91",
    )
    characters.save(saved_character)
    templates.save(
        SceneTemplateDefinition(
            id="opening",
            name="Forest path",
            description="Reusable forest path environment.",
            scene=ScenePreviewRequest(
                id="opening",
                title="Saved forest template",
                width=1280,
                height=720,
                background_color="#123456",
                ground_y=590,
                ground_color="#234567",
            ),
        )
    )
    draft = StoryDraft(
        story_id="library-reuse",
        title="The Forest Gate",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Forest path",
                summary="The travelers enter a quiet forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=6,
                character_ids=["hero"],
                location_id="forest",
            )
        ],
    )
    resolution = []
    compositions = compose_story_scenes(
        draft,
        character_store=characters,
        prop_store=props,
        scene_template_store=templates,
        asset_resolution=resolution,
    )

    scene = compositions["opening"]
    assert scene.background_color == "#123456"
    assert scene.ground_y == 590
    assert scene.ground_color == "#234567"
    assert scene.characters[0].definition.id == "hero"
    assert scene.characters[0].definition.skin_color == "#A86F52"
    assert scene.characters[0].definition.hair_style == "long"
    assert scene.characters[0].definition.clothing_color == "#7B3F91"
    assert characters.get("hero").definition == saved_character
    assert {item["asset_id"] for item in resolution} == {
        "scene:opening",
        "character:hero",
    }
    assert all(item["reused"] is True for item in resolution)



def test_explicitly_resolved_scene_asset_controls_composed_environment():
    from storyrig.core.scene_library import SceneTemplateDefinition
    from storyrig.render.scene_svg import EnvironmentLayer, EnvironmentShape

    draft = StoryDraft(
        story_id="resolved-scene-asset",
        title="The Stone Keep",
        scenes=[
            DirectorSceneDraft(
                scene_id="arrival",
                title="Castle arrival",
                summary="The hero reaches a towering stone keep.",
                dramatic_purpose="Reveal the destination.",
                duration_seconds=6,
                character_ids=["hero"],
                location_id="castle",
            )
        ],
    )
    template = SceneTemplateDefinition(
        id="generated_castle_environment",
        name="Towering stone keep",
        description="A distinct fortified castle environment.",
        scene=ScenePreviewRequest(
            id="generated_castle_environment",
            title="Towering stone keep",
            width=960,
            height=540,
            background_color="#17243B",
            ground_y=510,
            ground_color="#59616B",
            environment_layers=[
                EnvironmentLayer(
                    id="castle-walls",
                    z_index=2,
                    shapes=[
                        EnvironmentShape(
                            kind="rect",
                            x=180,
                            y=150,
                            width=600,
                            height=360,
                            fill="#77818D",
                        )
                    ],
                )
            ],
        ),
    )

    composition = compose_story_scenes(
        draft,
        resolved_scene_templates={"arrival": template},
    )["arrival"]

    assert composition.background_color == "#17243B"
    assert composition.width == 960
    assert composition.height == 540
    assert composition.ground_y == 510
    assert [layer.id for layer in composition.environment_layers] == ["castle-walls"]
    assert composition.id == "arrival"
    assert composition.title == "Castle arrival"
    assert [character.definition.id for character in composition.characters] == ["hero"]


def test_auto_compose_api_honors_saved_only_asset_policies(tmp_path, monkeypatch):
    from storyrig.core.character_library import CharacterLibraryStore
    from storyrig.core.models import CharacterDefinition
    from storyrig.core.scene_library import SceneTemplateDefinition, SceneTemplateLibraryStore

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    _create_project(database)

    characters = CharacterLibraryStore(database)
    characters.save(CharacterDefinition(id="hero", name="Hero", hair_style="long"))
    characters.save(CharacterDefinition(id="guide", name="Guide", clothing_style="robe"))
    templates = SceneTemplateLibraryStore(database)
    for scene_id, name in (("opening", "Forest path"), ("arrival", "Castle arrival")):
        templates.save(
            SceneTemplateDefinition(
                id=scene_id,
                name=name,
                description="Reusable environment template.",
                scene=ScenePreviewRequest(
                    id=scene_id,
                    title=name,
                    width=1280,
                    height=720,
                    background_color="#123456",
                ),
            )
        )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/auto-compose/scenes/auto-compose",
            json={
                "expected_version": 0,
                "updated_by": "strict-library-composer",
                "asset_policies": {
                    "scenes": "saved_only",
                    "characters": "saved_only",
                },
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert set(payload["generated_scene_ids"]) == {"opening", "arrival"}
    assert payload["scene_requests"]["opening"]["background_color"] == "#123456"
    assert payload["scene_requests"]["arrival"]["background_color"] == "#123456"
    reused_ids = {item["asset_id"] for item in payload["asset_resolution"]}
    assert {"scene:opening", "scene:arrival", "character:hero", "character:guide"} <= reused_ids
    assert all(item["reused"] is True for item in payload["asset_resolution"])


def test_auto_composition_places_saved_props_referenced_by_scene_actions(tmp_path):
    from storyrig.core.character_library import CharacterLibraryStore
    from storyrig.core.models import Vec2
    from storyrig.core.prop_library import PropLibraryStore
    from storyrig.core.props import PropDefinition
    from storyrig.core.scene_library import SceneTemplateLibraryStore

    database = tmp_path / "story-props.sqlite3"
    characters = CharacterLibraryStore(database)
    props = PropLibraryStore(database)
    templates = SceneTemplateLibraryStore(database)
    saved_lantern = PropDefinition(
        id="lantern",
        name="Glass Market Lantern",
        width=42,
        height=68,
        color="#D9A441",
        material="glass",
    )
    props.save(saved_lantern)
    draft = StoryDraft(
        story_id="market-scene",
        title="The Night Market",
        scenes=[
            DirectorSceneDraft(
                scene_id="market",
                title="Market at night",
                summary="The hero picks up a glowing lantern from a stall.",
                dramatic_purpose="Introduce the magical object.",
                duration_seconds=8,
                character_ids=["hero"],
                starting_positions={"hero": Vec2(x=420, y=560)},
                actions=[
                    {
                        "actor_id": "hero",
                        "motion": "walk",
                        "description": "Reach for the glass market lantern.",
                        "prop_id": "lantern",
                        "prop_action": "pickup",
                        "reach_target": Vec2(x=510, y=586),
                    }
                ],
            )
        ],
    )
    resolution = []

    compositions = compose_story_scenes(
        draft,
        character_store=characters,
        prop_store=props,
        scene_template_store=templates,
        asset_resolution=resolution,
    )

    scene = compositions["market"]
    assert len(scene.loose_props) == 1
    placed = scene.loose_props[0]
    assert placed.definition == saved_lantern
    assert placed.position == Vec2(x=510, y=586)
    assert placed.z_index == 5
    assert {
        item["asset_id"] for item in resolution
    } == {"prop:lantern"}


def test_auto_composition_requires_saved_story_props_under_saved_only_policy(tmp_path):
    import pytest

    from storyrig.core.character_library import CharacterLibraryStore
    from storyrig.core.prop_library import PropLibraryStore
    from storyrig.core.scene_library import SceneTemplateLibraryStore

    database = tmp_path / "strict-story-props.sqlite3"
    draft = StoryDraft(
        story_id="strict-prop-scene",
        title="The Missing Relic",
        scenes=[
            DirectorSceneDraft(
                scene_id="relic",
                title="The relic chamber",
                summary="The hero reaches for an ancient relic.",
                dramatic_purpose="Reveal the relic.",
                duration_seconds=6,
                character_ids=["hero"],
                actions=[
                    {
                        "actor_id": "hero",
                        "motion": "walk",
                        "prop_id": "ancient_relic",
                        "prop_action": "pickup",
                    }
                ],
            )
        ],
    )

    with pytest.raises(ValueError, match="No saved prop"):
        compose_story_scenes(
            draft,
            character_store=CharacterLibraryStore(database),
            prop_store=PropLibraryStore(database),
            scene_template_store=SceneTemplateLibraryStore(database),
            asset_policies={"props": "saved_only"},
        )


def test_auto_composition_splits_environment_into_parallax_depth_layers():
    draft = StoryDraft(
        story_id="layered-environment",
        title="The Market at Night",
        scenes=[
            DirectorSceneDraft(
                scene_id="market",
                title="The night market",
                summary="Lanterns glow between market stalls as rain falls.",
                dramatic_purpose="Establish the crowded market.",
                duration_seconds=6,
                character_ids=["hero"],
                location_id="market",
            )
        ],
    )

    scene = compose_story_scenes(draft)["market"]
    layers = {layer.id: layer for layer in scene.environment_layers}

    assert set(layers) == {"auto-distant", "auto-world", "auto-atmosphere", "auto-foreground"}
    assert layers["auto-distant"].z_index < layers["auto-world"].z_index
    assert layers["auto-world"].z_index < layers["auto-atmosphere"].z_index
    assert layers["auto-distant"].parallax_factor == 0.18
    assert layers["auto-world"].parallax_factor == 0.52
    assert layers["auto-atmosphere"].parallax_factor == 1
    assert layers["auto-atmosphere"].opacity == 1
    assert layers["auto-foreground"].z_index > layers["auto-world"].z_index
    assert layers["auto-foreground"].parallax_factor == 1.12


def test_auto_composition_omits_empty_world_or_atmosphere_layers():
    draft = StoryDraft(
        story_id="minimal-layered-environment",
        title="A quiet meeting",
        scenes=[
            DirectorSceneDraft(
                scene_id="meeting",
                title="A quiet meeting",
                summary="Two friends talk.",
                dramatic_purpose="A calm exchange.",
                duration_seconds=4,
                character_ids=["hero"],
            )
        ],
    )

    scene = compose_story_scenes(draft)["meeting"]
    assert [layer.id for layer in scene.environment_layers] == ["auto-distant"]


def test_charai_prop_held_at_scene_end_is_seeded_in_next_scene(tmp_path):
    from storyrig.core.charai_library import (
        CharAICharacterDefinition,
        CharAICharacterLibrary,
    )

    charai = CharAICharacterLibrary(tmp_path / "charai.sqlite3")
    charai.save(
        CharAICharacterDefinition(
            id="hero",
            name="Hero",
            kind="human",
            form="skin",
            base_character="kai",
        )
    )
    draft = StoryDraft(
        story_id="cross-scene-prop",
        title="The Carried Lantern",
        scenes=[
            DirectorSceneDraft(
                scene_id="pickup",
                title="The lantern",
                summary="The hero picks up a lantern.",
                dramatic_purpose="Acquire the lantern.",
                duration_seconds=5,
                character_ids=["hero"],
                actions=[
                    {
                        "actor_id": "hero",
                        "motion": "idle",
                        "prop_id": "lantern",
                        "prop_action": "pickup",
                    }
                ],
            ),
            DirectorSceneDraft(
                scene_id="continue",
                title="Carry onward",
                summary="The hero continues with the lantern.",
                dramatic_purpose="Preserve the carried object.",
                duration_seconds=5,
                character_ids=["hero"],
            ),
        ],
    )

    compositions = compose_story_scenes(draft, charai_store=charai)

    next_scene = compositions["continue"]
    assert [prop.id for prop in next_scene.charai_props] == ["StoryProp0"]
    assert any(
        action.action == "hold(prop=StoryProp0, quick=1)"
        and action.time_seconds == 0
        for action in next_scene.charai_characters[0].actions
    )


def test_charai_prop_continuity_tracks_handover_and_repositions_carried_prop(tmp_path):
    from storyrig.core.charai_library import (
        CharAICharacterDefinition,
        CharAICharacterLibrary,
    )

    charai = CharAICharacterLibrary(tmp_path / "charai-handover.sqlite3")
    for character_id in ("hero", "guide"):
        charai.save(
            CharAICharacterDefinition(
                id=character_id,
                name=character_id.title(),
                kind="human",
                form="skin",
                base_character="kai",
            )
        )
    draft = StoryDraft(
        story_id="cross-scene-handover",
        title="The Shared Lantern",
        scenes=[
            DirectorSceneDraft(
                scene_id="pickup",
                title="Pick up",
                summary="The hero picks up a lantern.",
                dramatic_purpose="Acquire the lantern.",
                duration_seconds=4,
                character_ids=["hero"],
                starting_positions={"hero": {"x": 300, "y": 560}},
                actions=[
                    {
                        "actor_id": "hero",
                        "motion": "idle",
                        "prop_id": "lantern",
                        "prop_action": "pickup",
                    }
                ],
            ),
            DirectorSceneDraft(
                scene_id="handover",
                title="Pass it on",
                summary="The hero hands the lantern to the guide.",
                dramatic_purpose="Transfer the lantern.",
                duration_seconds=4,
                character_ids=["hero", "guide"],
                starting_positions={
                    "hero": {"x": 300, "y": 560},
                    "guide": {"x": 900, "y": 560},
                },
                actions=[
                    {
                        "actor_id": "hero",
                        "motion": "idle",
                        "prop_id": "lantern",
                        "prop_action": "handover",
                        "target_actor_id": "guide",
                        "start_seconds": 1,
                    }
                ],
            ),
            DirectorSceneDraft(
                scene_id="carry",
                title="Continue onward",
                summary="The guide carries the lantern onward.",
                dramatic_purpose="Preserve the transferred object.",
                duration_seconds=4,
                character_ids=["guide"],
                starting_positions={"guide": {"x": 900, "y": 560}},
            ),
        ],
    )

    scenes = compose_story_scenes(draft, charai_store=charai)

    handover = scenes["handover"]
    assert [prop.id for prop in handover.charai_props] == ["StoryProp0"]
    hero_actions = handover.charai_characters[0].actions
    assert any(action.action == "give(with=Actor1, prop=StoryProp0)" for action in hero_actions)

    carried = scenes["carry"]
    assert [prop.id for prop in carried.charai_props] == ["StoryProp0"]
    assert carried.charai_props[0].x == 980
    guide_actions = carried.charai_characters[0].actions
    assert any(
        action.action == "hold(prop=StoryProp0, quick=1)" and action.time_seconds == 0
        for action in guide_actions
    )
