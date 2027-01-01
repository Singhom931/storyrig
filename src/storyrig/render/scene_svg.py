from __future__ import annotations

import os
import re
from html import escape
from math import cos, exp, radians, sin
from pathlib import PurePosixPath
from typing import Annotated, Literal
from xml.etree import ElementTree

from pydantic import BaseModel, Field, field_validator, model_validator

from storyrig.animation.choreography import (
    InteractionChoreography,
    sample_choreography,
)
from storyrig.animation.clips import rig_pose_from_channels
from storyrig.animation.prop_interactions import PropInteractionTimeline
from storyrig.animation.timeline import AnimationTimeline, TimelineEvent, sample_timeline
from storyrig.core.ik import IKConstraint, apply_ik_constraints
from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.outfits import MaterialDefinition, OutfitDefinition
from storyrig.core.props import (
    GripPose,
    PropAttachment,
    PropDefinition,
    evaluate_prop_attachment,
)
from storyrig.core.rig import CharacterRig, RigPose, evaluate_rig, evaluate_sockets
from storyrig.render.charai_renderer import (
    CharAIRenderCharacter,
    CharAIRenderProp,
    render_charai_svg_frames,
)
from storyrig.render.rig_svg import render_rig_svg


class EnvironmentShape(BaseModel):
    """A safe, renderer-owned SVG primitive (never arbitrary SVG markup)."""

    kind: Literal["rect", "circle", "ellipse", "line", "polygon", "image"]
    x: float = 0
    y: float = 0
    width: Annotated[float, Field(ge=0)] = 0
    height: Annotated[float, Field(ge=0)] = 0
    radius: Annotated[float, Field(ge=0)] = 0
    radius_x: Annotated[float, Field(ge=0)] = 0
    radius_y: Annotated[float, Field(ge=0)] = 0
    points: list[Vec2] = Field(default_factory=list)
    asset_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+$")
    fill: str = "none"
    stroke: str = "none"
    stroke_width: Annotated[float, Field(ge=0, le=100)] = 0

    @field_validator("fill", "stroke")
    @classmethod
    def validate_paint(cls, value: str) -> str:
        if value == "none":
            return value
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("Environment paint must be 'none' or a six-digit hex color")
        try:
            int(value[1:], 16)
        except ValueError as exc:
            raise ValueError("Environment paint must be 'none' or a six-digit hex color") from exc
        return value.upper()

    @model_validator(mode="after")
    def validate_geometry(self) -> EnvironmentShape:
        if self.kind == "image":
            if self.asset_id is None:
                raise ValueError("Image shape requires an asset_id")
            if self.width <= 0 or self.height <= 0:
                raise ValueError("Image shape width and height must be greater than zero")
        elif self.asset_id is not None:
            raise ValueError("asset_id is only valid for image shapes")
        if self.kind == "circle" and self.radius <= 0:
            raise ValueError("Circle radius must be greater than zero")
        if self.kind == "ellipse" and (self.radius_x <= 0 or self.radius_y <= 0):
            raise ValueError("Ellipse radii must be greater than zero")
        if self.kind == "polygon" and len(self.points) < 3:
            raise ValueError("Polygon requires at least three points")
        if self.kind == "line" and self.stroke == "none":
            raise ValueError("Line requires a visible stroke")
        return self


