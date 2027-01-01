from __future__ import annotations

import hashlib

# isort: skip_file

from storyrig.core.director import StoryDraft
from storyrig.core.asset_sourcing import (
    AssetGenerator,
    AssetGenerationUnavailable,
    AssetSourceRequest,
    AssetSourceResolver,
    SavedAssetNotFound,
)
from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.charai_library import CharAICharacterLibrary
from storyrig.core.prop_library import PropLibraryStore
from storyrig.core.props import PropDefinition
from storyrig.core.scene_library import SceneTemplateDefinition, SceneTemplateLibraryStore
from storyrig.core.environment_directives import infer_scene_environment
from storyrig.core.scene_set_dressing import story_foreground_shapes, story_landmark_shapes
from storyrig.core.models import CharacterDefinition, SceneAction, Vec2
from storyrig.core.rig import build_default_rig
from storyrig.render.charai_renderer import (
    CharAIActionKeyframe,
    CharAIRenderCharacter,
    CharAIRenderProp,
    CharAISpeechCue,
    CharAISpeechInterval,
    is_supported_charai_skin_action,
)
from storyrig.render.scene_svg import (
    CaptionCue,
    EnvironmentLayer,
    EnvironmentShape,
    ScenePreviewCharacter,
    ScenePreviewProp,
    ScenePreviewRequest,
)


_PALETTES = {
    "forest": ("#DCE9D2", "#526F45", "#8DAA70", "#F3D58B"),
    "desert": ("#F5E3BF", "#B98A4A", "#D9AD65", "#F8CA65"),
    "water": ("#C9E8F2", "#D5BD87", "#75AEB6", "#FFE5A1"),
    "night": ("#202B49", "#343C4C", "#465B78", "#E9E0B3"),
    "stone": ("#D8E2EC", "#65717D", "#A9B8C5", "#F3D58B"),
    "default": ("#DCE8F2", "#53616D", "#A4BDCE", "#F3D58B"),
}
_SKIN_COLORS = (
    "#E8B98A",
    "#C98F6B",
    "#F0C7A2",
    "#A86F52",
    "#D9A06F",
    "#B77B5D",
    "#E4B58A",
    "#8F604A",
)


def _character_skin_color(character_id: str) -> str:
    """Choose a stable palette entry so a character keeps its look across scenes."""
    digest = hashlib.sha256(character_id.encode("utf-8")).digest()
    palette_index = int.from_bytes(digest[:4], "big") % len(_SKIN_COLORS)
    return _SKIN_COLORS[palette_index]


def _charai_action_for_scene(
    scene,
    character_id: str,
    form: str,
    position_x: float,
    facing: str,
    scene_action=None,
) -> str | None:
    """Translate one director motion into a safe CharAI action."""
    action = scene_action or next(
        (item for item in scene.actions if item.actor_id == character_id),
        None,
    )
    if action is None:
        return None
    if action.charai_action is not None:
        return action.charai_action
    motion = str(action.motion)
    if motion in {"walk", "run", "sneak"}:
        target_x = (
            action.target.x
            if action.target is not None
            else position_x
        )
        target_x = max(0, min(7680, target_x))
        if form == "puppet":
            return f"trot(to={target_x:g})"
        travel_action = "walk" if motion == "sneak" else motion
        return f"{travel_action}(to={target_x:g})"
    if form == "puppet":
        return {
            "idle": "stand()",
            "jump": "jump()",
        }.get(motion)
    skin_actions = {
        "idle": "stand()", "jump": "jump()", "wave": "hi()",
        "punch": "swing()", "kick": "swing()", "recoil": "backaway()",
        "fall": "tripfall()",
        "greet": "hi()", "clap": "clap()", "bow": "bow()",
        "celebrate": "dance()", "happy": "dance()", "dance": "dance()",
        "sad": "cry()", "angry": "tantrum()", "shocked": "gasp()",
        "dizzy": "stumble()", "lie_down": "liedown()", "get_up": "getup()",
        "backaway": "backaway()", "cower": "cower()", "cry": "cry()",
        "gasp": "gasp()", "stumble": "stumble()", "tripfall": "tripfall()",
        "combat_block": "punchblock()", "combat_hit": "punchfall()",
        "combat_push": "push()", "combat_shove": "shove()",
        "combat_throw": "throw()", "stunt_jump": "jumpjoy()",
        "tantrum": "tantrum()", "meditate": "meditate()",
        "sit": "meditate()", "combat_dodge": "backaway()", "funny": "tantrum()",
    }
    return skin_actions.get(motion) or (
        f"{motion}()" if is_supported_charai_skin_action(motion) else None
    )


