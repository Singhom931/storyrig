from __future__ import annotations

import pytest
from pydantic import ValidationError

from storyrig.core.director import StoryBrief


def brief(**overrides) -> StoryBrief:
    values = {
        "story_id": "cast_test",
        "title": "Saved cast test",
        "premise": "A saved character leads a journey through an unfamiliar world.",
        "genre": "adventure",
        "tone": "hopeful",
        "cast_ids": ["mara", "rex"],
        "location_ids": ["forest"],
    }
    values.update(overrides)
    return StoryBrief.model_validate(values)


def test_story_brief_carries_saved_cast_roles_and_visual_profiles() -> None:
    value = brief(
        cast_roles={"mara": "protagonist", "rex": "animal companion"},
        cast_profiles={
            "mara": "Mara is a saved human explorer with braided dark hair and green clothing.",
            "rex": "Rex is a small scruffy terrier with a red neckerchief.",
        },
    )
    assert value.cast_roles["mara"] == "protagonist"
    assert "red neckerchief" in value.cast_profiles["rex"]


def test_story_brief_rejects_roles_or_profiles_for_unselected_characters() -> None:
    with pytest.raises(ValidationError, match="Cast roles reference unknown"):
        brief(cast_roles={"not_in_cast": "protagonist"})
    with pytest.raises(ValidationError, match="Cast profiles reference unknown"):
        brief(cast_profiles={"not_in_cast": "A character profile."})


def test_story_brief_keeps_existing_callers_backward_compatible() -> None:
    value = brief()
    assert value.cast_roles == {}
    assert value.cast_profiles == {}