class EnvironmentLayer(BaseModel):
    """Reusable depth layer; parallax_factor 0 is screen-fixed, 1 tracks camera."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    z_index: int = 0
    parallax_factor: Annotated[float, Field(ge=0, le=2)] = 1
    opacity: Annotated[float, Field(ge=0, le=1)] = 1
    shapes: list[EnvironmentShape] = Field(min_length=1)


class ScenePreviewCharacter(BaseModel):
    """A fully described character instance placed in a scene preview."""

    definition: CharacterDefinition
    rig: CharacterRig
    position: Vec2 = Field(default_factory=Vec2)
    facing: Literal["left", "right"] = "right"
    pose: RigPose = Field(default_factory=RigPose)
    mouth_open: float = Field(default=0, ge=0, le=1)
    mouth_round: float = Field(default=0, ge=0, le=1)
    mouth_width: float = Field(default=0.7, ge=0, le=1)
    ik_constraints: list[IKConstraint] = Field(default_factory=list)
    prop_attachments: list[PropAttachment] = Field(default_factory=list)
    prop_definitions: dict[str, PropDefinition] = Field(default_factory=dict)
    grip_poses: dict[str, GripPose] = Field(default_factory=dict)
    grip_pose_library: dict[str, GripPose] = Field(default_factory=dict)
    outfit: OutfitDefinition | None = None
    materials: dict[str, MaterialDefinition] = Field(default_factory=dict)
    z_index: int = 0

    @model_validator(mode="after")
    def validate_character_rig(self) -> ScenePreviewCharacter:
        if self.rig.character_id != self.definition.id:
            raise ValueError("Rig character_id must match the character definition")
        constraint_ids = [constraint.id for constraint in self.ik_constraints]
        if len(constraint_ids) != len(set(constraint_ids)):
            raise ValueError("IK constraint IDs must be unique per character")
        segment_ids = {segment.id for segment in self.rig.segments}
        for constraint in self.ik_constraints:
            if constraint.root_segment_id not in segment_ids:
                raise ValueError(
                    f"IK constraint '{constraint.id}' references an unknown root segment"
                )
            if constraint.mid_segment_id not in segment_ids:
                raise ValueError(
                    f"IK constraint '{constraint.id}' references an unknown mid segment"
                )
            mid = next(
                item for item in self.rig.segments if item.id == constraint.mid_segment_id
            )
            if mid.parent_id != constraint.root_segment_id:
                raise ValueError(
                    f"IK constraint '{constraint.id}' must target a direct child chain"
                )
        return self


class ScenePreviewProp(BaseModel):
    """A free-standing prop animated independently in scene space."""

    definition: PropDefinition
    position: Vec2 = Field(default_factory=Vec2)
    angle_degrees: float = 0
    z_index: int = 0


class CaptionCue(BaseModel):
    """Timed, safe text caption rendered into scene frames."""

    start_seconds: Annotated[float, Field(ge=0, le=86_400)]
    end_seconds: Annotated[float, Field(gt=0, le=86_400)]
    text: str = Field(min_length=1, max_length=500)
    speaker: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_caption_interval(self) -> CaptionCue:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("Caption end must be after its start.")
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
    camera_x: float = 0
    camera_y: float = 520
    camera_zoom: Annotated[float, Field(ge=0.5, le=2)] = 0.88
    camera_mode: Literal["auto", "manual"] = "auto"
    camera_padding: Annotated[float, Field(ge=0, le=0.5)] = 0.16
    camera_min_zoom: Annotated[float, Field(ge=0.05, le=1.5)] = 0.1
    camera_max_zoom: Annotated[float, Field(ge=0.5, le=2)] = 1.35
    environment_layers: list[EnvironmentLayer] = Field(default_factory=list)
    loose_props: list[ScenePreviewProp] = Field(default_factory=list)
    prop_interactions: list[PropInteractionTimeline] = Field(default_factory=list)
    choreographies: list[InteractionChoreography] = Field(default_factory=list)
    characters: list[ScenePreviewCharacter] = Field(default_factory=list)
    charai_characters: list[CharAIRenderCharacter] = Field(
        default_factory=list, max_length=20
    )
    charai_props: list[CharAIRenderProp] = Field(default_factory=list, max_length=100)
    # Stable logical prop IDs mapped to the internal IDs exposed to CharAI.
    charai_prop_aliases: dict[str, str] = Field(default_factory=dict)
    captions: list[CaptionCue] = Field(default_factory=list, max_length=200)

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
    def validate_scene_contents(self) -> ScenePreviewRequest:
        ids = [item.definition.id for item in self.characters]
        ids.extend(item.id for item in self.charai_characters)
        if len(ids) != len(set(ids)):
            raise ValueError("Scene character IDs must be unique")
        prop_ids = [item.id for item in self.charai_props]
        if len(prop_ids) != len(set(prop_ids)):
            raise ValueError("Scene CharAI prop IDs must be unique")
        if set(prop_ids) & set(ids):
            raise ValueError("Scene CharAI prop IDs must not collide with character IDs")
        if len(set(self.charai_prop_aliases.values())) != len(self.charai_prop_aliases):
            raise ValueError("CharAI prop aliases must resolve to unique renderer prop IDs")
        unknown_charai_aliases = set(self.charai_prop_aliases.values()) - set(prop_ids)
        if unknown_charai_aliases:
            raise ValueError(
                "CharAI prop aliases reference missing renderer props: "
                + ", ".join(sorted(unknown_charai_aliases))
            )
        choreography_ids = [item.id for item in self.choreographies]
        if len(choreography_ids) != len(set(choreography_ids)):
            raise ValueError("Scene choreography IDs must be unique")
        rig_character_ids = {item.definition.id for item in self.characters}
        for choreography in self.choreographies:
            unknown_actors = {
                participant.actor_id for participant in choreography.participants
            } - rig_character_ids
            if unknown_actors:
                raise ValueError(
                    "Choreography participants must reference rig-rendered scene characters: "
                    + ", ".join(sorted(unknown_actors))
                )
        interaction_ids = [item.id for item in self.prop_interactions]
        if len(interaction_ids) != len(set(interaction_ids)):
            raise ValueError("Prop interaction timeline IDs must be unique")
        interaction_prop_ids = [item.prop_id for item in self.prop_interactions]
        if len(interaction_prop_ids) != len(set(interaction_prop_ids)):
            raise ValueError("Each scene prop can have only one interaction timeline")
        known_prop_ids = {
            item.definition.id for item in self.loose_props
        }
        known_prop_ids.update(
            prop_id
            for character in self.characters
            for prop_id in character.prop_definitions
        )
        # Interaction timelines use stable logical IDs; CharAI receives the
        # renderer aliases. Keep both identities valid in the same scene.
        known_prop_ids.update(self.charai_prop_aliases)
        unknown_interaction_props = set(interaction_prop_ids) - known_prop_ids
        if unknown_interaction_props:
            raise ValueError(
                "Prop interaction timelines reference unknown scene props: "
                + ", ".join(sorted(unknown_interaction_props))
            )
        if any(item.x > self.width for item in self.charai_characters):
            raise ValueError("CharAI character x positions must fit the scene width")
        layer_ids = [item.id for item in self.environment_layers]
        if len(layer_ids) != len(set(layer_ids)):
            raise ValueError("Environment layer IDs must be unique")
        if self.camera_min_zoom > self.camera_max_zoom:
            raise ValueError("camera_min_zoom must not exceed camera_max_zoom")
        return self


class CameraState(BaseModel):
    """Resolved camera transform carried between consecutive preview frames."""

    x: float
    y: float
    zoom: Annotated[float, Field(ge=0.05, le=2)]


class SceneFrameRequest(BaseModel):
    """A scene and timeline sampled together to produce one animation frame."""

    scene: ScenePreviewRequest
    timeline: AnimationTimeline
    time_seconds: Annotated[float, Field(ge=0)]
    previous_time_seconds: Annotated[float, Field(ge=-1)] = -1
    previous_camera: CameraState | None = None
    camera_smoothing_seconds: Annotated[float, Field(ge=0, le=5)] = 0.35
    camera_dead_zone: Annotated[float, Field(ge=0, le=0.4)] = 0.06
    include_collision_report: bool = False
    choreography: InteractionChoreography | None = None

    @model_validator(mode="after")
    def validate_interaction_durations(self) -> SceneFrameRequest:
        for choreography in self.scene.choreographies:
            if choreography.duration_seconds > self.timeline.duration_seconds:
                raise ValueError(
                    f"Choreography '{choreography.id}' exceeds "
                    "the scene animation timeline duration"
                )
        for interaction in self.scene.prop_interactions:
            if interaction.duration_seconds > self.timeline.duration_seconds:
                raise ValueError(
                    f"Prop interaction timeline '{interaction.id}' exceeds "
                    "the scene animation timeline duration"
                )
        return self


class AudioDucking(BaseModel):
    """Side-chain compression settings for a music track keyed by dialogue."""

    threshold: Annotated[float, Field(gt=0, le=1)] = 0.05
    ratio: Annotated[float, Field(ge=1, le=20)] = 8
    attack_ms: Annotated[float, Field(ge=1, le=2000)] = 20
    release_ms: Annotated[float, Field(ge=10, le=10000)] = 250


class AudioVolumeKeyframe(BaseModel):
    """A linear volume multiplier at a track-relative time."""

    time_seconds: Annotated[float, Field(ge=0, le=86_400)]
    value: Annotated[float, Field(ge=0, le=2)]


class AudioTrack(BaseModel):
    """A local audio file mixed into the final MP4 at a timeline offset."""

    file: str = Field(min_length=1, max_length=240)
    start_seconds: Annotated[float, Field(ge=0, le=86_400)] = 0
    volume: Annotated[float, Field(ge=0, le=2)] = 1
    volume_automation: list[AudioVolumeKeyframe] = Field(default_factory=list, max_length=64)
    role: Literal["dialogue", "music", "effects"] = "effects"
    ducking: AudioDucking | None = None

    @model_validator(mode="after")
    def validate_audio_settings(self) -> AudioTrack:
        if self.ducking is not None and self.role != "music":
            raise ValueError("Ducking settings are only valid for music tracks")
        times = [frame.time_seconds for frame in self.volume_automation]
        if any(right <= left for left, right in zip(times, times[1:], strict=False)):
            raise ValueError("Volume automation keyframe times must be strictly increasing")
        return self

    @field_validator("file")
    @classmethod
    def validate_relative_audio_file(cls, value: str) -> str:
        if "\\" in value or "\x00" in value or ":" in value:
            raise ValueError("Audio file must use a relative POSIX path")
        path = PurePosixPath(value)
        allowed = {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav"}
        if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
            raise ValueError("Audio file must be a safe relative path")
        if path.suffix.lower() not in allowed:
            raise ValueError("Audio file must use a supported audio extension")
        return value


class SceneRenderRequest(BaseModel):
    """Bounded deterministic image-sequence render request."""

    scene: ScenePreviewRequest
    timeline: AnimationTimeline
    fps: Annotated[int, Field(ge=1, le=60)] = 24
    max_frames: Annotated[int, Field(ge=1, le=36000)] = 36000
    audio_tracks: list[AudioTrack] = Field(default_factory=list, max_length=16)
    # Production segments can render a window of the authoritative story timeline.
    # Keeping the global timeline preserves exactly the same sampling semantics as
    # the full-story Studio preview; only output timestamps remain scene-local.
    timeline_offset_seconds: Annotated[float, Field(ge=0)] = 0
    render_duration_seconds: Annotated[float, Field(gt=0)] | None = None

    @property
    def duration_seconds(self) -> float:
        return self.render_duration_seconds or self.timeline.duration_seconds

    @property
    def frame_times(self) -> list[float]:
        intervals = int(self.duration_seconds * self.fps)
        times = [index / self.fps for index in range(intervals + 1)]
        if times[-1] < self.duration_seconds - 1e-9:
            times.append(self.duration_seconds)
        return times

    @property
    def video_frame_times(self) -> list[float]:
        """Frame timestamps for playback's half-open interval [0, duration)."""
        return [
            time_seconds
            for time_seconds in self.frame_times
            if time_seconds < self.duration_seconds - 1e-9
        ]

    @model_validator(mode="after")
    def validate_frame_budget(self) -> SceneRenderRequest:
        if len(self.frame_times) > self.max_frames:
            raise ValueError(
                f"Render requires {len(self.frame_times)} frames, "
                f"exceeding max_frames={self.max_frames}"
            )
        return self


