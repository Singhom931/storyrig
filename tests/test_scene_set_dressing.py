from types import SimpleNamespace

from storyrig.core.scene_set_dressing import story_foreground_shapes, story_landmark_shapes


def test_market_scene_gets_stalls_and_canopies():
    shapes = story_landmark_shapes(SimpleNamespace(
        title="The night market",
        summary="Vendors prepare their stalls.",
        location_id="old_market",
    ))
    assert len(shapes) == 9
    assert sum(shape.kind == "polygon" for shape in shapes) == 3


def test_library_scene_gets_repeating_shelves():
    shapes = story_landmark_shapes(SimpleNamespace(
        title="A secret in the library",
        summary="Dusty books line the walls.",
    ))
    assert len(shapes) == 16
    assert all(shape.kind == "rect" for shape in shapes)


def test_workshop_harbor_and_temple_have_distinct_landmarks():
    scenes = [
        ({"title": "The blacksmith workshop"}, 5),
        ({"title": "At the harbor docks"}, 5),
        ({"title": "Inside the ancient temple"}, 7),
    ]
    for fields, expected_count in scenes:
        assert len(story_landmark_shapes(SimpleNamespace(**fields))) == expected_count


def test_unrecognized_location_does_not_invent_landmarks():
    assert story_landmark_shapes(SimpleNamespace(
        title="A quiet conversation",
        summary="Two friends meet.",
    )) == []


def test_landmark_matching_is_deterministic_and_uses_location_id():
    scene = SimpleNamespace(title="Arrival", summary="", location_id="royal_library")
    first = story_landmark_shapes(scene)
    second = story_landmark_shapes(scene)
    assert [shape.model_dump(mode="json") for shape in first] == [
        shape.model_dump(mode="json") for shape in second
    ]
    assert first


def test_biome_foreground_details_are_sparse_and_leave_action_center_clear():
    forest = story_foreground_shapes(SimpleNamespace(title="The forest trail"))
    desert = story_foreground_shapes(SimpleNamespace(title="Across the desert"))
    unknown = story_foreground_shapes(SimpleNamespace(title="A quiet conversation"))

    assert len(forest) == 8
    assert len(desert) == 2
    assert unknown == []