def _scene_actions_with_prop_interactions(scene) -> list[SceneAction]:
    """Merge timeline events into the existing native CharAI prop-action contract."""
    actions = list(scene.actions)
    for timeline in getattr(scene, "prop_interactions", ()):
        current_socket = None
        for event in timeline.events:
            prop_action = {
                "pickup": "pickup",
                "drop": "release",
                "handover": "handover",
            }.get(event.action)
            if prop_action is not None:
                actions.append(
                    SceneAction(
                        actor_id=event.actor_id,
                        motion="idle",
                        start_seconds=event.time_seconds,
                        duration_seconds=min(
                            1.0, timeline.duration_seconds - event.time_seconds
                        ),
                        prop_id=timeline.prop_id,
                        prop_action=prop_action,
                        target_actor_id=event.target_actor_id,
                        prop_socket_id=(
                            event.socket_id if event.action == "pickup"
                            else current_socket or "right_hand"
                        ),
                        handover_socket_id=(
                            event.socket_id if event.action == "handover"
                            else "right_hand"
                        ),
                    )
                )
            if event.action in {"pickup", "equip", "attach", "handover"}:
                current_socket = event.socket_id
            elif event.action == "drop":
                current_socket = None
    return sorted(actions, key=lambda item: item.start_seconds)

def _charai_actions_for_scene(
    scene,
    character_id: str,
    form: str,
    position_x: float,
    facing: str,
    prop_aliases: dict[str, str] | None = None,
    actor_aliases: dict[str, str] | None = None,
    initially_held_props: set[str] | None = None,
) -> list[CharAIActionKeyframe]:
    """Translate actor actions and seed props carried in from the previous scene."""
    result = [
        CharAIActionKeyframe(
            time_seconds=0.0,
            action=f"hold(prop={prop_aliases[prop_id]}, quick=1)",
        )
        for prop_id in sorted(initially_held_props or set())
        if prop_id in (prop_aliases or {})
    ]
    for scene_action in _scene_actions_with_prop_interactions(scene):
        if scene_action.actor_id == character_id:
            alias = (prop_aliases or {}).get(scene_action.prop_id or "")
            recipient = (actor_aliases or {}).get(scene_action.target_actor_id or "")
            if alias and scene_action.prop_action == "pickup":
                translated = f"pickup(prop={alias})"
            elif alias and scene_action.prop_action == "release":
                translated = "drop()"
            elif alias and recipient and scene_action.prop_action == "handover":
                translated = f"give(with={recipient}, prop={alias})"
            elif alias and recipient and scene_action.prop_action == "throw":
                translated = f"throwto(with={recipient}, prop={alias})"
            else:
                translated = _charai_action_for_scene(
                    scene, character_id, form, position_x, facing, scene_action=scene_action
                )
            action_time = scene_action.start_seconds
        elif (
            scene_action.target_actor_id == character_id
            and scene_action.target_reaction is not None
        ):
            reaction = scene_action.model_copy(
                update={
                    "motion": scene_action.target_reaction,
                    "charai_action": None,
                    "target": None,
                    "target_actor_id": None,
                    "target_reaction": None,
                    "prop_id": None,
                    "prop_action": None,
                }
            )
            translated = _charai_action_for_scene(
                scene, character_id, form, position_x, facing, scene_action=reaction
            )
            action_time = scene_action.start_seconds + min(
                0.25, scene_action.duration_seconds * 0.2
            )
        else:
            continue
        if translated is not None:
            result.append(
                CharAIActionKeyframe(time_seconds=action_time, action=translated)
            )
    return sorted(result, key=lambda item: item.time_seconds)