def _render_environment_shape(shape: EnvironmentShape) -> str:
    common = (
        f'fill="{escape(shape.fill, quote=True)}" '
        f'stroke="{escape(shape.stroke, quote=True)}" '
        f'stroke-width="{shape.stroke_width:.3f}"'
    )
    if shape.kind == "image":
        return (
            f'<image x="{shape.x:.3f}" y="{shape.y:.3f}" '
            f'width="{shape.width:.3f}" height="{shape.height:.3f}" '
            f'href="/api/v1/assets/{escape(shape.asset_id or "", quote=True)}/file" '
            'preserveAspectRatio="xMidYMid meet"/>'
        )
    if shape.kind == "rect":
        return (
            f'<rect x="{shape.x:.3f}" y="{shape.y:.3f}" '
            f'width="{shape.width:.3f}" height="{shape.height:.3f}" {common}/>'
        )
    if shape.kind == "circle":
        return f'<circle cx="{shape.x:.3f}" cy="{shape.y:.3f}" r="{shape.radius:.3f}" {common}/>'
    if shape.kind == "ellipse":
        return (
            f'<ellipse cx="{shape.x:.3f}" cy="{shape.y:.3f}" '
            f'rx="{shape.radius_x:.3f}" ry="{shape.radius_y:.3f}" {common}/>'
        )
    if shape.kind == "line":
        return (
            f'<line x1="{shape.x:.3f}" y1="{shape.y:.3f}" '
            f'x2="{shape.width:.3f}" y2="{shape.height:.3f}" {common}/>'
        )
    points = " ".join(f"{point.x:.3f},{point.y:.3f}" for point in shape.points)
    return f'<polygon points="{points}" {common}/>'


def _charai_vertical_scale(request: ScenePreviewRequest) -> float:
    """Map CharAI's fixed 1280x720 logical stage onto the scene output height."""
    return request.height / 720.0


def _charai_ground_y(request: ScenePreviewRequest) -> float:
    ground = request.ground_y if request.ground_y is not None else 560.0
    return ground * _charai_vertical_scale(request)


def _camera_disabled() -> bool:
    """Return whether camera transforms are bypassed for diagnostic renders."""
    return os.environ.get("STORYRIG_CAMERA_DISABLED", "0").strip().lower() in {
        "1", "true", "yes", "on"
    }


def resolve_camera_framing(
    request: ScenePreviewRequest,
) -> tuple[float, float, float]:
    """Resolve a camera that contains characters and all visible props."""
    if _camera_disabled():
        # Identity transform: keep every drawable in its authored scene coordinates.
        return 0.0, request.height / 2, 1.0
    if request.camera_mode == "manual":
        return request.camera_x, request.camera_y, request.camera_zoom

    bounds: list[tuple[float, float, float, float]] = []
    for character in request.characters:
        bounds.append((
            character.position.x - 160,
            character.position.y - 180,
            character.position.x + 160,
            character.position.y + 180,
        ))
        for attachment in character.prop_attachments:
            prop = character.prop_definitions.get(attachment.prop_id)
            if prop is None:
                continue
            transform = evaluate_prop_attachment(
                character.rig,
                attachment,
                character.pose,
                character.grip_poses.get(attachment.socket_id),
            )
            angle = radians(transform.angle_degrees)
            half_width = (
                abs(cos(angle)) * prop.width + abs(sin(angle)) * prop.height
            ) / 2
            half_height = (
                abs(sin(angle)) * prop.width + abs(cos(angle)) * prop.height
            ) / 2
            center_x = character.position.x + (
                -transform.position.x
                if character.facing == "left"
                else transform.position.x
            )
            center_y = character.position.y + transform.position.y
            bounds.append((
                center_x - half_width,
                center_y - half_height,
                center_x + half_width,
                center_y + half_height,
            ))
    charai_ground = _charai_ground_y(request)
    charai_scale = _charai_vertical_scale(request)
    for character in request.charai_characters:
        # CharAI skins and especially creature puppets can extend beyond the
        # old 160x360 estimate (wings, tails, poses). Use a conservative
        # actor envelope so the full rendered silhouette stays in frame.
        half_width = (260 if character.form == "puppet" else 200) * charai_scale
        character_height = (440 if character.form == "puppet" else 400) * charai_scale
        candidate_x_positions = [character.x]
        scheduled_actions = ([character.action] if character.action else []) + [
            item.action for item in character.actions
        ]
        # A walk/run/trot destination is part of the actor's movement range.
        # Include it in the framing bounds so the camera doesn't crop a
        # character as CharAI animates it toward its authored destination.
        for action in scheduled_actions:
            match = re.fullmatch(
                r"(?:walk|run|trot)\(to=(-?\d+(?:\.\d+)?)\)", action
            )
            if match:
                candidate_x_positions.append(float(match.group(1)) * request.width / 1280)
        for actor_x in candidate_x_positions:
            bounds.append((
                actor_x - half_width,
                charai_ground - character_height,
                actor_x + half_width,
                charai_ground,
            ))
    for prop in request.charai_props:
        half_width = prop.width / 2
        bounds.append((
            prop.x - half_width,
            charai_ground - prop.height,
            prop.x + half_width,
            charai_ground,
        ))
    for prop in request.loose_props:
        angle = radians(prop.angle_degrees)
        half_width = (
            abs(cos(angle)) * prop.definition.width
            + abs(sin(angle)) * prop.definition.height
        ) / 2
        half_height = (
            abs(sin(angle)) * prop.definition.width
            + abs(cos(angle)) * prop.definition.height
        ) / 2
        bounds.append((
            prop.position.x - half_width,
            prop.position.y - half_height,
            prop.position.x + half_width,
            prop.position.y + half_height,
        ))
    if not bounds:
        return request.camera_x, request.camera_y, request.camera_zoom

    left = min(item[0] for item in bounds)
    top = min(item[1] for item in bounds)
    right = max(item[2] for item in bounds)
    bottom = max(item[3] for item in bounds)
    world_width = max(right - left, 1.0) * (1 + 2 * request.camera_padding)
    world_height = max(bottom - top, 1.0) * (1 + 2 * request.camera_padding)
    zoom = min(
        request.width / world_width,
        request.height / world_height,
        request.camera_max_zoom,
    )
    # The fit calculation is a safety bound. Treat camera_min_zoom as a
    # preferred floor, not a hard clamp that can crop a widely spread cast.
    zoom = min(request.camera_max_zoom, zoom)
    center_x = (left + right) / 2
    center_y = (top + bottom) / 2
    camera_x = center_x - request.width / 2
    return camera_x, center_y, zoom



