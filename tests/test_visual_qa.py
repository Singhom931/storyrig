import pytest

from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import CharacterRig, RigSegment, build_default_rig
from storyrig.render.scene_svg import ScenePreviewCharacter, ScenePreviewRequest
from storyrig.render.visual_qa import analyze_scene_collisions


def _character(actor_id, x=0, y=0, facing="right"):
    return ScenePreviewCharacter(
        definition=CharacterDefinition(id=actor_id, name=actor_id.title()),
        rig=build_default_rig(actor_id),
        position=Vec2(x=x, y=y),
        facing=facing,
    )


def _scene(*characters):
    return ScenePreviewRequest(
        id="collision_test", title="Collision test",
        width=640, height=360, characters=list(characters),
    )


def test_reports_overlapping_characters_with_segment_diagnostics():
    report = analyze_scene_collisions(_scene(_character("alice"), _character("bob")))
    assert not report.collision_free
    assert report.total_collision_count > 0
    assert report.max_penetration_depth > 0
    assert report.collisions[0].penetration_depth == report.max_penetration_depth
    assert report.collisions[0].actor_a == "alice"
    assert report.collisions[0].actor_b == "bob"


def test_reports_separated_characters_as_collision_free():
    report = analyze_scene_collisions(
        _scene(_character("alice", x=-400), _character("bob", x=400))
    )
    assert report.collision_free
    assert report.total_collision_count == 0
    assert report.collisions == []


def test_facing_direction_changes_world_space_geometry():
    horizontal = CharacterRig(
        id="alice_rig",
        character_id="alice",
        segments=[
            RigSegment(id="arm", length=80, angle_degrees=0, thickness=8),
        ],
    )
    vertical = CharacterRig(
        id="bob_rig",
        character_id="bob",
        segments=[
            RigSegment(id="body", length=80, angle_degrees=90, thickness=8),
        ],
    )
    alice_right = ScenePreviewCharacter(
        definition=CharacterDefinition(id="alice", name="Alice"),
        rig=horizontal,
        position=Vec2(x=-50, y=0),
        facing="right",
    )
    alice_left = alice_right.model_copy(update={"facing": "left"})
    bob = ScenePreviewCharacter(
        definition=CharacterDefinition(id="bob", name="Bob"),
        rig=vertical,
        position=Vec2(x=0, y=-40),
    )

    right = analyze_scene_collisions(_scene(alice_right, bob))
    left = analyze_scene_collisions(_scene(alice_left, bob))

    assert right.total_collision_count == 1
    assert left.total_collision_count == 0


def test_ignored_contact_pair_suppresses_only_the_named_segments():
    report = analyze_scene_collisions(
        _scene(_character("alice"), _character("bob")),
        ignored_pairs={("alice", "hand_r", "bob", "hand_l")},
    )
    assert all(
        not (item.actor_a == "alice" and item.segment_a == "hand_r"
             and item.actor_b == "bob" and item.segment_b == "hand_l")
        for item in report.collisions
    )


def test_collision_results_are_bounded_and_report_truncation():
    report = analyze_scene_collisions(
        _scene(_character("alice"), _character("bob")), max_results=2
    )
    assert len(report.collisions) <= 2
    assert report.truncated == (report.total_collision_count > 2)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"tolerance": -1}, "tolerance"),
        ({"tolerance": float("nan")}, "tolerance"),
        ({"max_results": 0}, "max_results"),
    ],
)
def test_rejects_invalid_options(kwargs, message):
    with pytest.raises(ValueError, match=message):
        analyze_scene_collisions(_scene(_character("alice")), **kwargs)
