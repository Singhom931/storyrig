"""Bounded, deterministic contact sheets for reviewing animated scenes."""

from __future__ import annotations

import io
from collections.abc import Callable
from math import ceil, isfinite

from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field, model_validator

from storyrig.animation.timeline import AnimationTimeline
from storyrig.render.scene_svg import (
    CameraState,
    SceneFrameRequest,
    ScenePreviewRequest,
    render_scene_frame,
)


class SceneContactSheetRequest(BaseModel):
    """Render a small set of timeline moments into one review image."""

    scene: ScenePreviewRequest
    timeline: AnimationTimeline
    sample_count: int = Field(default=8, ge=2, le=16)
    sample_times: list[float] = Field(default_factory=list, max_length=16)
    columns: int = Field(default=4, ge=1, le=4)
    thumbnail_width: int = Field(default=480, ge=240, le=640)

    @model_validator(mode="after")
    def validate_samples(self) -> SceneContactSheetRequest:
        if self.sample_times:
            if any(not isfinite(value) for value in self.sample_times):
                raise ValueError("sample_times must contain only finite timestamps")
            if any(
                value < 0 or value > self.timeline.duration_seconds
                for value in self.sample_times
            ):
                raise ValueError("sample_times must be within the timeline duration")
            if any(
                right <= left
                for left, right in zip(
                    self.sample_times, self.sample_times[1:], strict=False
                )
            ):
                raise ValueError("sample_times must be strictly increasing")
        elif self.timeline.duration_seconds <= 0:
            raise ValueError("timeline duration must be positive for automatic sampling")
        return self

    @property
    def resolved_sample_times(self) -> list[float]:
        if self.sample_times:
            return list(self.sample_times)
        duration = self.timeline.duration_seconds
        return [
            duration * index / (self.sample_count - 1)
            for index in range(self.sample_count)
        ]


class SceneContactSheetResult(BaseModel):
    """PNG bytes and timestamps represented in the contact sheet."""

    image_png: bytes
    sample_times: list[float]


def _event_label(events: list[object]) -> str:
    names = []
    for event in events:
        if isinstance(event, dict):
            name = str(event.get("name", "")).strip()
            if name:
                names.append(name)
    return ", ".join(names)


def render_scene_contact_sheet(
    request: SceneContactSheetRequest,
    *,
    rasterize: Callable[[str, int, int], Image.Image],
) -> SceneContactSheetResult:
    """Sample scene frames and compose a labeled sheet using a caller rasterizer.

    The rasterizer callback lets the API resolve registered local image assets and
    reuse its content-addressed PNG cache without teaching this renderer about paths.
    Output is capped to 16 frames, 640-pixel thumbnails, and four columns.
    """
    times = request.resolved_sample_times
    thumb_width = min(request.thumbnail_width, request.scene.width)
    thumb_height = max(1, round(thumb_width * request.scene.height / request.scene.width))
    tile_label_height = 30
    gap = 12
    columns = min(request.columns, len(times))
    rows = ceil(len(times) / columns)
    sheet_width = columns * thumb_width + (columns + 1) * gap
    sheet_height = rows * (thumb_height + tile_label_height) + (rows + 1) * gap
    sheet = Image.new("RGB", (sheet_width, sheet_height), "#E8EDF2")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    previous_time = -1.0
    previous_camera: CameraState | None = None

    for index, time_seconds in enumerate(times):
        frame = render_scene_frame(
            SceneFrameRequest(
                scene=request.scene,
                timeline=request.timeline,
                time_seconds=time_seconds,
                previous_time_seconds=previous_time,
                previous_camera=previous_camera,
            )
        )
        previous_time = time_seconds
        previous_camera = CameraState.model_validate(frame["camera_state"])
        image = rasterize(str(frame["svg"]), thumb_width, thumb_height).convert("RGB")

        column = index % columns
        row = index // columns
        left = gap + column * (thumb_width + gap)
        top = gap + row * (thumb_height + tile_label_height + gap)
        sheet.paste(image, (left, top))
        draw.rectangle(
            (left, top, left + thumb_width - 1, top + thumb_height - 1),
            outline="#AAB4BE",
            width=1,
        )
        label = f"{time_seconds:.2f}s"
        event_text = _event_label(frame.get("events", []))
        if event_text:
            label += f"  |  {event_text}"
        label = label.encode("ascii", "replace").decode("ascii")[:72]
        draw.text((left + 4, top + thumb_height + 8), label, fill="#202830", font=font)

    output = io.BytesIO()
    sheet.save(output, format="PNG", optimize=True)
    return SceneContactSheetResult(image_png=output.getvalue(), sample_times=times)