def _scene_palette(scene) -> tuple[str, str, str, str]:
    directive = infer_scene_environment(scene)
    if directive.time_of_day == "night" or directive.biome == "cavern":
        return _PALETTES["night"]
    palette_by_biome = {
        "forest": "forest",
        "grassland": "forest",
        "desert": "desert",
        "coastal": "water",
        "snow": "water",
        "urban": "stone",
    }
    return _PALETTES[palette_by_biome.get(directive.biome, "default")]



def _biome_shapes(scene) -> list[EnvironmentShape]:
    """Add deterministic, editable silhouettes that make each biome recognizable."""
    biome = infer_scene_environment(scene).biome
    if biome == "forest":
        shapes: list[EnvironmentShape] = []
        trees = (
            (90, 245, "#496B48"),
            (270, 285, "#58794F"),
            (1010, 250, "#496B48"),
            (1190, 295, "#58794F"),
        )
        for x, top, canopy in trees:
            shapes.extend(
                [
                    EnvironmentShape(
                        kind="rect",
                        x=x + 28,
                        y=top + 65,
                        width=24,
                        height=250,
                        fill="#76533C",
                    ),
                    EnvironmentShape(
                        kind="circle",
                        x=x + 40,
                        y=top + 35,
                        radius=76,
                        fill=canopy,
                    ),
                    EnvironmentShape(
                        kind="circle",
                        x=x + 4,
                        y=top + 72,
                        radius=49,
                        fill=canopy,
                    ),
                    EnvironmentShape(
                        kind="circle",
                        x=x + 78,
                        y=top + 75,
                        radius=52,
                        fill=canopy,
                    ),
                ]
            )
        return shapes
    if biome == "desert":
        return [
            EnvironmentShape(
                kind="polygon",
                points=[
                    Vec2(x=0, y=535),
                    Vec2(x=260, y=430),
                    Vec2(x=560, y=545),
                    Vec2(x=0, y=600),
                ],
                fill="#D6A65D",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[
                    Vec2(x=690, y=550),
                    Vec2(x=1000, y=410),
                    Vec2(x=1280, y=520),
                    Vec2(x=1280, y=620),
                    Vec2(x=690, y=620),
                ],
                fill="#C9954F",
            ),
            EnvironmentShape(
                kind="rect", x=180, y=405, width=22, height=125, fill="#47734B"
            ),
            EnvironmentShape(
                kind="rect", x=145, y=438, width=35, height=18, fill="#47734B"
            ),
            EnvironmentShape(
                kind="rect", x=202, y=455, width=30, height=18, fill="#47734B"
            ),
        ]
    if biome == "coastal":
        return [
            EnvironmentShape(
                kind="polygon",
                points=[
                    Vec2(x=0, y=485),
                    Vec2(x=320, y=470),
                    Vec2(x=600, y=510),
                    Vec2(x=900, y=480),
                    Vec2(x=1280, y=505),
                    Vec2(x=1280, y=620),
                    Vec2(x=0, y=620),
                ],
                fill="#6EAAB5",
            ),
            EnvironmentShape(
                kind="line",
                x=80,
                y=535,
                width=230,
                stroke="#D8F0EE",
                stroke_width=5,
            ),
            EnvironmentShape(
                kind="line",
                x=470,
                y=565,
                width=190,
                stroke="#D8F0EE",
                stroke_width=4,
            ),
            EnvironmentShape(
                kind="line",
                x=850,
                y=525,
                width=260,
                stroke="#D8F0EE",
                stroke_width=5,
            ),
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=0, y=490), Vec2(x=140, y=390), Vec2(x=260, y=500)],
                fill="#7D8B83",
            ),
        ]
    if biome == "urban":
        shapes = []
        buildings = (
            (70, 145, 230),
            (270, 180, 310),
            (880, 170, 260),
            (1090, 135, 205),
        )
        for x, width, height in buildings:
            top = 620 - height
            shapes.append(
                EnvironmentShape(
                    kind="rect",
                    x=x,
                    y=top,
                    width=width,
                    height=height,
                    fill="#7E8C98",
                    stroke="#586773",
                    stroke_width=3,
                )
            )
            for window_x in range(int(x + 24), int(x + width - 16), 42):
                for window_y in range(int(top + 28), 590, 48):
                    shapes.append(
                        EnvironmentShape(
                            kind="rect",
                            x=window_x,
                            y=window_y,
                            width=17,
                            height=24,
                            fill="#D9D4B4",
                        )
                    )
        return shapes
    if biome == "snow":
        return [
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=0, y=500), Vec2(x=230, y=220), Vec2(x=470, y=500)],
                fill="#A9C4D4",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=330, y=500), Vec2(x=660, y=165), Vec2(x=970, y=500)],
                fill="#B9D0DC",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[
                    Vec2(x=560, y=290),
                    Vec2(x=660, y=165),
                    Vec2(x=770, y=285),
                    Vec2(x=700, y=260),
                    Vec2(x=660, y=285),
                ],
                fill="#F7FBFF",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=900, y=500), Vec2(x=1090, y=285), Vec2(x=1280, y=500)],
                fill="#A9C4D4",
            ),
        ]
    if biome == "cavern":
        return [
            EnvironmentShape(
                kind="polygon",
                points=[
                    Vec2(x=0, y=0),
                    Vec2(x=1280, y=0),
                    Vec2(x=1180, y=125),
                    Vec2(x=1030, y=70),
                    Vec2(x=870, y=150),
                    Vec2(x=700, y=80),
                    Vec2(x=500, y=145),
                    Vec2(x=300, y=65),
                    Vec2(x=130, y=135),
                ],
                fill="#394454",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=90, y=0), Vec2(x=155, y=0), Vec2(x=125, y=175)],
                fill="#718090",
            ),
            EnvironmentShape(
                kind="polygon",
                points=[Vec2(x=920, y=0), Vec2(x=990, y=0), Vec2(x=955, y=190)],
                fill="#718090",
            ),
            EnvironmentShape(
                kind="circle", x=330, y=555, radius=13, fill="#83C8D0"
            ),
            EnvironmentShape(
                kind="circle", x=355, y=560, radius=8, fill="#83C8D0"
            ),
        ]
    if biome == "grassland":
        grass_strokes = [
            EnvironmentShape(
                kind="line",
                x=x,
                y=525,
                width=18,
                height=35 + (x % 3) * 8,
                stroke="#577C4C",
                stroke_width=3,
            )
            for x in range(45, 1240, 55)
        ]
        return [
            EnvironmentShape(
                kind="ellipse",
                x=210,
                y=520,
                radius_x=250,
                radius_y=55,
                fill="#9AB77C",
            ),
            EnvironmentShape(
                kind="ellipse",
                x=900,
                y=530,
                radius_x=310,
                radius_y=60,
                fill="#8EAD72",
            ),
            *grass_strokes,
        ]
    return []