def camera_viewport_bounds(request: ScenePreviewRequest) -> dict[str, float]:
    """Return the visible camera rectangle in scene-world coordinates."""
    camera_x, camera_y, zoom = resolve_camera_framing(request)
    return {
        "x": camera_x - request.width * (1 - zoom) / (2 * zoom),
        "y": camera_y - request.height / (2 * zoom),
        "width": request.width / zoom,
        "height": request.height / zoom,
        "zoom": zoom,
    }


def render_scene_svg(
    request: ScenePreviewRequest,
    *,
    environment_channels: dict[str, float] | None = None,
    charai_svg: str | None = None,
    time_seconds: float = 0.0,
) -> str:
    """Compose environment depth layers and character rigs into one SVG scene.

    Environment animation channels use ``environment.<layer_id>.x``, ``.y``,
    ``.opacity``, and ``.scale``. Position values are offsets from the saved
    layer placement; opacity is absolute and scale is uniform around its origin.
    """
    elements: list[str] = []
    drawables: list[tuple[int, int, str]] = []
    environment_channels = environment_channels or {}
    camera_x, camera_y, zoom = resolve_camera_framing(request)
    for layer in request.environment_layers:
        prefix = f"environment.{layer.id}."
        offset_x = environment_channels.get(f"{prefix}x", 0.0)
        offset_y = environment_channels.get(f"{prefix}y", 0.0)
        opacity = environment_channels.get(f"{prefix}opacity", layer.opacity)
        scale = environment_channels.get(f"{prefix}scale", 1.0)
        if not 0 <= opacity <= 1:
            raise ValueError(
                f"Environment layer '{layer.id}' opacity must be between 0 and 1"
            )
        if not 0.01 <= scale <= 100:
            raise ValueError(
                f"Environment layer '{layer.id}' scale must be between 0.01 and 100"
            )
        camera_offset_x = offset_x - camera_x * layer.parallax_factor
        offset_y_text = f"{offset_y:.3f}" if offset_y else "0"
        transform = f"translate({camera_offset_x:.3f} {offset_y_text})"
        if scale != 1:
            transform += f" scale({scale:.3f})"
        shapes = "".join(_render_environment_shape(shape) for shape in layer.shapes)
        group = (
            f'<g data-environment-layer="{escape(layer.id, quote=True)}" '
            f'opacity="{opacity:.3f}" transform="{transform}">'
            f'{shapes}</g>'
        )
        drawables.append((layer.z_index, 0, group))

    if request.ground_y is not None:
        ground_y = (
            _charai_ground_y(request)
            if request.charai_characters
            else request.ground_y
        )
        ground = (
            f'<line data-ground="true" x1="{camera_x - request.width / zoom:.3f}" '
            f'y1="{ground_y:.3f}" x2="{camera_x + request.width / zoom:.3f}" '
            f'y2="{ground_y:.3f}" stroke="{request.ground_color}" stroke-width="3"/>'
        )
        drawables.append((-1_000_000, 0, ground))

    if request.charai_characters:
        if charai_svg is None:
            charai_svg = render_charai_svg_frames(
                request.charai_characters,
                [0.0],
                duration_seconds=4.0,
                width=request.width,
                ground_y=request.ground_y if request.ground_y is not None else 560.0,
                props=request.charai_props,
            )[0]
        if not charai_svg.startswith("<svg") or "</svg>" not in charai_svg:
            raise ValueError("CharAI renderer returned invalid SVG markup.")
        charai_root = ElementTree.fromstring(charai_svg)
        if charai_root.tag.rsplit("}", 1)[-1] != "svg":
            raise ValueError("CharAI renderer output must have an SVG root element.")
        charai_root.set("data-charai-layer", "true")
        # Match the world-to-camera offset applied to rigs and props.
        charai_root.set("x", f"{-camera_x:.3f}")
        charai_root.set("y", "0")
        charai_root.set("width", str(request.width))
        charai_root.set("height", str(request.height))
        # Keep CharAI's native 1280x720 viewBox. Its film script scales
        # scene-space X positions and actor size into this logical frame so
        # the nested SVG's output scaling preserves scene coordinates.
        charai_root.set("preserveAspectRatio", "xMidYMid meet")
        # Keep SVG elements in the default SVG namespace when serializing the
        # nested CharAI document. ElementTree otherwise rewrites every SVG tag
        # to an ns0: prefix; although valid XML, Chromium's nested-SVG
        # production raster path can drop that prefixed subtree entirely.
        ElementTree.register_namespace("", "http://www.w3.org/2000/svg")
        drawables.append(
            (0, 1, ElementTree.tostring(charai_root, encoding="unicode"))
        )

    for prop in request.loose_props:
        definition = prop.definition
        half_width = definition.width / 2
        half_height = definition.height / 2
        prop_element = (
            f'<g data-prop-id="{escape(definition.id, quote=True)}" '
            f'transform="translate({prop.position.x - camera_x:.3f} '
            f'{prop.position.y:.3f}) rotate({prop.angle_degrees:.3f})">'
            f'<rect x="{-half_width:.3f}" y="{-half_height:.3f}" '
            f'width="{definition.width:.3f}" height="{definition.height:.3f}" '
            f'rx="2" fill="{definition.color}" stroke="#20242B" stroke-width="2"/>'
            '</g>'
        )
        drawables.append((prop.z_index, 1, prop_element))

    for character in request.characters:
        resolved_pose = apply_ik_constraints(
            character.rig, character.pose, character.ik_constraints
        )
        svg = render_rig_svg(
            character.definition,
            character.rig,
            resolved_pose,
            canvas_width=320,
            canvas_height=360,
            prop_attachments=character.prop_attachments,
            prop_definitions=character.prop_definitions,
            grip_poses=character.grip_poses,
            outfit=character.outfit,
            materials=character.materials,
            mouth_open=character.mouth_open,
            mouth_round=character.mouth_round,
            mouth_width=character.mouth_width,
        )
        x = character.position.x - 160 - camera_x
        y = character.position.y - 180
        character_asset_id = escape(character.definition.asset_id or "", quote=True)
        rig_contents = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
        if character.facing == "left":
            rig_contents = (
                '<g transform="translate(320 0) scale(-1 1)">'
                f"{rig_contents}</g>"
            )
        element = (
            f'<svg data-character-id="{escape(character.definition.id, quote=True)}" '
            f'data-facing="{character.facing}" data-asset-id="{character_asset_id}" '
            f'x="{x:.3f}" y="{y:.3f}" width="320" height="360" viewBox="0 0 320 360">'
            f'{rig_contents}</svg>'
        )
        drawables.append((character.z_index, 1, element))

    elements.extend(item[2] for item in sorted(drawables, key=lambda item: (item[0], item[1])))
    camera_translate_x = request.width * (1 - zoom) / 2
    camera_translate_y = request.height / 2 - camera_y * zoom
    camera_transform = (
        f"translate({camera_translate_x:.3f} {camera_translate_y:.3f}) "
        f"scale({zoom:.4f})"
    )
    active_captions = [
        cue for cue in request.captions
        if cue.start_seconds <= time_seconds < cue.end_seconds
    ]
    caption_markup = ""
    if active_captions:
        cue = active_captions[-1]
        caption_text = f"{cue.speaker}: {cue.text}" if cue.speaker else cue.text
        caption_markup = (
            f'<g data-caption="true" aria-label="{escape(caption_text, quote=True)}">'
            f'<rect x="{request.width * 0.07:.1f}" y="{request.height - 92:.1f}" '
            f'width="{request.width * 0.86:.1f}" height="62" rx="12" '
            'fill="#101318" fill-opacity="0.82"/>'
            f'<text x="{request.width / 2:.1f}" y="{request.height - 53:.1f}" '
            'text-anchor="middle" font-family="Arial, sans-serif" font-size="28" '
            'font-weight="600" fill="#FFFFFF">'
            f'{escape(caption_text)}</text></g>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{request.width}" height="{request.height}" '
        f'viewBox="0 0 {request.width} {request.height}">'
        f'<title>{escape(request.title)}</title>'
        f'<rect width="{request.width}" height="{request.height}" '
        f'fill="{request.background_color}"/>'
        f'<g data-scene-id="{escape(request.id, quote=True)}">'
        f'<g data-camera-framing="true" transform="{camera_transform}">{"".join(elements)}</g>'
        f'{caption_markup}</g></svg>'
    )




