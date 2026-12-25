import ast
from pathlib import Path

from storyrig.animation.clips import BlendMode
from storyrig.core.compat import UTC
from storyrig.core.director import DraftApprovalStatus
from storyrig.core.models import CharacterShape


def test_string_enums_keep_strenum_compatible_behavior():
    assert isinstance(CharacterShape.GEOMETRIC, str)
    assert str(CharacterShape.GEOMETRIC) == "geometric"
    assert str(BlendMode.OVERRIDE) == "override"
    assert str(DraftApprovalStatus.PENDING_APPROVAL) == "pending_approval"


def test_utc_compatibility_uses_timezone_utc():
    from datetime import timezone

    assert UTC is timezone.utc


def test_source_does_not_import_python311_datetime_utc():
    source_root = Path(__file__).parents[1] / "src" / "storyrig"
    violations = []
    for path in source_root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "datetime":
                if any(alias.name == "UTC" for alias in node.names):
                    violations.append(f"{path}:{node.lineno}: from datetime import UTC")
            elif isinstance(node, ast.Attribute) and node.attr == "UTC":
                if isinstance(node.value, ast.Name) and node.value.id == "datetime":
                    violations.append(f"{path}:{node.lineno}: datetime.UTC")
    assert not violations, "\\n".join(violations)
