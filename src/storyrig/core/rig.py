from __future__ import annotations

from math import cos, radians, sin
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator

from storyrig.core.models import Vec2
from storyrig.core.sprites import SpriteMapping


class RigSegment(BaseModel):
    """A bone-like segment whose pivot is expressed in its parent's local frame."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    parent_id: str | None = None
    pivot: Vec2 = Field(default_factory=Vec2)
    length: Annotated[float, Field(gt=0, le=1000)]
    angle_degrees: float = 0
    thickness: Annotated[float, Field(gt=0, le=200)] = 8
    color: str = "#20242B"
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
    def validate_sprite_asset(self) -> RigSegment:
        if self.sprite is not None and self.asset_id is None:
            raise ValueError("Sprite mapping requires an asset_id")
        return self


class AttachmentSocket(BaseModel):
    """A named attachment point expressed in a segment's local coordinate frame."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    segment_id: str
    offset: Vec2 = Field(default_factory=Vec2)
    angle_degrees: float = 0


class CharacterRig(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    character_id: str
    segments: list[RigSegment] = Field(min_length=1)
    sockets: list[AttachmentSocket] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_hierarchy(self) -> CharacterRig:
        segment_ids = [segment.id for segment in self.segments]
        if len(segment_ids) != len(set(segment_ids)):
            raise ValueError("Rig segment IDs must be unique")

        by_id = {segment.id: segment for segment in self.segments}
        for segment in self.segments:
            if segment.parent_id is not None and segment.parent_id not in by_id:
                raise ValueError(
                    f"Segment '{segment.id}' references missing parent "
                    f"'{segment.parent_id}'"
                )

            visited: set[str] = set()
            current = segment
            while current.parent_id is not None:
                if current.id in visited:
                    raise ValueError("Rig hierarchy cannot contain cycles")
                visited.add(current.id)
                current = by_id[current.parent_id]

        roots = [segment for segment in self.segments if segment.parent_id is None]
        if len(roots) != 1:
            raise ValueError("A character rig must have exactly one root segment")

        socket_ids = [socket.id for socket in self.sockets]
        if len(socket_ids) != len(set(socket_ids)):
            raise ValueError("Attachment socket IDs must be unique")
        for socket in self.sockets:
            if socket.segment_id not in by_id:
                raise ValueError(
                    f"Socket '{socket.id}' references missing segment "
                    f"'{socket.segment_id}'"
                )
        return self


class RigPose(BaseModel):
    root_position: Vec2 = Field(default_factory=Vec2)
    angle_overrides: dict[str, float] = Field(default_factory=dict)


class EvaluatedSegment(BaseModel):
    id: str
    start: Vec2
    end: Vec2
    angle_degrees: float
    thickness: float
    color: str


class EvaluatedSocket(BaseModel):
    id: str
    position: Vec2
    angle_degrees: float


def _rotate(point: Vec2, angle_degrees: float) -> Vec2:
    angle = radians(angle_degrees)
    return Vec2(
        x=point.x * cos(angle) - point.y * sin(angle),
        y=point.x * sin(angle) + point.y * cos(angle),
    )


def evaluate_rig(rig: CharacterRig, pose: RigPose | None = None) -> list[EvaluatedSegment]:
    """Resolve local segment transforms into deterministic world-space endpoints."""
    active_pose = pose or RigPose()
    by_id = {segment.id: segment for segment in rig.segments}
    unknown_overrides = set(active_pose.angle_overrides) - set(by_id)
    if unknown_overrides:
        raise ValueError(f"Pose references unknown rig segments: {sorted(unknown_overrides)}")
    resolved: dict[str, EvaluatedSegment] = {}

    def resolve(segment_id: str) -> EvaluatedSegment:
        if segment_id in resolved:
            return resolved[segment_id]

        segment = by_id[segment_id]
        local_angle = segment.angle_degrees + active_pose.angle_overrides.get(
            segment.id, 0
        )
        if segment.parent_id is None:
            start = Vec2(
                x=active_pose.root_position.x + segment.pivot.x,
                y=active_pose.root_position.y + segment.pivot.y,
            )
            world_angle = local_angle
        else:
            parent = resolve(segment.parent_id)
            rotated_pivot = _rotate(segment.pivot, parent.angle_degrees)
            start = Vec2(
                x=parent.start.x + rotated_pivot.x,
                y=parent.start.y + rotated_pivot.y,
            )
            world_angle = parent.angle_degrees + local_angle

        direction = radians(world_angle)
        end = Vec2(
            x=start.x + cos(direction) * segment.length,
            y=start.y + sin(direction) * segment.length,
        )
        result = EvaluatedSegment(
            id=segment.id,
            start=start,
            end=end,
            angle_degrees=world_angle,
            thickness=segment.thickness,
            color=segment.color,
        )
        resolved[segment_id] = result
        return result

    return [resolve(segment.id) for segment in rig.segments]


def evaluate_sockets(
    rig: CharacterRig, pose: RigPose | None = None
) -> list[EvaluatedSocket]:
    """Resolve named prop/attachment sockets into world-space transforms."""
    active_pose = pose or RigPose()
    segments = {segment.id: segment for segment in evaluate_rig(rig, active_pose)}
    return [
        EvaluatedSocket(
            id=socket.id,
            position=Vec2(
                x=segments[socket.segment_id].start.x
                + _rotate(
                    socket.offset, segments[socket.segment_id].angle_degrees
                ).x,
                y=segments[socket.segment_id].start.y
                + _rotate(
                    socket.offset, segments[socket.segment_id].angle_degrees
                ).y,
            ),
            angle_degrees=(
                segments[socket.segment_id].angle_degrees
                + socket.angle_degrees
            ),
        )
        for socket in rig.sockets
    ]


def build_default_rig(
    character_id: str,
    *,
    torso_width: float = 42,
    torso_height: float = 58,
) -> CharacterRig:
    """Build a reusable geometric humanoid rig with hand and head sockets."""
    segments = [
        RigSegment(
            id="torso",
            pivot=Vec2(x=0, y=-torso_height / 2),
            length=torso_height,
            angle_degrees=90,
            thickness=torso_width,
        ),
        RigSegment(
            id="upper_arm_l",
            parent_id="torso",
            pivot=Vec2(x=torso_height * 0.25, y=torso_width / 2),
            length=30,
            angle_degrees=35,
            thickness=9,
        ),
        RigSegment(
            id="forearm_l",
            parent_id="upper_arm_l",
            pivot=Vec2(x=30),
            length=25,
            angle_degrees=-15,
            thickness=7,
        ),
        RigSegment(
            id="hand_l",
            parent_id="forearm_l",
            pivot=Vec2(x=25),
            length=10,
            thickness=6,
        ),
        RigSegment(
            id="upper_arm_r",
            parent_id="torso",
            pivot=Vec2(x=torso_height * 0.25, y=-torso_width / 2),
            length=30,
            angle_degrees=-35,
            thickness=9,
        ),
        RigSegment(
            id="forearm_r",
            parent_id="upper_arm_r",
            pivot=Vec2(x=30),
            length=25,
            angle_degrees=15,
            thickness=7,
        ),
        RigSegment(
            id="hand_r",
            parent_id="forearm_r",
            pivot=Vec2(x=25),
            length=10,
            thickness=6,
        ),
        RigSegment(
            id="thigh_l",
            parent_id="torso",
            pivot=Vec2(x=torso_height * 0.88, y=torso_width * 0.2),
            length=34,
            angle_degrees=10,
            thickness=11,
        ),
        RigSegment(
            id="shin_l",
            parent_id="thigh_l",
            pivot=Vec2(x=34),
            length=32,
            angle_degrees=-5,
            thickness=9,
        ),
        RigSegment(
            id="foot_l",
            parent_id="shin_l",
            pivot=Vec2(x=32),
            length=16,
            angle_degrees=85,
            thickness=7,
        ),
        RigSegment(
            id="thigh_r",
            parent_id="torso",
            pivot=Vec2(x=torso_height * 0.88, y=-torso_width * 0.2),
            length=34,
            angle_degrees=-10,
            thickness=11,
        ),
        RigSegment(
            id="shin_r",
            parent_id="thigh_r",
            pivot=Vec2(x=34),
            length=32,
            angle_degrees=5,
            thickness=9,
        ),
        RigSegment(
            id="foot_r",
            parent_id="shin_r",
            pivot=Vec2(x=32),
            length=16,
            angle_degrees=-85,
            thickness=7,
        ),
    ]
    sockets = [
        AttachmentSocket(
            id="head",
            segment_id="torso",
            offset=Vec2(x=-34),
        ),
        AttachmentSocket(
            id="left_hand",
            segment_id="hand_l",
            offset=Vec2(x=10),
        ),
        AttachmentSocket(
            id="right_hand",
            segment_id="hand_r",
            offset=Vec2(x=10),
        ),
        AttachmentSocket(
            id="back",
            segment_id="torso",
            offset=Vec2(x=torso_height * 0.45, y=-torso_width * 0.7),
        ),
    ]
    return CharacterRig(
        id=f"{character_id}_default",
        character_id=character_id,
        segments=segments,
        sockets=sockets,
    )