def _sample_character_state(
    character: ScenePreviewCharacter,
    timeline: AnimationTimeline,
    time_seconds: float,
) -> tuple[Vec2, str, RigPose]:
    """Resolve one actor's root, facing, and constrained rig pose at an exact time."""
    sampled = sample_timeline(timeline, time_seconds, time_seconds - 1.0)
    channels = sampled["channels"]
    assert isinstance(channels, dict)
    prefix = f"actor.{character.definition.id}."
    actor_channels = {
        key.removeprefix(prefix): value
        for key, value in channels.items()
        if key.startswith(prefix)
    }
    shared = {
        key: value
        for key, value in channels.items()
        if key in {"root.x", "root.y"} or key.startswith("joint.")
    }
    mapped_pose = rig_pose_from_channels({**shared, **actor_channels})
    position = Vec2(
        x=actor_channels.get("position.x", character.position.x),
        y=actor_channels.get("position.y", character.position.y),
    )
    facing_value = actor_channels.get("facing")
    facing = (
        "left" if facing_value < 0 else "right"
    ) if facing_value is not None else character.facing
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
    constraints = [
        constraint.model_copy(
            update={
                "target": Vec2(
                    x=actor_channels.get(f"ik.{constraint.id}.x", constraint.target.x),
                    y=actor_channels.get(f"ik.{constraint.id}.y", constraint.target.y),
                )
            }
        )
        for constraint in character.ik_constraints
    ]
    configured_ids = {constraint.id for constraint in constraints}
    segments = {segment.id: segment for segment in character.rig.segments}
    evaluated = {
        segment.id: segment for segment in evaluate_rig(character.rig, pose)
    }
    for socket in character.rig.sockets:
        reach_id = f"director_{socket.id}"
        if (
            reach_id in configured_ids
            or f"ik.{reach_id}.x" not in actor_channels
            or f"ik.{reach_id}.y" not in actor_channels
        ):
            continue
        end_segment = segments[socket.segment_id]
        mid_segment = segments.get(end_segment.parent_id)
        root_segment = (
            segments.get(mid_segment.parent_id) if mid_segment is not None else None
        )
        if mid_segment is None or root_segment is None:
            continue
        constraints.append(
            IKConstraint(
                id=reach_id,
                root_segment_id=root_segment.id,
                mid_segment_id=mid_segment.id,
                target=Vec2(
                    x=evaluated[mid_segment.id].end.x
                    + actor_channels[f"ik.{reach_id}.x"],
                    y=evaluated[mid_segment.id].end.y
                    + actor_channels[f"ik.{reach_id}.y"],
                ),
            )
        )
    return position, facing, apply_ik_constraints(character.rig, pose, constraints)


def _grip_pose_by_id(
    character: ScenePreviewCharacter, grip_pose_id: str | None
) -> GripPose | None:
    if not grip_pose_id:
        return None
    return next(
        (
            grip
            for grip in (
                *character.grip_pose_library.values(),
                *character.grip_poses.values(),
            )
            if grip.id == grip_pose_id
        ),
        None,
    )


def _handover_attachment(
    *,
    giver: ScenePreviewCharacter,
    receiver: ScenePreviewCharacter,
    prop_id: str,
    giver_socket_id: str,
    receiver_socket_id: str,
    giver_grip_pose_id: str | None,
    receiver_grip_pose_id: str | None,
    giver_attachment_override: PropAttachment | None,
    timeline: AnimationTimeline,
    time_seconds: float,
) -> PropAttachment:
    """Preserve the prop's world transform when its logical owner changes."""
    giver_position, giver_facing, giver_pose = _sample_character_state(
        giver, timeline, time_seconds
    )
    receiver_position, receiver_facing, receiver_pose = _sample_character_state(
        receiver, timeline, time_seconds
    )
    giver_attachment = giver_attachment_override or next(
        (
            item
            for item in giver.prop_attachments
            if item.prop_id == prop_id and item.socket_id == giver_socket_id
        ),
        PropAttachment(prop_id=prop_id, socket_id=giver_socket_id),
    )
    giver_grip = _grip_pose_by_id(giver, giver_grip_pose_id)
    giver_transform = evaluate_prop_attachment(
        giver.rig, giver_attachment, giver_pose, giver_grip
    )
    giver_sign = -1.0 if giver_facing == "left" else 1.0
    world_position = Vec2(
        x=giver_position.x + giver_sign * giver_transform.position.x,
        y=giver_position.y + giver_transform.position.y,
    )
    world_angle = giver_sign * giver_transform.angle_degrees

    receiver_sockets = {
        socket.id: socket
        for socket in evaluate_sockets(receiver.rig, receiver_pose)
    }
    receiver_socket = receiver_sockets.get(receiver_socket_id)
    if receiver_socket is None:
        raise ValueError(
            f"Character '{receiver.definition.id}' has no attachment socket "
            f"'{receiver_socket_id}'"
        )
    receiver_grip = _grip_pose_by_id(receiver, receiver_grip_pose_id)
    receiver_sign = -1.0 if receiver_facing == "left" else 1.0
    local_target = Vec2(
        x=receiver_sign * (world_position.x - receiver_position.x),
        y=world_position.y - receiver_position.y,
    )
    delta_x = local_target.x - receiver_socket.position.x
    delta_y = local_target.y - receiver_socket.position.y
    angle = radians(receiver_socket.angle_degrees)
    offset = Vec2(
        x=delta_x * cos(angle) + delta_y * sin(angle),
        y=-delta_x * sin(angle) + delta_y * cos(angle),
    )
    attachment_angle = (
        receiver_sign * world_angle
        - receiver_socket.angle_degrees
        - (receiver_grip.wrist_angle_degrees if receiver_grip else 0.0)
    )
    return PropAttachment(
        prop_id=prop_id,
        socket_id=receiver_socket_id,
        offset=offset,
        angle_degrees=attachment_angle,
    )


