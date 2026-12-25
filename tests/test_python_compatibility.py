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


def test_source_avoids_python311_only_imports():
    source_root = Path(__file__).parents[1] / "src" / "storyrig"
    violations = []
    forbidden_imports = {
        "datetime": {"UTC"},
        "enum": {"StrEnum"},
        "tomllib": {"*"},
    }
    for path in source_root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                forbidden = forbidden_imports.get(node.module or "", set())
                if "*" in forbidden or any(alias.name in forbidden for alias in node.names):
                    names = ", ".join(
                        alias.name
                        for alias in node.names
                        if "*" in forbidden or alias.name in forbidden
                    )
                    violations.append(
                        f"{path}:{node.lineno}: unsupported import from {node.module}: {names}"
                    )
            elif isinstance(node, ast.Import):
                if any(alias.name == "tomllib" for alias in node.names):
                    violations.append(f"{path}:{node.lineno}: import tomllib")
            elif isinstance(node, ast.Attribute) and node.attr in {"UTC", "StrEnum"}:
                if isinstance(node.value, ast.Name) and node.value.id in {"datetime", "enum"}:
                    violations.append(
                        f"{path}:{node.lineno}: unsupported {node.value.id}.{node.attr}"
                    )
    assert not violations, "\\n".join(violations)
