from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SpriteRegion(BaseModel):
    """A rectangular source-image crop, expressed in source pixels."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source_width: int = Field(gt=0, le=100_000)
    source_height: int = Field(gt=0, le=100_000)
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_bounds(self) -> SpriteRegion:
        if self.x + self.width > self.source_width:
            raise ValueError("Sprite region exceeds source image width")
        if self.y + self.height > self.source_height:
            raise ValueError("Sprite region exceeds source image height")
        return self


class SpriteMapping(BaseModel):
    """Optional atlas crop and normalized artwork pivot."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    region: SpriteRegion | None = None
    pivot_x: float = Field(default=0, ge=0, le=1)
    pivot_y: float = Field(default=0.5, ge=0, le=1)
