from __future__ import annotations

from math import cos, radians, sin
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from storyrig.core.models import Vec2
from storyrig.core.rig import CharacterRig, RigPose, evaluate_sockets
from storyrig.core.sprites import SpriteMapping


class PropDefinition(BaseModel):
    """Reusable visual and physical metadata for an attachable prop."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=100)
    width: Annotated[float, Field(gt=0, le=1000)] = 24
    height: Annotated[float, Field(gt=0, le=1000)] = 24
    color: str = "#A87942"
    material: Literal["generic", "metal", "wood", "glass", "stone", "cloth"] = "generic"
    asset_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+$")
    sprite: SpriteMapping | None = None

    @field_validator("color")
    @classmethod
    def validate_color(cls, value: str) -> str:
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("Color must be a six-digit hex value")
        try:
            int(value[1:], 16)
        except ValueError as exc:
            raise ValueError("Color must be a six-digit hex value") from exc
        return value.upper()

    @model_validator(mode="after")
    def validate_sprite_asset(self) -> PropDefinition:
        if self.sprite is not None and self.asset_id is None:
            raise ValueError("Sprite mapping requires an asset_id")
        return self


class GripPose(BaseModel):
    """A reusable hand pose applied when a character holds a prop."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    wrist_angle_degrees: float = 0
    finger_curl: Annotated[float, Field(ge=0, le=1)] = 0.8


class PropAttachment(BaseModel):
    """Attach a prop to a named rig socket using a socket-local offset."""

    prop_id: str
    socket_id: str
    offset: Vec2 = Field(default_factory=Vec2)
    angle_degrees: float = 0


class AttachedPropTransform(BaseModel):
    prop_id: str
    socket_id: str
    position: Vec2
    angle_degrees: float
    grip_pose_id: str | None = None


def _rotate(point: Vec2, angle_degrees: float) -> Vec2:
    angle = radians(angle_degrees)
    return Vec2(
        x=point.x * cos(angle) - point.y * sin(angle),
        y=point.x * sin(angle) + point.y * cos(angle),
    )


def evaluate_prop_attachment(
    rig: CharacterRig,
    attachment: PropAttachment,
    pose: RigPose | None = None,
    grip: GripPose | None = None,
) -> AttachedPropTransform:
    """Resolve a prop's world transform from its socket and optional hand grip."""
    sockets = {socket.id: socket for socket in evaluate_sockets(rig, pose)}
    if attachment.socket_id not in sockets:
        raise ValueError(f"Rig has no attachment socket '{attachment.socket_id}'")

    socket = sockets[attachment.socket_id]
    offset = _rotate(attachment.offset, socket.angle_degrees)
    return AttachedPropTransform(
        prop_id=attachment.prop_id,
        socket_id=attachment.socket_id,
        position=Vec2(
            x=socket.position.x + offset.x,
            y=socket.position.y + offset.y,
        ),
        angle_degrees=(
            socket.angle_degrees
            + attachment.angle_degrees
            + (grip.wrist_angle_degrees if grip else 0)
        ),
        grip_pose_id=grip.id if grip else None,
    )