def _weather_shapes(scene) -> list[EnvironmentShape]:
    directive = infer_scene_environment(scene)
    if directive.weather in {"rain", "storm"}:
        color = "#A9C7D8" if directive.weather == "rain" else "#D7DCE8"
        return [
            EnvironmentShape(
                kind="line",
                x=45 + index * 91,
                y=90 + (index * 47) % 310,
                width=57 + index * 91,
                height=114 + (index * 47) % 310,
                stroke=color,
                stroke_width=3 if directive.weather == "storm" else 2,
            )
            for index in range(14)
        ]
    if directive.weather == "snow":
        return [
            EnvironmentShape(
                kind="circle",
                x=35 + (index * 137) % 1210,
                y=70 + (index * 83) % 440,
                radius=3 + index % 3,
                fill="#F7FBFF",
            )
            for index in range(18)
        ]
    if directive.weather == "fog":
        return [
            EnvironmentShape(
                kind="ellipse",
                x=120 + index * 340,
                y=430 + (index % 2) * 38,
                radius_x=210,
                radius_y=34,
                fill="#E8EEF0",
            )
            for index in range(3)
        ]
    return []


def _auto_environment_layers(
    scene, *, hills: str, sun: str
) -> list[EnvironmentLayer]:
    """Build a layered environment whose depth responds independently to camera motion."""
    night = infer_scene_environment(scene).time_of_day == "night"
    distant_shapes = [
        EnvironmentShape(
            kind="polygon",
            points=[
                Vec2(x=0, y=500),
                Vec2(x=230, y=350),
                Vec2(x=480, y=505),
                Vec2(x=760, y=325),
                Vec2(x=1030, y=500),
                Vec2(x=1180, y=380),
                Vec2(x=1280, y=470),
                Vec2(x=1280, y=620),
                Vec2(x=0, y=620),
            ],
            fill=hills,
        ),
        EnvironmentShape(
            kind="circle", x=1050, y=150, radius=44,
            fill="#E9E0B3" if night else sun,
        ),
        *(
            [
                EnvironmentShape(kind="circle", x=x, y=y, radius=2, fill="#F7F1D5")
                for x, y in ((180, 105), (350, 185), (780, 95), (920, 245), (1120, 310))
            ]
            if night else []
        ),
    ]
    world_shapes = [*_biome_shapes(scene), *story_landmark_shapes(scene)]
    layers = [
        EnvironmentLayer(
            id="auto-distant",
            z_index=-300,
            parallax_factor=0.18,
            shapes=distant_shapes,
        ),
    ]
    if world_shapes:
        layers.append(EnvironmentLayer(
            id="auto-world",
            z_index=-200,
            parallax_factor=0.52,
            shapes=world_shapes,
        ))
    foreground_shapes = story_foreground_shapes(scene)
    if foreground_shapes:
        layers.append(EnvironmentLayer(
            id="auto-foreground",
            z_index=20,
            parallax_factor=1.12,
            shapes=foreground_shapes,
        ))
    weather_shapes = _weather_shapes(scene)
    if weather_shapes:
        layers.append(EnvironmentLayer(
            id="auto-atmosphere",
            z_index=30,
            parallax_factor=1,
            opacity=0.72 if infer_scene_environment(scene).weather == "fog" else 1,
            shapes=weather_shapes,
        ))
    return layers


