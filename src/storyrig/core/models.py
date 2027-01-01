from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from storyrig.core.catalog import MOTIONS
from storyrig.core.compat import StringEnum


class Vec2(BaseModel):
    model_config = ConfigDict(frozen=True)
    x: float = 0
    y: float = 0


class CharacterShape(StringEnum):
    GEOMETRIC = "geometric"


class CharacterDefinition(BaseModel):
    """Stable identity; outfit and temporary state are separate layers."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=80)
    head_radius: Annotated[float, Field(gt=0, le=200)] = 24
    torso_width: Annotated[float, Field(gt=0, le=300)] = 42
    torso_height: Annotated[float, Field(gt=0, le=400)] = 58
    skin_color: str = "#E8B98A"
    outline_color: str = "#20242B"
    hair_style: Literal["short", "swept", "curly", "long", "bun", "bald"] = "short"
    hair_color: str = "#382820"
    eye_color: str = "#20242B"
    face_shape: Literal["round", "oval", "square"] = "round"
    clothing_style: Literal["tunic", "jacket", "coat", "robe"] = "tunic"
    clothing_color: str = "#477DB8"
    clothing_accent_color: str = "#F0C75E"
    shape: CharacterShape = CharacterShape.GEOMETRIC
    asset_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+$")

    @field_validator(
        "skin_color",
        "outline_color",
        "hair_color",
        "eye_color",
        "clothing_color",
        "clothing_accent_color",
    )
    @classmethod
    def validate_hex_color(cls, value: str) -> str:
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("Color must be a six-digit hex value")
        try:
            int(value[1:], 16)
        except ValueError as exc:
            raise ValueError("Color must be a six-digit hex value") from exc
        return value.upper()


class CharacterState(BaseModel):
    character_id: str
    position: Vec2 = Field(default_factory=Vec2)
    outfit_id: str | None = None
    equipped_prop_ids: list[str] = Field(default_factory=list)
    expression: str = "neutral"
    status: dict[str, str | int | float | bool] = Field(default_factory=dict)


# Keep the JSON Schema vocabulary synchronized with the animation catalog.
MotionId = Literal[tuple(MOTIONS)]


class SceneAction(BaseModel):
    actor_id: str
    motion: MotionId
    description: str | None = Field(default=None, max_length=1000)
    charai_action: str | None = Field(
        default=None,
        max_length=256,
        description=(
            "Optional validated CharAI action call, such as clap(times=3) or "
            "walk(to=1200, speed=1.2). Takes precedence over motion for CharAI actors."
        ),
    )
    start_seconds: Annotated[float, Field(ge=0, le=900)] = 0
    duration_seconds: Annotated[float, Field(gt=0, le=120)] = 1
    target: Vec2 | None = None
    target_actor_id: str | None = Field(
        default=None, min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$"
    )
    approach_distance: Annotated[float, Field(gt=0, le=500)] = 80
    target_reaction: MotionId | None = None
    prop_id: str | None = None
    prop_action: Literal["pickup", "release", "throw", "handover"] | None = None
    prop_actor_id: str | None = Field(default=None, min_length=1, max_length=64)
    reach_target: Vec2 | None = None
    prop_grip_pose_id: str | None = Field(default=None, min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    prop_socket_id: str = Field(default="right_hand", min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    handover_socket_id: str = Field(default="right_hand", min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    handover_grip_pose_id: str | None = Field(
        default=None, min_length=1, pattern=r"^[a-zA-Z0-9_-]+$"
    )
    handover_reach_target: Vec2 | None = None
    throw_velocity: Vec2 = Field(default_factory=lambda: Vec2(x=260, y=-240))

    @field_validator("charai_action")
    @classmethod
    def validate_charai_action(cls, value: str | None) -> str | None:
        if value is None:
            return None
        from storyrig.render.charai_renderer import CharAIActionKeyframe

        CharAIActionKeyframe(time_seconds=0, action=value)
        return value

    @field_validator("prop_action")
    @classmethod
    def validate_prop_action_requires_prop(cls, value, info):
        if value is not None and not info.data.get("prop_id"):
            raise ValueError("prop_id is required when prop_action is set")
        return value

    @field_validator("reach_target")
    @classmethod
    def validate_reach_target_requires_pickup(cls, value, info):
        if value is not None and info.data.get("prop_action") != "pickup":
            raise ValueError("reach_target is only valid for pickup actions")
        return value

    @field_validator("prop_grip_pose_id")
    @classmethod
    def validate_grip_pose_requires_pickup(cls, value, info):
        if value is not None and info.data.get("prop_action") != "pickup":
            raise ValueError("prop_grip_pose_id is only valid for pickup actions")
        return value

    @model_validator(mode="after")
    def validate_character_interaction(self):
        if self.target_actor_id == self.actor_id:
            raise ValueError("target_actor_id must identify a different character.")
        if self.prop_action == "handover" and self.target_actor_id is None:
            raise ValueError("prop handover requires target_actor_id.")
        if self.handover_grip_pose_id is not None and self.prop_action != "handover":
            raise ValueError("handover_grip_pose_id is only valid for handover actions.")
        if self.handover_reach_target is not None and self.prop_action != "handover":
            raise ValueError("handover_reach_target is only valid for handover actions.")
        if self.target_reaction is not None and self.target_actor_id is None:
            raise ValueError("target_reaction requires target_actor_id.")
        if self.target_actor_id is not None and self.target is not None:
            raise ValueError("Use target_actor_id or target position, not both.")
        return self


class ScenePlan(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    width: Annotated[int, Field(ge=320, le=7680)] = 1920
    height: Annotated[int, Field(ge=180, le=4320)] = 1080
    fps: Annotated[int, Field(ge=1, le=60)] = 24
    characters: list[CharacterState] = Field(default_factory=list)
    actions: list[SceneAction] = Field(default_factory=list)
    approval_status: str = "draft"
