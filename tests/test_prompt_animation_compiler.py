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
