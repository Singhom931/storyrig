from __future__ import annotations

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from storyrig.animation.prop_interactions import (
    PropInteractionEvent,
    PropInteractionTimeline,
)
from storyrig.core.models import SceneAction
from storyrig.core.scene_composer import (
    _charai_action_for_scene,
    _charai_actions_for_scene,
    _scene_actions_with_prop_interactions,
)


def test_scene_action_accepts_validated_parameterized_charai_call() -> None:
    action = SceneAction(
        actor_id="hero",
        motion="wave",
        charai_action="clap(times=3, beat=0.25)",
    )
    scene = SimpleNamespace(actions=[action])

    assert _charai_action_for_scene(
        scene, "hero", "skin", 640, "right", scene_action=action
    ) == "clap(times=3, beat=0.25)"


@pytest.mark.parametrize(
    "action_call",
    [
        "execute(command=rm)",
        "bow(deep=999)",
        "clap(times=2); process.exit(1)",
        "wave(hand=teleport)",
    ],
)
def test_scene_action_rejects_unsafe_or_invalid_charai_calls(action_call: str) -> None:
    with pytest.raises(ValidationError):
        SceneAction(
            actor_id="hero",
            motion="wave",
            charai_action=action_call,
        )


def test_director_charai_calls_keep_authored_timeline_order() -> None:
    scene = SimpleNamespace(
        actions=[
            SceneAction(
                actor_id="hero",
                motion="wave",
                start_seconds=0.5,
                charai_action="bow(deep=1.4)",
            ),
            SceneAction(
                actor_id="hero",
                motion="clap",
                start_seconds=2.0,
                charai_action="clap(times=3, beat=0.25)",
            ),
        ]
    )

    actions = _charai_actions_for_scene(scene, "hero", "skin", 640, "right")

    assert [(item.time_seconds, item.action) for item in actions] == [
        (0.5, "bow(deep=1.4)"),
        (2.0, "clap(times=3, beat=0.25)"),
    ]


def test_target_reaction_uses_motion_mapping_not_source_charai_call() -> None:
    scene = SimpleNamespace(
        actions=[
            SceneAction(
                actor_id="hero",
                motion="combat_push",
                start_seconds=1.0,
                duration_seconds=2.0,
                target_actor_id="guard",
                target_reaction="recoil",
                charai_action="push()",
            )
        ]
    )

    actions = _charai_actions_for_scene(scene, "guard", "skin", 800, "left")

    assert len(actions) == 1
    assert actions[0].time_seconds == pytest.approx(1.25)
    assert actions[0].action == "backaway()"



def test_charai_prop_pickup_and_release_actions_use_native_prop_aliases() -> None:
    scene = SimpleNamespace(
        actions=[
            SceneAction(
                actor_id="hero",
                motion="idle",
                start_seconds=0.75,
                prop_id="lantern",
                prop_action="pickup",
            ),
            SceneAction(
                actor_id="hero",
                motion="idle",
                start_seconds=2.5,
                prop_id="lantern",
                prop_action="release",
            ),
        ]
    )

    actions = _charai_actions_for_scene(
        scene, "hero", "skin", 640, "right", prop_aliases={"lantern": "StoryProp0"}
    )

    assert [(item.time_seconds, item.action) for item in actions] == [
        (0.75, "pickup(prop=StoryProp0)"),
        (2.5, "drop()"),
    ]

def test_charai_prop_handover_and_throw_use_paired_native_actions() -> None:
    scene = SimpleNamespace(
        actions=[
            SceneAction(
                actor_id="hero",
                motion="idle",
                start_seconds=1.0,
                prop_id="parcel",
                prop_action="handover",
                target_actor_id="friend",
            ),
            SceneAction(
                actor_id="hero",
                motion="combat_throw",
                start_seconds=3.0,
                prop_id="parcel",
                prop_action="throw",
                target_actor_id="friend",
            ),
        ]
    )
    actions = _charai_actions_for_scene(
        scene,
        "hero",
        "skin",
        420,
        "right",
        prop_aliases={"parcel": "StoryProp0"},
        actor_aliases={"friend": "Actor1"},
    )
    assert [(item.time_seconds, item.action) for item in actions] == [
        (1.0, "give(with=Actor1, prop=StoryProp0)"),
        (3.0, "throwto(with=Actor1, prop=StoryProp0)"),
    ]


def test_charai_paired_prop_actions_require_a_partner() -> None:
    from storyrig.render.charai_renderer import CharAIActionKeyframe

    for action in ("give(prop=parcel)", "throwto(prop=parcel)"):
        with pytest.raises(ValueError):
            CharAIActionKeyframe(time_seconds=0, action=action)

    assert CharAIActionKeyframe(
        time_seconds=0, action="give(with=Actor1, prop=parcel)"
    ).action == "give(with=Actor1, prop=parcel)"
    assert CharAIActionKeyframe(
        time_seconds=0, action="throwto(with=Actor1, prop=parcel)"
    ).action == "throwto(with=Actor1, prop=parcel)"



def test_prop_interaction_timeline_compiles_to_native_charai_actions() -> None:
    timeline = PropInteractionTimeline(
        id="key_exchange",
        prop_id="brass_key",
        duration_seconds=4,
        events=[
            PropInteractionEvent(
                id="pickup",
                time_seconds=0.5,
                action="pickup",
                actor_id="mira",
                socket_id="right_hand",
            ),
            PropInteractionEvent(
                id="handover",
                time_seconds=1.5,
                action="handover",
                actor_id="mira",
                target_actor_id="oren",
                socket_id="left_hand",
            ),
            PropInteractionEvent(
                id="drop",
                time_seconds=3.5,
                action="drop",
                actor_id="oren",
            ),
        ],
    )
    scene = SimpleNamespace(actions=[], prop_interactions=[timeline])

    mira_actions = _charai_actions_for_scene(
        scene,
        "mira",
        "skin",
        420,
        "right",
        prop_aliases={"brass_key": "StoryProp0"},
        actor_aliases={"oren": "Actor1"},
    )
    oren_actions = _charai_actions_for_scene(
        scene,
        "oren",
        "skin",
        800,
        "left",
        prop_aliases={"brass_key": "StoryProp0"},
        actor_aliases={"mira": "Actor0"},
    )

    assert [(item.time_seconds, item.action) for item in mira_actions] == [
        (0.5, "pickup(prop=StoryProp0)"),
        (1.5, "give(with=Actor1, prop=StoryProp0)"),
    ]
    assert [(item.time_seconds, item.action) for item in oren_actions] == [
        (3.5, "drop()"),
    ]

    compiled = _scene_actions_with_prop_interactions(scene)
    assert [item.prop_socket_id for item in compiled] == [
        "right_hand",
        "right_hand",
        "left_hand",
    ]
    assert [item.handover_socket_id for item in compiled] == [
        "right_hand",
        "left_hand",
        "right_hand",
    ]
