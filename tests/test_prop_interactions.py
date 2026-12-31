import pytest

from storyrig.animation.prop_interactions import (
    PropInteractionEvent,
    PropInteractionTimeline,
    sample_prop_interaction,
)


def _event(event_id, time, action, actor, *, target=None, socket=None):
    return PropInteractionEvent(
        id=event_id,
        time_seconds=time,
        action=action,
        actor_id=actor,
        target_actor_id=target,
        socket_id=socket,
    )


def _handover_timeline():
    return PropInteractionTimeline(
        id="key_exchange",
        prop_id="brass_key",
        duration_seconds=4,
        events=[
            _event("pickup", 0.5, "pickup", "mira", socket="right_hand"),
            _event(
                "handover",
                1.5,
                "handover",
                "mira",
                target="oren",
                socket="left_hand",
            ),
            _event("use", 2.5, "use", "oren"),
            _event("drop", 3.5, "drop", "oren"),
        ],
    )


def test_prop_state_replays_pickup_handover_use_and_drop():
    timeline = _handover_timeline()

    before_pickup = sample_prop_interaction(timeline, 0.25)
    held_by_mira = sample_prop_interaction(timeline, 1.0)
    held_by_oren = sample_prop_interaction(timeline, 2.0)
    used_by_oren = sample_prop_interaction(timeline, 3.0)
    dropped = sample_prop_interaction(timeline, 4.0)

    assert before_pickup.state == "grounded"
    assert held_by_mira.state == "held"
    assert held_by_mira.holder_id == "mira"
    assert held_by_mira.socket_id == "right_hand"
    assert held_by_oren.holder_id == "oren"
    assert held_by_oren.socket_id == "left_hand"
    assert used_by_oren.last_action == "use"
    assert used_by_oren.state == "held"
    assert dropped.state == "grounded"
    assert dropped.holder_id is None
    assert dropped.applied_event_ids == ["pickup", "handover", "use", "drop"]


def test_equip_and_attach_are_distinct_states():
    timeline = PropInteractionTimeline(
        id="sword_ready",
        prop_id="sword",
        duration_seconds=3,
        events=[
            _event("pickup", 0, "pickup", "kai", socket="right_hand"),
            _event("equip", 1, "equip", "kai", socket="right_hand"),
            _event("attach", 2, "attach", "kai", socket="back"),
        ],
    )

    assert sample_prop_interaction(timeline, 1.5).state == "equipped"
    attached = sample_prop_interaction(timeline, 2.5)
    assert attached.state == "attached"
    assert attached.socket_id == "back"


def test_timeline_rejects_invalid_ownership_transitions():
    with pytest.raises(ValueError, match="current prop holder"):
        PropInteractionTimeline(
            id="invalid_drop",
            prop_id="lantern",
            duration_seconds=2,
            events=[_event("drop", 1, "drop", "wrong_actor")],
        )

    with pytest.raises(ValueError, match="current prop holder"):
        PropInteractionTimeline(
            id="invalid_handover",
            prop_id="lantern",
            duration_seconds=2,
            events=[
                _event("pickup", 0, "pickup", "mira", socket="right_hand"),
                _event(
                    "handover",
                    1,
                    "handover",
                    "oren",
                    target="kai",
                    socket="left_hand",
                ),
            ],
        )


def test_timeline_rejects_out_of_order_and_duplicate_events():
    with pytest.raises(ValueError, match="ordered by time"):
        PropInteractionTimeline(
            id="out_of_order",
            prop_id="lantern",
            duration_seconds=2,
            events=[
                _event("pickup", 1, "pickup", "mira", socket="right_hand"),
                _event("drop", 0.5, "drop", "mira"),
            ],
        )

    with pytest.raises(ValueError, match="IDs must be unique"):
        PropInteractionTimeline(
            id="duplicate",
            prop_id="lantern",
            duration_seconds=2,
            events=[
                _event("same", 0, "pickup", "mira", socket="right_hand"),
                _event("same", 1, "drop", "mira"),
            ],
        )


def test_handover_requires_recipient_and_recipient_socket():
    with pytest.raises(ValueError, match="target_actor_id"):
        _event("handover", 1, "handover", "mira", socket="left_hand")
    with pytest.raises(ValueError, match="socket_id"):
        _event("handover", 1, "handover", "mira", target="oren")
