from storyrig.animation.clips import BlendMode
from storyrig.core.director import DraftApprovalStatus
from storyrig.core.models import CharacterShape


def test_string_enums_keep_strenum_compatible_behavior():
    assert isinstance(CharacterShape.GEOMETRIC, str)
    assert str(CharacterShape.GEOMETRIC) == "geometric"
    assert str(BlendMode.OVERRIDE) == "override"
    assert str(DraftApprovalStatus.PENDING_APPROVAL) == "pending_approval"
