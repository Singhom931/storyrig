from __future__ import annotations

from html import escape
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator

from storyrig.animation.timeline import AnimationTimeline, sample_timeline
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.outfits import MaterialDefinition, OutfitDefinition
from storyrig.core.props import GripPose, PropAttachment, PropDefinition
from storyrig.core.rig import CharacterRig, RigPose
from storyrig.animation.clips import rig_pose_from_channels
from storyrig.render.rig_svg import render_rig_svg


class ScenePreviewCharacter(BaseModel):
    """A fully described character instance placed in a scene preview."""

    definition: CharacterDefinition
    rig: CharacterRig
    position: Vec2 = Field(default_factory=Vec2)
    pose: RigPose = Field(default_factory=RigPose)
    prop_attachments: list[PropAttachment] = Field(default_factory=list)
    prop_definitions: dict[str, PropDefinition] = Field(default_factory=dict)
    grip_poses: dict[str, GripPose] = Field(default_factory=dict)
    outfit: OutfitDefinition | None = None
    materials: dict[str, MaterialDefinition] = Field(default_factory=dict)
    z_index: int = 0

    @model_validator(mode="after")
    def validate_character_rig(self) -> ScenePreviewCharacter:
        if self.rig.character_id != self.definition.id:
            raise ValueError("Rig character_id must match the character definition")
        return self


class ScenePreviewRequest(BaseModel):
    """Self-contained, deterministic scene input for the preview renderer."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1, max_length=160)
    width: int = Field(default=1280, ge=320, le=7680)
    height: int = Field(default=720, ge=180, le=4320)
    background_color: str = "#DCE8F2"
    ground_y: float | None = None
    ground_color: str = "#53616D"
    characters: list[ScenePreviewCharacter] = Field(default_factory=list)

    @field_validator("background_color", "ground_color")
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
    def validate_unique_characters(self) -> ScenePreviewRequest:
        ids = [item.definition.id for item in self.characters]
        if len(ids) != len(set(ids)):
            raise ValueError("Scene character IDs must be unique")
        return self


class SceneFrameRequest(BaseModel):
    """A scene and timeline sampled together to produce one animation frame."""

    scene: ScenePreviewRequest
    timeline: AnimationTimeline
    time_seconds: Annotated[float, Field(ge=0)]
    previous_time_seconds: Annotated[float, Field(ge=-1)] = -1


def render_scene_svg(request: ScenePreviewRequest) -> str:
    """Compose independently rendered character rigs into one scene SVG."""
    elements = [
        f'<rect width="{request.width}" height="{request.height}" '
        f'fill="{request.background_color}"/>'
    ]
    if request.ground_y is not None:
        elements.append(
            f'<line data-ground="true" x1="0" y1="{request.ground_y:.3f}" '
            f'x2="{request.width}" y2="{request.ground_y:.3f}" '
            f'stroke="{request.ground_color}" stroke-width="3"/>'
        )

    for character in sorted(request.characters, key=lambda item: item.z_index):
        svg = render_rig_svg(
            character.definition,
            character.rig,
            character.pose,
            canvas_width=320,
            canvas_height=360,
            prop_attachments=character.prop_attachments,
            prop_definitions=character.prop_definitions,
            grip_poses=character.grip_poses,
            outfit=character.outfit,
            materials=character.materials,
        )
        x = character.position.x - 160
        y = character.position.y - 180
        elements.append(
            f'<svg data-character-id="{escape(character.definition.id, quote=True)}" '
            f'x="{x:.3f}" y="{y:.3f}" width="320" height="360" '
            'viewBox="0 0 320 360">'
            f'{svg.split(">", 1)[1].rsplit("</svg>", 1)[0]}'
            '</svg>'
        )

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{request.width}" height="{request.height}" '
        f'viewBox="0 0 {request.width} {request.height}">'
        f'<title>{escape(request.title)}</title>'
        f'<g data-scene-id="{escape(request.id, quote=True)}">'
        f'{"".join(elements)}'
        '</g></svg>'
    )


def render_scene_frame(request: SceneFrameRequest) -> dict[str, object]:
    """Sample a timeline, apply actor-scoped channels, and render one SVG frame.

    Channels such as actor.hero.joint.upper_arm_l and actor.hero.root.x
    target one character. Unscoped joint.* and root.* channels are shared
    across every character for simple single-actor timelines.
    """
    sampled = sample_timeline(
        request.timeline,
        request.time_seconds,
        request.previous_time_seconds,
    )
    channels = sampled["channels"]
    assert isinstance(channels, dict)
    shared = {
        key: value
        for key, value in channels.items()
        if key in {"root.x", "root.y"} or key.startswith("joint.")
    }
    applied: dict[str, dict[str, float]] = {}
    characters: list[ScenePreviewCharacter] = []

    for character in request.scene.characters:
        prefix = f"actor.{character.definition.id}."
        actor_channels = {
            key.removeprefix(prefix): value
            for key, value in channels.items()
            if key.startswith(prefix)
        }
        merged_channels = {**shared, **actor_channels}
        mapped_pose = rig_pose_from_channels(merged_channels)
        pose = RigPose(
            root_position=Vec2(
                x=character.pose.root_position.x + mapped_pose.root_position.x,
                y=character.pose.root_position.y + mapped_pose.root_position.y,
            ),
            angle_overrides={
                **character.pose.angle_overrides,
                **mapped_pose.angle_overrides,
            },
        )
        characters.append(character.model_copy(update={"pose": pose}))
        applied[character.definition.id] = merged_channels

    frame_scene = request.scene.model_copy(update={"characters": characters})
    return {
        "scene_id": request.scene.id,
        "timeline_id": request.timeline.id,
        "time_seconds": request.time_seconds,
        "channels_by_character": applied,
        "events": sampled["events"],
        "svg": render_scene_svg(frame_scene),
    }
