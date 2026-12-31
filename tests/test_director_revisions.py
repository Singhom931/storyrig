import pytest
from pydantic import ValidationError

from storyrig.api.revisions import DirectorRevisionPlan, _validate_target_references


def test_revision_plan_accepts_ordered_targeted_operations():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Update the forest and then revise its lighting.",
            "operations": [
                {
                    "id": "add_fog",
                    "kind": "scene.environment",
                    "target_ids": ["forest_scene"],
                    "instruction": "Add low-lying fog.",
                    "rationale": "Create the requested atmosphere.",
                    "dependencies": [],
                },
                {
                    "id": "adjust_camera",
                    "kind": "camera.edit",
                    "target_ids": ["forest_scene"],
                    "instruction": "Keep the fog bank inside frame.",
                    "rationale": "Preserve readability after the environment change.",
                    "dependencies": ["add_fog"],
                },
            ],
            "preserve": ["All other scenes", "Existing character designs"],
            "questions": [],
            "requires_clarification": False,
        }
    )

    assert plan.operations[1].dependencies == ["add_fog"]


def test_revision_plan_rejects_dependency_cycles():
    with pytest.raises(ValidationError, match="acyclic"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Invalid cycle.",
                "operations": [
                    {
                        "id": "first",
                        "kind": "scene.environment",
                        "target_ids": ["forest_scene"],
                        "instruction": "Change the fog.",
                        "rationale": "Requested.",
                        "dependencies": ["second"],
                    },
                    {
                        "id": "second",
                        "kind": "camera.edit",
                        "target_ids": ["forest_scene"],
                        "instruction": "Change the camera.",
                        "rationale": "Requested.",
                        "dependencies": ["first"],
                    },
                ],
                "preserve": ["Everything else"],
                "questions": [],
                "requires_clarification": False,
            }
        )


def test_revision_plan_rejects_ambiguous_or_unknown_target_ids():
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Change a scene.",
            "operations": [
                {
                    "id": "edit_scene",
                    "kind": "scene.environment",
                    "target_ids": ["made_up_scene"],
                    "instruction": "Make it darker.",
                    "rationale": "Requested.",
                    "dependencies": [],
                }
            ],
            "preserve": ["Other scenes"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    snapshot = {
        "project": {
            "story_id": "lantern",
            "brief": {"cast_ids": ["courier"]},
            "draft": {"scenes": [{"scene_id": "opening"}]},
        },
        "scene_compositions": {"scene_requests": {}},
    }

    with pytest.raises(ValueError, match="unknown project ID"):
        _validate_target_references(plan, snapshot)


def test_revision_plan_requires_questions_when_clarification_is_needed():
    with pytest.raises(ValidationError, match="at least one question"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Need to identify the target.",
                "operations": [
                    {
                        "id": "clarify",
                        "kind": "clarification",
                        "target_ids": ["lantern"],
                        "instruction": "Identify the intended scene.",
                        "rationale": "The prompt is ambiguous.",
                        "dependencies": [],
                    }
                ],
                "preserve": ["Existing project"],
                "questions": [],
                "requires_clarification": True,
            }
        )
