import pytest

from storyrig.animation.library import (
    get_action_performance,
    list_action_performances,
)
from storyrig.animation.performances import sample_performance


def test_builtin_action_library_contains_curated_performances():
    items = list_action_performances()
    ids = {item["id"] for item in items}
    assert {
        "idle_breathing",
        "wave_right",
        "nod_yes",
        "shrug_question",
        "celebrate",
        "point_right",
    } <= ids
    assert all(item["duration_seconds"] > 0 for item in items)


@pytest.mark.parametrize(
    "performance_id",
    [
        "idle_breathing",
        "wave_right",
        "nod_yes",
        "shrug_question",
        "celebrate",
        "point_right",
    ],
)
def test_builtin_performances_validate_and_sample_deterministically(performance_id):
    performance = get_action_performance(performance_id)
    first = sample_performance(performance, performance.duration_seconds * 0.4)
    second = sample_performance(performance, performance.duration_seconds * 0.4)
    assert first == second
    assert first.channels


def test_builtin_performance_returns_are_independent_copies():
    first = get_action_performance("wave_right")
    first.name = "Modified by caller"
    second = get_action_performance("wave_right")
    assert second.name == "Friendly right-hand wave"


def test_unknown_builtin_performance_lists_available_ids():
    with pytest.raises(KeyError, match="Available"):
        get_action_performance("not-a-real-action")