def render_scene_frame(
    request: SceneFrameRequest,
    *,
    charai_svg: str | None = None,
    caption_time_seconds: float | None = None,
) -> dict[str, object]:
    """Sample a timeline, apply actor-scoped channels, and render one SVG frame.

    Channels such as actor.hero.joint.upper_arm_l and actor.hero.root.x
    target one character. Unscoped joint.* and root.* channels are shared
    across every character for simple single-actor timelines. camera.x moves
    the scene camera and drives parallax offsets.
    """
    sampled = sample_timeline(
        request.timeline,
        request.time_seconds,
        request.previous_time_seconds,
    )
    interaction_events = list(request.timeline.events)
    current_sockets: dict[str, tuple[str, str]] = {}
    for interaction in request.scene.prop_interactions:
        for event in interaction.events:
            prop_id = interaction.prop_id
            payload: dict[str, str | int | float | bool] = {
                "actor_id": event.actor_id,
                "prop_id": prop_id,
            }
            if event.action in {"pickup", "equip", "attach"}:
                socket_id = event.socket_id or "right_hand"
                payload["socket_id"] = socket_id
                current_sockets[prop_id] = (event.actor_id, socket_id)
                name = "prop.picked_up"
            elif event.action == "handover":
                _, giver_socket = current_sockets.get(
                    prop_id, (event.actor_id, "right_hand")
                )
                payload["socket_id"] = giver_socket
                payload["to_actor_id"] = event.target_actor_id or ""
                payload["to_socket_id"] = event.socket_id or "right_hand"
                current_sockets[prop_id] = (
                    event.target_actor_id or "",
                    event.socket_id or "right_hand",
                )
                name = "prop.handed_over"
            elif event.action == "drop":
                current_sockets.pop(prop_id, None)
                name = "prop.released"
            else:
                continue
            interaction_events.append(
                TimelineEvent(
                    id=f"{interaction.id}_{event.id}",
                    time_seconds=event.time_seconds,
                    name=name,
                    payload=payload,
                )
            )
    interaction_events.sort(key=lambda item: item.time_seconds)
    channels = sampled["channels"]
    assert isinstance(channels, dict)
    choreography_samples = [
        sample_choreography(
            choreography,
            request.time_seconds,
            request.previous_time_seconds,
        )
        for choreography in request.scene.choreographies
    ]
    choreography_channels = {
        f"actor.{actor_id}.{channel}": value
        for choreography_sample in choreography_samples
        for actor_id, actor_sample in choreography_sample.actor_samples.items()
        for channel, value in actor_sample.channels.items()
    }
    # Explicit timeline channels retain precedence over reusable choreography.
    channels = {**choreography_channels, **channels}
    shared = {
        key: value
        for key, value in channels.items()
        if key in {"root.x", "root.y"} or key.startswith("joint.")
    }
    applied: dict[str, dict[str, float]] = {}
    characters: list[ScenePreviewCharacter] = []
    held_props: dict[str, tuple[str, str]] = {}
    held_prop_grips: dict[str, str] = {}
    handover_attachments: dict[str, PropAttachment] = {}
    scene_characters = {
        item.definition.id: item for item in request.scene.characters
    }
    scene_prop_definitions = {
        prop_id: definition
        for character in request.scene.characters
        for prop_id, definition in character.prop_definitions.items()
    }
    scene_prop_definitions.update(
        {item.definition.id: item.definition for item in request.scene.loose_props}
    )
    for event in sorted(interaction_events, key=lambda item: item.time_seconds):
        if event.time_seconds > request.time_seconds:
            break
        if event.name not in {"prop.picked_up", "prop.released", "prop.thrown", "prop.handed_over"}:
            continue
        actor_id = str(event.payload.get("actor_id", ""))
        prop_id = str(event.payload.get("prop_id", ""))
        socket_id = str(event.payload.get("socket_id", "hand_r"))
        if event.name == "prop.picked_up":
            held_props[prop_id] = (actor_id, socket_id)
            grip_pose_id = str(event.payload.get("grip_pose_id", ""))
            if grip_pose_id:
                held_prop_grips[prop_id] = grip_pose_id
        elif event.name == "prop.handed_over":
            giver_id = held_props.get(prop_id, (actor_id, socket_id))[0]
            giver = scene_characters.get(giver_id)
            receiver_id = str(event.payload.get("to_actor_id", ""))
            receiver = scene_characters.get(receiver_id)
            receiver_socket_id = str(
                event.payload.get("to_socket_id", "right_hand")
            )
            receiver_grip_id = str(event.payload.get("to_grip_pose_id", "")) or None
            if giver is None or receiver is None:
                raise ValueError(
                    f"Prop handover '{prop_id}' references a character missing "
                    "from the rendered scene."
                )
            handover_attachments[prop_id] = _handover_attachment(
                giver=giver,
                receiver=receiver,
                prop_id=prop_id,
                giver_socket_id=socket_id,
                receiver_socket_id=receiver_socket_id,
                giver_grip_pose_id=held_prop_grips.get(prop_id),
                receiver_grip_pose_id=receiver_grip_id,
                giver_attachment_override=handover_attachments.get(prop_id),
                timeline=request.timeline,
                time_seconds=event.time_seconds,
            )
            held_props[prop_id] = (receiver_id, receiver_socket_id)
            if receiver_grip_id:
                held_prop_grips[prop_id] = receiver_grip_id
            else:
                held_prop_grips.pop(prop_id, None)
        else:
            held_props.pop(prop_id, None)
            held_prop_grips.pop(prop_id, None)

    held_props_by_actor: dict[str, list[str]] = {}
    for prop_id, (actor_id, _) in held_props.items():
        held_props_by_actor.setdefault(actor_id, []).append(prop_id)

    for character in request.scene.characters:
        prefix = f"actor.{character.definition.id}."
        actor_channels = {
            key.removeprefix(prefix): value
            for key, value in channels.items()
            if key.startswith(prefix)
        }
        merged_channels = {**shared, **actor_channels}
        mapped_pose = rig_pose_from_channels(merged_channels)
        position = Vec2(
            x=actor_channels.get("position.x", character.position.x),
            y=actor_channels.get("position.y", character.position.y),
        )
        facing_value = actor_channels.get("facing")
        facing = (
            ("left" if facing_value < 0 else "right")
            if facing_value is not None
            else character.facing
        )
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
        animated_constraints = []
        configured_constraint_ids = set()
        for constraint in character.ik_constraints:
            configured_constraint_ids.add(constraint.id)
            animated_constraints.append(
                constraint.model_copy(
                    update={
                        "target": Vec2(
                            x=actor_channels.get(
                                f"ik.{constraint.id}.x", constraint.target.x
                            ),
                            y=actor_channels.get(
                                f"ik.{constraint.id}.y", constraint.target.y
                            ),
                        )
                    }
                )
            )
        segments = {segment.id: segment for segment in character.rig.segments}
        evaluated_segments = {
            segment.id: segment for segment in evaluate_rig(character.rig, pose)
        }
        for socket in character.rig.sockets:
            reach_id = f"director_{socket.id}"
            if (
                reach_id in configured_constraint_ids
                or f"ik.{reach_id}.x" not in actor_channels
                or f"ik.{reach_id}.y" not in actor_channels
            ):
                continue
            end_segment = segments[socket.segment_id]
            mid_segment = segments.get(end_segment.parent_id)
            root_segment = (
                segments.get(mid_segment.parent_id) if mid_segment is not None else None
            )
            if mid_segment is None or root_segment is None:
                continue
            animated_constraints.append(
                IKConstraint(
                    id=reach_id,
                    root_segment_id=root_segment.id,
                    mid_segment_id=mid_segment.id,
                    target=Vec2(
                        x=evaluated_segments[mid_segment.id].end.x
                        + actor_channels[f"ik.{reach_id}.x"],
                        y=evaluated_segments[mid_segment.id].end.y
                        + actor_channels[f"ik.{reach_id}.y"],
                    ),
                )
            )
        held_prop_ids = set(held_props)
        base_attachments = [
            attachment
            for attachment in character.prop_attachments
            if attachment.prop_id not in held_prop_ids
        ]
        dynamic_attachments = [
            handover_attachments.get(prop_id)
            or next(
                (
                    attachment
                    for attachment in character.prop_attachments
                    if attachment.prop_id == prop_id
                    and attachment.socket_id == socket_id
                ),
                PropAttachment(prop_id=prop_id, socket_id=socket_id),
            )
            for prop_id, (owner_id, socket_id) in held_props.items()
            if owner_id == character.definition.id
            and prop_id in scene_prop_definitions
        ]
        owned_prop_definitions = {
            prop_id: scene_prop_definitions[prop_id]
            for prop_id, (owner_id, _) in held_props.items()
            if owner_id == character.definition.id and prop_id in scene_prop_definitions
        }
        active_grips = dict(character.grip_poses)
        for prop_id, (owner_id, socket_id) in held_props.items():
            grip_pose_id = held_prop_grips.get(prop_id)
            if owner_id != character.definition.id or not grip_pose_id:
                continue
            selected_grip = next(
                (
                    grip
                    for grip in (
                        *character.grip_pose_library.values(),
                        *character.grip_poses.values(),
                    )
                    if grip.id == grip_pose_id
                ),
                None,
            )
            if selected_grip is None:
                raise ValueError(
                    f"Character '{owner_id}' has no grip pose '{grip_pose_id}'"
                )
            active_grips[socket_id] = selected_grip
        characters.append(
            character.model_copy(
                update={
                    "prop_attachments": [*base_attachments, *dynamic_attachments],
                    "prop_definitions": {
                        **character.prop_definitions,
                        **owned_prop_definitions,
                    },
                    "grip_poses": active_grips,
                    "position": position,
                    "facing": facing,
                    "pose": pose,
                    "mouth_open": actor_channels.get("face.mouth_open", 0.0),
                    "mouth_round": actor_channels.get("face.mouth_round", 0.0),
                    "mouth_width": actor_channels.get("face.mouth_width", 0.7),
                    "ik_constraints": animated_constraints,
                }
            )
        )
        applied[character.definition.id] = merged_channels

    pickup_positions: dict[str, Vec2] = {}
    frame_character_by_id = {
        item.definition.id: item for item in characters
    }
    for event in interaction_events:
        if event.name != "prop.picked_up":
            continue
        start_time = event.payload.get("pickup_start_time")
        duration = float(event.payload.get("pickup_duration", 0.0))
        if start_time is None or duration <= 0:
            continue
        start_time = float(start_time)
        if not start_time <= request.time_seconds < event.time_seconds:
            continue
        actor_id = str(event.payload.get("actor_id", ""))
        socket_id = str(event.payload.get("socket_id", "right_hand"))
        character = frame_character_by_id.get(actor_id)
        if character is None:
            continue
        sockets = {
            socket.id: socket
            for socket in evaluate_sockets(
                character.rig,
                apply_ik_constraints(
                    character.rig, character.pose, character.ik_constraints
                ),
            )
        }
        socket = sockets.get(socket_id)
        if socket is None:
            continue
        is_left = character.facing == "left"
        hand_position = Vec2(
            x=character.position.x + (-socket.position.x if is_left else socket.position.x),
            y=character.position.y + socket.position.y,
        )
        progress = min(1.0, max(0.0, (request.time_seconds - start_time) / duration))
        eased = progress * progress * (3.0 - 2.0 * progress)
        prop_id = str(event.payload.get("prop_id", ""))
        pickup_positions[prop_id] = Vec2(
            x=hand_position.x,
            y=hand_position.y,
        )
        pickup_positions[f"{prop_id}.__progress"] = Vec2(x=eased, y=0.0)

    throw_offsets: dict[str, Vec2] = {}
    character_by_id = {
        item.definition.id: item for item in request.scene.characters
    }
    for event in sorted(interaction_events, key=lambda item: item.time_seconds):
        if (
            event.name != "prop.thrown"
            or event.time_seconds > request.time_seconds
            or not event.payload.get("socket_origin", False)
        ):
            continue
        actor_id = str(event.payload.get("actor_id", ""))
        socket_id = str(event.payload.get("socket_id", "right_hand"))
        character = character_by_id.get(actor_id)
        if character is None:
            continue
        release_sample = sample_timeline(
            request.timeline, event.time_seconds, -1.0
        )
        release_channels = release_sample["channels"]
        assert isinstance(release_channels, dict)
        prefix = f"actor.{actor_id}."
        actor_channels = {
            key.removeprefix(prefix): value
            for key, value in release_channels.items()
            if key.startswith(prefix)
        }
        release_position = Vec2(
            x=actor_channels.get("position.x", character.position.x),
            y=actor_channels.get("position.y", character.position.y),
        )
        mapped_release_pose = rig_pose_from_channels(actor_channels)
        release_pose = RigPose(
            root_position=Vec2(
                x=character.pose.root_position.x + mapped_release_pose.root_position.x,
                y=character.pose.root_position.y + mapped_release_pose.root_position.y,
            ),
            angle_overrides={
                **character.pose.angle_overrides,
                **mapped_release_pose.angle_overrides,
            },
        )
        release_constraints = [
            constraint.model_copy(
                update={
                    "target": Vec2(
                        x=actor_channels.get(
                            f"ik.{constraint.id}.x", constraint.target.x
                        ),
                        y=actor_channels.get(
                            f"ik.{constraint.id}.y", constraint.target.y
                        ),
                    )
                }
            )
            for constraint in character.ik_constraints
        ]
        release_pose = apply_ik_constraints(
            character.rig, release_pose, release_constraints
        )
        sockets = {
            socket.id: socket
            for socket in evaluate_sockets(character.rig, release_pose)
        }
        socket = sockets.get(socket_id)
        if socket is None:
            continue
        facing = actor_channels.get("facing")
        is_left = (
            facing < 0
            if facing is not None
            else character.facing == "left"
        )
        socket_world = Vec2(
            x=release_position.x + (-socket.position.x if is_left else socket.position.x),
            y=release_position.y + socket.position.y,
        )
        throw_offsets[str(event.payload.get("prop_id", ""))] = Vec2(
            x=socket_world.x - release_position.x,
            y=socket_world.y - release_position.y,
        )

    loose_props = []
    for prop in request.scene.loose_props:
        prop_id = prop.definition.id
        if prop_id in held_props:
            continue
        offset = throw_offsets.get(prop_id, Vec2())
        prop_position = Vec2(
            x=channels.get(f"prop.{prop_id}.position.x", prop.position.x) + offset.x,
            y=channels.get(f"prop.{prop_id}.position.y", prop.position.y) + offset.y,
        )
        if prop_id in pickup_positions:
            target = pickup_positions[prop_id]
            progress = pickup_positions[f"{prop_id}.__progress"].x
            prop_position = Vec2(
                x=prop.position.x + (target.x - prop.position.x) * progress,
                y=prop.position.y + (target.y - prop.position.y) * progress,
            )
        if request.scene.ground_y is not None:
            landing_center_y = request.scene.ground_y - prop.definition.height / 2
            prop_position = Vec2(
                x=prop_position.x,
                y=min(prop_position.y, landing_center_y),
            )
        loose_props.append(
            prop.model_copy(
                update={
                    "position": prop_position,
                    "angle_degrees": channels.get(
                        f"prop.{prop_id}.angle", prop.angle_degrees
                    ),
                }
            )
        )

    frame_scene = request.scene.model_copy(
        update={
            "loose_props": loose_props,
            "characters": characters,
            "camera_x": request.scene.camera_x + channels.get("camera.x", 0.0),
            "camera_y": request.scene.camera_y + channels.get("camera.y", 0.0),
            "camera_zoom": channels.get("camera.zoom", request.scene.camera_zoom),
            "camera_mode": (
                "manual"
                if any(
                    channel in channels
                    for channel in ("camera.x", "camera.y", "camera.zoom")
                )
                else request.scene.camera_mode
            ),
        }
    )
    camera_x, camera_y, camera_zoom = resolve_camera_framing(frame_scene)
    target_camera_x, target_camera_y, target_camera_zoom = (
        camera_x,
        camera_y,
        camera_zoom,
    )
    if (
        not _camera_disabled()
        and frame_scene.camera_mode != "manual"
        and request.previous_camera is not None
        and 0 <= request.previous_time_seconds < request.time_seconds
        and request.camera_smoothing_seconds > 0
    ):
        elapsed = request.time_seconds - request.previous_time_seconds
        alpha = 1.0 - exp(
            -elapsed / request.camera_smoothing_seconds
        )
        previous = request.previous_camera
        dead_x = frame_scene.width * request.camera_dead_zone / previous.zoom
        dead_y = frame_scene.height * request.camera_dead_zone / previous.zoom
        delta_x = camera_x - previous.x
        delta_y = camera_y - previous.y
        if abs(delta_x) <= dead_x:
            camera_x = previous.x
        else:
            camera_x = previous.x + (delta_x - (dead_x if delta_x > 0 else -dead_x)) * alpha
        if abs(delta_y) <= dead_y:
            camera_y = previous.y
        else:
            camera_y = previous.y + (delta_y - (dead_y if delta_y > 0 else -dead_y)) * alpha
        smoothed_zoom = previous.zoom + (camera_zoom - previous.zoom) * alpha
        # Zooming out is a safety correction: delaying it can crop actors when
        # the cast spreads. Zooming back in remains eased for a calmer regroup.
        camera_zoom = min(camera_zoom, smoothed_zoom)
        if target_camera_zoom < previous.zoom:
            # A wider view is only safe if its center also follows the new cast
            # bounds; otherwise the previous center can still crop an actor.
            camera_x = target_camera_x
            camera_y = target_camera_y
        frame_scene = frame_scene.model_copy(
            update={
                "camera_x": camera_x,
                "camera_y": camera_y,
                "camera_zoom": camera_zoom,
                "camera_mode": "manual",
            }
        )
    camera_x, camera_y, camera_zoom = resolve_camera_framing(frame_scene)
    if charai_svg is None and frame_scene.charai_characters:
        charai_svg = render_charai_svg_frames(
            frame_scene.charai_characters,
            [request.time_seconds],
            duration_seconds=request.timeline.duration_seconds,
            width=frame_scene.width,
            ground_y=(
                frame_scene.ground_y
                if frame_scene.ground_y is not None
                else 560.0
            ),
            props=frame_scene.charai_props,
        )[0]

    result: dict[str, object] = {
        "scene_id": request.scene.id,
        "timeline_id": request.timeline.id,
        "time_seconds": request.time_seconds,
        "channels_by_character": applied,
        "character_positions": {
            character.definition.id: character.position.model_dump()
            for character in frame_scene.characters
        },
        "held_props_by_actor": held_props_by_actor,
        "loose_prop_positions": {
            prop.definition.id: prop.position.model_dump()
            for prop in frame_scene.loose_props
        },
        "camera_x": frame_scene.camera_x,
        "camera_state": {
            "x": camera_x,
            "y": camera_y,
            "zoom": camera_zoom,
        },
        "camera_viewport": camera_viewport_bounds(frame_scene),
        "events": sampled["events"],
        "choreography_samples": [
            {
                "id": choreography.id,
                "time_seconds": sample.time_seconds,
                "active_contact_ids": sample.active_contact_ids,
                "marker_events": sample.marker_events,
                "actors": {
                    actor_id: {
                        "time_seconds": actor_sample.time_seconds,
                        "phase_id": actor_sample.phase_id,
                        "active_contact_ids": actor_sample.active_contact_ids,
                        "marker_ids": actor_sample.marker_ids,
                    }
                    for actor_id, actor_sample in sample.actor_samples.items()
                },
            }
            for choreography, sample in zip(
                request.scene.choreographies, choreography_samples, strict=True
            )
        ],
        "prop_interaction_events": [
            {
                "id": event.id,
                "prop_id": interaction.prop_id,
                "time_seconds": event.time_seconds,
                "action": event.action,
                "actor_id": event.actor_id,
                "target_actor_id": event.target_actor_id,
                "socket_id": event.socket_id,
            }
            for interaction in request.scene.prop_interactions
            for event in interaction.events
        ],
        "svg": render_scene_svg(
            frame_scene,
            environment_channels=channels,
            charai_svg=charai_svg,
            time_seconds=(
                request.time_seconds
                if caption_time_seconds is None
                else caption_time_seconds
            ),
        ),
    }
    if request.include_collision_report:
        from storyrig.render.visual_qa import (
            analyze_scene_collisions,
            choreography_contact_exclusions,
        )

        ignored_pairs = (
            choreography_contact_exclusions(
                request.choreography,
                {
                    character.definition.id: character.rig
                    for character in frame_scene.characters
                },
                request.time_seconds,
            )
            if request.choreography is not None
            else None
        )
        result["collision_report"] = analyze_scene_collisions(
            frame_scene, ignored_pairs=ignored_pairs
        ).model_dump()
    return result