def compose_story_scenes(
    draft: StoryDraft,
    *,
    character_store: CharacterLibraryStore | None = None,
    prop_store: PropLibraryStore | None = None,
    scene_template_store: SceneTemplateLibraryStore | None = None,
    asset_policies: dict[str, str] | None = None,
    asset_resolution: list[dict[str, object]] | None = None,
    asset_generator: AssetGenerator | None = None,
    charai_store: CharAICharacterLibrary | None = None,
    selected_charai_ids: set[str] | None = None,
    resolved_scene_templates: dict[str, SceneTemplateDefinition] | None = None,
) -> dict[str, ScenePreviewRequest]:
    """Build deterministic, editable starter compositions for every drafted scene.

    This is the first autonomous visual pass: it creates a complete renderable
    composition without inventing external image assets. Human editors can replace
    any generated layout before approving the story.
    """
    compositions: dict[str, ScenePreviewRequest] = {}
    policies = asset_policies or {}
    resolver = None
    if character_store is not None and prop_store is not None and scene_template_store is not None:
        resolver = AssetSourceResolver(
            character_store=character_store,
            prop_store=prop_store,
            scene_store=scene_template_store,
            generator=asset_generator,
        )

    def resolve_saved(
        kind: str, name: str, description: str, stable_id: str
    ) -> dict[str, object] | None:
        if resolver is None:
            return None
        policy = policies.get("scenes" if kind == "scene" else "characters", "mixed")
        try:
            result = resolver.resolve(
                AssetSourceRequest(
                    kind=kind,
                    policy=policy,
                    name=name,
                    description=description,
                    stable_id=stable_id,
                )
            )
        except (AssetGenerationUnavailable, SavedAssetNotFound):
            if policy == "mixed":
                return None
            raise
        if asset_resolution is not None:
            asset_resolution.append({
                "kind": kind,
                "asset_id": result.asset_id,
                "name": result.name,
                "version": result.version,
                "reused": result.reused,
            })
        return result.payload

    first_action_by_prop: dict[str, SceneAction] = {}
    for drafted_scene in draft.scenes:
        for drafted_action in _scene_actions_with_prop_interactions(drafted_scene):
            if drafted_action.prop_id:
                first_action_by_prop.setdefault(drafted_action.prop_id, drafted_action)

    carried_into_scene: dict[str, dict[str, str]] = {}
    prop_holders: dict[str, str] = {}
    for drafted_scene in draft.scenes:
        carried_into_scene[drafted_scene.scene_id] = dict(prop_holders)
        for drafted_action in sorted(
            _scene_actions_with_prop_interactions(drafted_scene),
            key=lambda item: item.start_seconds,
        ):
            prop_id = drafted_action.prop_id
            if not prop_id:
                continue
            if drafted_action.prop_action == "pickup":
                prop_holders[prop_id] = drafted_action.actor_id
            elif drafted_action.prop_action in {"release", "throw"}:
                prop_holders.pop(prop_id, None)
            elif drafted_action.prop_action == "handover" and drafted_action.target_actor_id:
                prop_holders[prop_id] = drafted_action.target_actor_id

    def resolve_scene_props(
        scene, carried_props: dict[str, str] | None = None
    ) -> list[ScenePreviewProp]:
        """Place props used locally or carried into this scene by an actor."""
        actions_by_prop: dict[str, SceneAction] = {}
        for action in _scene_actions_with_prop_interactions(scene):
            if action.prop_id:
                actions_by_prop.setdefault(action.prop_id, action)
        for prop_id in sorted(carried_props or {}):
            if prop_id in first_action_by_prop:
                actions_by_prop.setdefault(prop_id, first_action_by_prop[prop_id])

        resolved: list[ScenePreviewProp] = []
        for index, (prop_id, action) in enumerate(actions_by_prop.items()):
            policy = policies.get("props", "mixed")
            stored = (
                prop_store.get(prop_id)
                if prop_store is not None and policy != "generate_new"
                else None
            )
            definition = stored.definition if stored is not None else None
            if stored is not None and asset_resolution is not None:
                asset_resolution.append({
                    "kind": "prop",
                    "asset_id": f"prop:{prop_id}",
                    "name": stored.definition.name,
                    "version": stored.version,
                    "reused": True,
                })
            if definition is None and resolver is not None:
                name = prop_id.replace("_", " ").replace("-", " ").title()
                try:
                    result = resolver.resolve(
                        AssetSourceRequest(
                            kind="prop",
                            policy=policy,
                            name=name,
                            description=action.description or "",
                            stable_id=prop_id,
                        )
                    )
                except (AssetGenerationUnavailable, SavedAssetNotFound):
                    if policy != "mixed":
                        raise
                    result = None
                if result is not None:
                    definition = PropDefinition.model_validate(result.payload)
                    if asset_resolution is not None:
                        asset_resolution.append({
                            "kind": "prop",
                            "asset_id": result.asset_id,
                            "name": result.name,
                            "version": result.version,
                            "reused": result.reused,
                        })

            if definition is None:
                if policy == "saved_only":
                    raise SavedAssetNotFound(
                        f"No saved prop sufficiently matches {prop_id!r}."
                    )
                if policy == "generate_new":
                    raise AssetGenerationUnavailable(
                        f"No prop generator is configured for {prop_id!r}."
                    )
                name = prop_id.replace("_", " ").replace("-", " ").title()
                definition = PropDefinition(id=prop_id, name=name)

            carried_holder = (carried_props or {}).get(prop_id)
            position_actor_id = carried_holder or action.actor_id
            default_actor_x = (
                640.0
                if len(scene.character_ids) == 1
                else 80.0 + scene.character_ids.index(position_actor_id)
                * (1120.0 / (len(scene.character_ids) - 1))
                if position_actor_id in scene.character_ids
                else 640.0
            )
            actor_position = scene.starting_positions.get(
                position_actor_id, Vec2(x=default_actor_x, y=560)
            )
            ground_y = 620.0
            position = (
                Vec2(
                    x=min(1240.0, max(40.0, actor_position.x + 80.0)),
                    y=ground_y - definition.height / 2,
                )
                if carried_holder
                else action.reach_target or Vec2(
                    x=min(1240.0, max(40.0, actor_position.x + 80.0)),
                    y=ground_y - definition.height / 2,
                )
            )
            resolved.append(
                ScenePreviewProp(
                    definition=definition,
                    position=position,
                    z_index=5 + index,
                )
            )
        return resolved

    charai_by_id = (
        {
            character_id: charai_store.get(character_id)
            for character_id in {
                character_id
                for scene in draft.scenes
                for character_id in scene.character_ids
            }
        }
        if charai_store is not None
        else {}
    )

    for scene in draft.scenes:
        background, ground, hills, sun = _scene_palette(scene)
        carried_props = carried_into_scene.get(scene.scene_id, {})
        scene_props = resolve_scene_props(scene, carried_props)
        charai_actor_ids = {
            character_id for character_id in scene.character_ids
            if (
                charai_by_id.get(character_id) is not None
                and charai_by_id[character_id].definition.form == "skin"
            )
        }
        native_prop_ids = list(dict.fromkeys([
            *(
                action.prop_id
                for action in _scene_actions_with_prop_interactions(scene)
                if action.actor_id in charai_actor_ids
                and action.prop_id
                and action.prop_action in {"pickup", "release", "throw", "handover"}
            ),
            *(
                prop_id
                for prop_id, holder_id in carried_props.items()
                if holder_id in charai_actor_ids
            ),
        ]))
        prop_aliases = {
            prop_id: f"StoryProp{index}"
            for index, prop_id in enumerate(native_prop_ids)
        }
        actor_aliases = {
            actor_id: f"Actor{index}"
            for index, actor_id in enumerate(
                item for item in scene.character_ids if item in charai_actor_ids
            )
        }
        scene_prop_by_id = {item.definition.id: item for item in scene_props}
        charai_props = [
            CharAIRenderProp(
                id=prop_aliases[prop_id],
                x=scene_prop_by_id[prop_id].position.x,
                width=scene_prop_by_id[prop_id].definition.width,
                height=scene_prop_by_id[prop_id].definition.height,
                color=scene_prop_by_id[prop_id].definition.color,
                material=scene_prop_by_id[prop_id].definition.material,
            )
            for prop_id in native_prop_ids
            if prop_id in scene_prop_by_id
        ]
        native_prop_ids = [prop_id for prop_id in native_prop_ids if prop_id in scene_prop_by_id]
        prop_aliases = {prop_id: prop_aliases[prop_id] for prop_id in native_prop_ids}
        count = len(scene.character_ids)
        characters: list[ScenePreviewCharacter] = []
        charai_characters: list[CharAIRenderCharacter] = []
        for index, character_id in enumerate(scene.character_ids):
            default_x = (
                640.0 if count == 1 else 80.0 + index * (1120.0 / (count - 1))
            )
            position = scene.starting_positions.get(
                character_id, Vec2(x=default_x, y=560)
            )
            default_facing = "right" if position.x <= 640 else "left"
            facing = scene.starting_facings.get(character_id, default_facing)
            if charai_store is not None:
                saved_charai = charai_by_id.get(character_id)
                if saved_charai is not None:
                    definition = saved_charai.definition
                    performance = _charai_actions_for_scene(
                        scene,
                        character_id,
                        definition.form,
                        position.x,
                        facing,
                        prop_aliases=prop_aliases,
                        actor_aliases=actor_aliases,
                        initially_held_props={
                            prop_id
                            for prop_id, holder_id in carried_props.items()
                            if holder_id == character_id
                        },
                    )
                    charai_characters.append(
                        CharAIRenderCharacter(
                            id=definition.id,
                            form=definition.form,
                            name=definition.name,
                            base_character=definition.base_character,
                            definition=definition.definition,
                            x=position.x,
                            facing=facing,
                            action=performance[0].action if performance else None,
                            actions=performance,
                            speech_intervals=[
                                CharAISpeechInterval(
                                    start_seconds=line.start_seconds,
                                    end_seconds=line.end_seconds,
                                )
                                for line in scene.dialogue
                                if line.speaker_id == character_id
                            ] if definition.form == "skin" else [],
                            speech_cues=[
                                CharAISpeechCue(
                                    start_seconds=line.start_seconds,
                                    end_seconds=line.end_seconds,
                                    text=line.text,
                                    style="calm",
                                )
                                for line in scene.dialogue
                                if line.speaker_id == character_id
                            ] if definition.form == "skin" else [],
                        )
                    )
                    continue
                if selected_charai_ids and character_id in selected_charai_ids:
                    raise ValueError(
                        f"Selected saved CharAI character '{character_id}' "
                        "no longer exists in the character library."
                    )
            name = character_id.replace("_", " ").replace("-", " ").title()
            saved_character = resolve_saved(
                "character", name, "", character_id
            )
            definition = (
                CharacterDefinition.model_validate(saved_character).model_copy(
                    update={"id": character_id}
                )
                if saved_character is not None
                else CharacterDefinition(
                    id=character_id,
                    name=name,
                    skin_color=_character_skin_color(character_id),
                )
            )
            characters.append(
                ScenePreviewCharacter(
                    definition=definition,
                    rig=build_default_rig(character_id),
                    position=position,
                    facing=facing,
                    z_index=10 + index,
                )
            )

        environment_layers = _auto_environment_layers(scene, hills=hills, sun=sun)
        resolved_template = (resolved_scene_templates or {}).get(scene.scene_id)
        saved_template = (
            resolved_template.model_dump(mode="json")
            if resolved_template is not None
            else resolve_saved("scene", scene.title, "", scene.scene_id)
        )
        template_scene = (
            SceneTemplateDefinition.model_validate(saved_template).scene
            if saved_template is not None
            else None
        )
        if template_scene is not None:
            # A saved scene is a reusable composition, not just a background
            # preset. Preserve its camera, dimensions, props, and renderer settings
            # while replacing the scene identity and current story cast.
            compositions[scene.scene_id] = template_scene.model_copy(
                update={
                    "id": scene.scene_id,
                    "title": scene.title,
                    "characters": characters,
                    "charai_characters": charai_characters,
                    "captions": [
                        CaptionCue(
                            start_seconds=line.start_seconds,
                            end_seconds=line.end_seconds,
                            speaker=(
                                charai_by_id[line.speaker_id].definition.name
                                if charai_by_id.get(line.speaker_id) is not None
                                else line.speaker_id.replace("_", " ").title()
                            ),
                            text=line.text,
                        )
                        for line in scene.dialogue
                    ],
                    "loose_props": [
                        *[
                            prop for prop in template_scene.loose_props
                            if prop.definition.id not in native_prop_ids
                        ],
                        *[
                            prop for prop in scene_props
                            if prop.definition.id not in native_prop_ids
                            and prop.definition.id not in {
                                item.definition.id for item in template_scene.loose_props
                            }
                        ],
                    ],
                    "charai_props": charai_props,
                    "charai_prop_aliases": prop_aliases,
                }
            )
        else:
            compositions[scene.scene_id] = ScenePreviewRequest(
                id=scene.scene_id,
                title=scene.title,
                width=1280,
                height=720,
                background_color=background,
                ground_y=620,
                ground_color=ground,
                environment_layers=environment_layers,
                characters=characters,
                charai_characters=charai_characters,
                charai_props=charai_props,
                charai_prop_aliases=prop_aliases,
                captions=[
                    CaptionCue(
                        start_seconds=line.start_seconds,
                        end_seconds=line.end_seconds,
                        speaker=(
                            charai_by_id[line.speaker_id].definition.name
                            if charai_by_id.get(line.speaker_id) is not None
                            else line.speaker_id.replace("_", " ").title()
                        ),
                        text=line.text,
                    )
                    for line in scene.dialogue
                ],
                loose_props=[
                    prop for prop in scene_props
                    if prop.definition.id not in native_prop_ids
                ],
            )
    return compositions
