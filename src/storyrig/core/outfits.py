from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class MaterialDefinition(BaseModel):
    """Reusable visual treatment that can be shared by outfit components."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    color: str
    outline_color: str = "#20242B"
    thickness_scale: Annotated[float, Field(gt=0, le=5)] = 1
    asset_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+$")

    @field_validator("color", "outline_color")
    @classmethod
    def validate_color(cls, value: str) -> str:
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("Color must be a six-digit hex value")
        try:
            int(value[1:], 16)
        except ValueError as exc:
            raise ValueError("Color must be a six-digit hex value") from exc
        return value.upper()


class OutfitDefinition(BaseModel):
    """Character-independent assignment of reusable materials to rig regions."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    torso_material_id: str | None = None
    segment_materials: dict[str, str] = Field(default_factory=dict)
    asset_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+$")
