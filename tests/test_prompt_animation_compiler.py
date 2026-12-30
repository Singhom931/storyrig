from __future__ import annotations

import pytest

from storyrig.animation.prompt_compiler import compile_prompt_animation


def test_prompt_compiler_builds_timed_custom_human_sequence() -> None:
    result = compile_prompt_animation(
        "The hero runs forward, jumps, then waves hello.",
        form="skin",
        duration_seconds=9,
    )
    assert result.interpretation == ["Run", "Jump", "Wave"]
    assert [item.time_seconds for item in result.actions] == [0, 3, 6]
    assert [item.action for item in result.actions] == ["run(to=800)", "jump()", "hi()"]


def test_prompt_compiler_uses_puppet_compatible_actions_for_animals() -> None:
    result = compile_prompt_animation(
        "The creature runs, leaps and celebrates.",
        form="puppet",
        duration_seconds=6,
    )
    assert [item.action for item in result.actions] == ["trot(to=800)", "jump()", "dance()"]


def test_prompt_compiler_adds_destination_to_walk_action() -> None:
    result = compile_prompt_animation("The hero walks forward.", form="skin")
    assert [item.action for item in result.actions] == ["walk(to=800)"]


def test_prompt_compiler_supports_custom_multi_beat_human_gestures() -> None:
    result = compile_prompt_animation(
        "He looks around, thinks, shrugs, and bows.",
        form="skin",
    )
    assert [item.action for item in result.actions] == [
        "lookaround()", "think()", "shrug()", "bow()"
    ]


def test_prompt_compiler_rejects_prompts_without_supported_actions() -> None:
    with pytest.raises(ValueError, match="could not identify"):
        compile_prompt_animation("The character stands in the rain.")


def test_prompt_compiler_rejects_executable_or_unknown_action_text() -> None:
    with pytest.raises(ValueError, match="plain language"):
        compile_prompt_animation("process.exit(1); run arbitrary code")


def test_prompt_compiler_rejects_excessive_duration_and_action_count() -> None:
    with pytest.raises(ValueError, match="duration"):
        compile_prompt_animation("The character waves.", duration_seconds=121)
    prompt = " then ".join(["waves", "jumps"] * 11)
    with pytest.raises(ValueError, match="20 distinct"):
        compile_prompt_animation(prompt)


def test_prompt_compiler_layers_emotion_and_body_actions() -> None:
    result = compile_prompt_animation(
        "The hero is shocked, gets dizzy, then lies down and gets up.",
        form="skin",
        duration_seconds=6,
    )

    assert result.interpretation == ["Shocked", "Dizzy", "Lie Down", "Get Up"]
    assert [(item.time_seconds, item.action) for item in result.actions] == [
        (0, "gasp()"),
        (0, "face(mood=surprised)"),
        (1.5, "wobble()"),
        (1.5, "face(mood=surprised)"),
        (3, "liedown()"),
        (4.5, "standup()"),
    ]


def test_prompt_compiler_supports_combat_and_social_action_vocabulary() -> None:
    result = compile_prompt_animation(
        "The guard blocks, dodges, punches, then high-fives the hero.",
        form="skin",
        duration_seconds=8,
    )

    assert result.interpretation == ["Block", "Dodge", "Punch", "Highfive"]
    assert [item.action for item in result.actions] == [
        "punchblock()",
        "stepback(dist=1)",
        "swing(times=1, hands=1)",
        "highfive()",
    ]


def test_prompt_compiler_rejects_actions_not_supported_by_puppet_rig() -> None:
    with pytest.raises(ValueError, match="cannot perform: angry, punch"):
        compile_prompt_animation(
            "The animal is angry and punches.",
            form="puppet",
        )


def test_prompt_compiler_keeps_puppet_interactions_that_are_supported() -> None:
    result = compile_prompt_animation(
        "The creature runs forward and hugs its friend.",
        form="puppet",
        duration_seconds=6,
    )

    assert [item.action for item in result.actions] == [
        "trot(to=800)",
        "hug()",
    ]


def test_prompt_compiler_uses_direction_and_style_parameters_per_beat() -> None:
    result = compile_prompt_animation(
        "The hero walks left slowly, then runs right quickly, jumps high, "
        "waves both hands, and bows deeply.",
        form="skin",
        duration_seconds=10,
    )

    assert result.interpretation == ["Walk", "Run", "Jump", "Wave", "Bow"]
    assert [item.action for item in result.actions] == [
        "walk(to=480, speed=0.7)",
        "run(to=800, speed=1.7)",
        "jump(height=1.8)",
        "wave(hand=both)",
        "bow(deep=1.6)",
    ]
    assert [item.time_seconds for item in result.actions] == [0, 2, 4, 6, 8]


def test_prompt_compiler_respects_repetition_parameters() -> None:
    result = compile_prompt_animation(
        "The hero claps 3 times, then celebrates twice.",
        form="skin",
        duration_seconds=4,
    )

    assert [item.action for item in result.actions] == [
        "clap(times=3)",
        "dance(times=2)",
    ]


def test_prompt_compiler_supports_puppet_flight_and_slithering() -> None:
    result = compile_prompt_animation(
        "The creature flies, then slithers.",
        form="puppet",
        duration_seconds=4,
    )

    assert [item.action for item in result.actions] == ["fly()", "slither()"]


def test_prompt_compiler_supports_larger_bounded_repetition_counts() -> None:
    result = compile_prompt_animation(
        "The hero claps 12 times, then celebrates 3 times.",
        form="skin",
        duration_seconds=4,
    )

    assert [item.action for item in result.actions] == [
        "clap(times=12)",
        "dance(times=3)",
    ]
