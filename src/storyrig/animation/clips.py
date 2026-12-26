from __future__ import annotations

import math

from typing import Annotated

from pydantic import BaseModel, Field, model_validator

from storyrig.core.compat import StringEnum
from storyrig.core.models import Vec2
from storyrig.core.rig import RigPose


class MotionKeyframe(BaseModel):
    time_seconds: Annotated[float, Field(ge=0)]
    value: float


class AnimationTrack(BaseModel):
    channel: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_.:-]+$")
    keyframes: list[MotionKeyframe] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_keyframe_order(self) -> AnimationTrack:
        times = [keyframe.time_seconds for keyframe in self.keyframes]
        if times != sorted(set(times)):
            raise ValueError("Track keyframe times must be strictly increasing")
        return self


class MotionClip(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    duration_seconds: Annotated[float, Field(gt=0, le=600)]
    tracks: list[AnimationTrack] = Field(min_length=1)
    loop: bool = False

    @model_validator(mode="after")
    def validate_tracks(self) -> MotionClip:
        channels = [track.channel for track in self.tracks]
        if len(channels) != len(set(channels)):
            raise ValueError("Motion clip track channels must be unique")
        for track in self.tracks:
            if track.keyframes[0].time_seconds != 0:
                raise ValueError("Every motion track must start at time zero")
            last_keyframe = track.keyframes[-1]
            if last_keyframe.time_seconds > self.duration_seconds:
                # Float arithmetic and serialized timestamps can differ by a
                # few ULPs at the clip boundary. Snap only that tiny overflow
                # to the exact duration; materially out-of-range animation is
                # still rejected.
                if math.isclose(
                    last_keyframe.time_seconds,
                    self.duration_seconds,
                    rel_tol=0.0,
                    abs_tol=1e-6,
                ):
                    last_keyframe.time_seconds = self.duration_seconds
                else:
                    raise ValueError("Track keyframes cannot exceed clip duration")
        return self


class BlendMode(StringEnum):
    OVERRIDE = "override"
    ADDITIVE = "additive"


class AnimationLayer(BaseModel):
    clip: MotionClip
    time_seconds: float = 0
    weight: Annotated[float, Field(ge=0, le=1)] = 1
    mode: BlendMode = BlendMode.OVERRIDE


class ClipSampleRequest(BaseModel):
    clip: MotionClip
    time_seconds: float = 0


def sample_clip(clip: MotionClip, time_seconds: float) -> dict[str, float]:
    """Sample all tracks with linear interpolation and optional looping."""
    if clip.loop:
        sample_time = time_seconds % clip.duration_seconds
    else:
        sample_time = min(max(time_seconds, 0), clip.duration_seconds)

    sampled: dict[str, float] = {}
    for track in clip.tracks:
        frames = track.keyframes
        if sample_time <= frames[0].time_seconds:
            sampled[track.channel] = frames[0].value
            continue
        if sample_time >= frames[-1].time_seconds:
            sampled[track.channel] = frames[-1].value
            continue

        for index in range(len(frames) - 1):
            left, right = frames[index], frames[index + 1]
            if left.time_seconds <= sample_time <= right.time_seconds:
                span = right.time_seconds - left.time_seconds
                progress = (sample_time - left.time_seconds) / span
                sampled[track.channel] = left.value + (
                    right.value - left.value
                ) * progress
                break

    return sampled


def blend_samples(samples: list[tuple[dict[str, float], float]]) -> dict[str, float]:
    """Blend independent clip samples using normalized per-channel weights."""
    if not samples:
        raise ValueError("At least one clip sample is required")
    if any(weight < 0 or weight > 1 for _, weight in samples):
        raise ValueError("Blend weights must be between zero and one")

    channels = sorted({channel for values, _ in samples for channel in values})
    blended: dict[str, float] = {}
    for channel in channels:
        contributors = [
            (values[channel], weight)
            for values, weight in samples
            if channel in values and weight > 0
        ]
        total_weight = sum(weight for _, weight in contributors)
        if total_weight:
            blended[channel] = sum(
                value * weight for value, weight in contributors
            ) / total_weight
    return blended


def evaluate_layers(
    layers: list[AnimationLayer],
    base_channels: dict[str, float] | None = None,
) -> dict[str, float]:
    """Apply ordered override and additive layers over an optional base pose."""
    result = dict(base_channels or {})
    for layer in layers:
        if layer.weight == 0:
            continue
        values = sample_clip(layer.clip, layer.time_seconds)
        for channel, value in values.items():
            current = result.get(channel, 0.0)
            if layer.mode == BlendMode.ADDITIVE:
                result[channel] = current + value * layer.weight
            else:
                result[channel] = current + (value - current) * layer.weight
    return result


def rig_pose_from_channels(channels: dict[str, float]) -> RigPose:
    """Map animation channels to the rig's root translation and joint rotations."""
    return RigPose(
        root_position=Vec2(
            x=channels.get("root.x", 0.0),
            y=channels.get("root.y", 0.0),
        ),
        angle_overrides={
            channel.removeprefix("joint."): value
            for channel, value in channels.items()
            if channel.startswith("joint.") and len(channel) > len("joint.")
        },
    )
