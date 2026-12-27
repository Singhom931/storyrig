import pytest

from storyrig.animation.choreography import (
    ChoreographyContact,
    ChoreographyParticipant,
    InteractionChoreography,
    sample_choreography,
)
from storyrig.animation.library import get_action_performance


def _handoff():
    giver = get_action_performance("point_right")
    receiver = get_action_performance("wave_right")
    return InteractionChoreography(
        id="handoff",
        name="Two-character handoff",
        duration_seconds=3.0,
        participants=[
            ChoreographyParticipant(
                actor_id="giver",
                role="offers the object",
                performance=giver,
                start_offset_seconds=0.0,
            ),
            ChoreographyParticipant(
                actor_id="receiver",
                role="accepts the object",
                performance=receiver,
                start_offset_seconds=0.5,
            ),
        ],
        contacts=[
            ChoreographyContact(
                id="object_transfer",
                actor_a="giver",
                socket_a="right_hand",
                actor_b="receiver",
                socket_b="left_hand",
                start_seconds=1.1,
                end_seconds=1.8,
                contact_type="prop_contact",
            )
        ],
    )


def test_choreography_samples_all_actors_on_shared_clock():
    choreography = _handoff()
    sample = sample_choreography(choreography, 1.25)

    assert set(sample.actor_samples) == {"giver", "receiver"}
    assert sample.actor_samples["giver"].time_seconds == pytest.approx(1.25)
    assert sample.actor_samples["receiver"].time_seconds == pytest.approx(0.75)
    assert sample.active_contact_ids == ["object_transfer"]


def test_contact_window_activates_and_deactivates_on_shared_timeline():
    choreography = _handoff()

    before = sample_choreography(choreography, 1.0)
    during = sample_choreography(choreography, 1.5)
    after = sample_choreography(choreography, 2.0)

    assert before.active_contact_ids == []
    assert during.active_contact_ids == ["object_transfer"]
    assert after.active_contact_ids == []


def test_actor_markers_are_namespaced_in_choreography_events():
    choreography = _handoff()
    sample = sample_choreography(choreography, 3.0)

    assert all(event.startswith(("giver:", "receiver:")) for event in sample.marker_events)


def test_choreography_rejects_unknown_contact_actor_and_duplicate_actor():
    base = _handoff()
    with pytest.raises(ValueError, match="unknown actor"):
        base.model_copy(
            update={
                "contacts": [
                    ChoreographyContact(
                        id="bad",
                        actor_a="giver",
                        socket_a="right_hand",
                        actor_b="missing",
                        socket_b="left_hand",
                        start_seconds=1,
                        end_seconds=2,
                        contact_type="hand_touch",
                    )
                ]
            }
        )

    with pytest.raises(ValueError, match="actor IDs must be unique"):
        InteractionChoreography(
            id="duplicate",
            name="Invalid",
            duration_seconds=3,
            participants=[
                base.participants[0],
                base.participants[0],
            ],
        )


def test_choreography_contact_must_have_two_distinct_actors():
    with pytest.raises(ValueError, match="two different actors"):
        ChoreographyContact(
            id="self",
            actor_a="giver",
            socket_a="right_hand",
            actor_b="giver",
            socket_b="left_hand",
            start_seconds=0,
            end_seconds=1,
            contact_type="hand_touch",
        )
