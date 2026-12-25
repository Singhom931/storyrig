"""Compatibility helpers for the minimum supported Python version (3.10)."""

from enum import Enum
from datetime import timezone


UTC = timezone.utc


class StringEnum(str, Enum):
    """String-valued enum with StrEnum-compatible string conversion on Python 3.10."""

    def __str__(self) -> str:
        return self.value