def render_scene_sequence(request: SceneRenderRequest) -> dict[str, object]:
    """Render a complete timeline as a deterministic, timestamped SVG sequence."""
    frames: list[dict[str, object]] = []
    previous_time = -1.0
    previous_camera: CameraState | None = None
    absolute_frame_times = [
        request.timeline_offset_seconds + time_seconds
        for time_seconds in request.frame_times
    ]
    charai_frames = (
        render_charai_svg_frames(
            request.scene.charai_characters,
            absolute_frame_times,
            duration_seconds=request.timeline.duration_seconds,
            width=request.scene.width,
            ground_y=(
                request.scene.ground_y
                if request.scene.ground_y is not None
                else 560.0
            ),
            props=request.scene.charai_props,
        )
        if request.scene.charai_characters
        else []
    )
    for index, time_seconds in enumerate(request.frame_times):
        frame = render_scene_frame(
            SceneFrameRequest(
                scene=request.scene,
                timeline=request.timeline,
                time_seconds=request.timeline_offset_seconds + time_seconds,
                previous_time_seconds=(
                    request.timeline_offset_seconds + previous_time
                    if previous_time >= 0 else -1
                ),
                previous_camera=previous_camera,
                camera_smoothing_seconds=0.35,
                camera_dead_zone=0.06,
            ),
            charai_svg=charai_frames[index] if charai_frames else None,
            caption_time_seconds=time_seconds,
        )
        camera_state = frame.get("camera_state")
        previous_camera = (
            CameraState.model_validate(camera_state)
            if isinstance(camera_state, dict)
            else None
        )
        frames.append(
            {
                "index": index,
                "time_seconds": time_seconds,
                "events": frame["events"],
                "camera_state": camera_state,
                "svg": frame["svg"],
            }
        )
        previous_time = time_seconds

    return {
        "scene_id": request.scene.id,
        "timeline_id": request.timeline.id,
        "output_format": "svg_sequence",
        "fps": request.fps,
        "duration_seconds": request.duration_seconds,
        "frame_count": len(frames),
        "width": request.scene.width,
        "height": request.scene.height,
        "frames": frames,
    }
