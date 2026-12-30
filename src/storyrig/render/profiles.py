from __future__ import annotations

from storyrig.core.models import Vec2
from storyrig.render.scene_svg import SceneRenderRequest

RenderProfileName = str

_PROFILE_SETTINGS: dict[str, tuple[int | None, int]] = {
    "source": (None, 24),
    "draft": (360, 12),
    "standard": (720, 24),
    "high": (1080, 30),
}


def _scale_scene(request: SceneRenderRequest, width: int, height: int) -> SceneRenderRequest:
    """Scale authored scene-space geometry into the profile output coordinate system.

    CharAI's actor X and ground coordinates are logical 1280x720 stage values;
    its renderer maps those internally from the output dimensions. Do not scale
    its logical ground_y or action destinations here.
    """
    source = request.scene
    sx = width / source.width
    sy = height / source.height

    layers = []
    for layer in source.environment_layers:
        shapes = []
        for shape in layer.shapes:
            points = [Vec2(x=point.x * sx, y=point.y * sy) for point in shape.points]
            shapes.append(shape.model_copy(update={
                "x": shape.x * sx,
                "y": shape.y * sy,
                "width": shape.width * sx,
                "height": shape.height * sy,
                "radius": shape.radius * min(sx, sy),
                "radius_x": shape.radius_x * sx,
                "radius_y": shape.radius_y * sy,
                "stroke_width": shape.stroke_width * min(sx, sy),
                "points": points,
            }))
        layers.append(layer.model_copy(update={"shapes": shapes}))

    loose_props = []
    for prop in source.loose_props:
        definition = prop.definition.model_copy(update={
            "width": prop.definition.width * sx,
            "height": prop.definition.height * sy,
        })
        loose_props.append(prop.model_copy(update={
            "definition": definition,
            "position": Vec2(x=prop.position.x * sx, y=prop.position.y * sy),
        }))

    characters = [
        character.model_copy(update={
            "position": Vec2(
                x=character.position.x * sx,
                y=character.position.y * sy,
            )
        })
        for character in source.characters
    ]
    charai_characters = [
        character.model_copy(update={"x": round(character.x * sx, 3)})
        for character in source.charai_characters
    ]

    scene = source.model_copy(update={
        "width": width,
        "height": height,
        "camera_x": source.camera_x * sx,
        "camera_y": source.camera_y * sy,
        "environment_layers": layers,
        "loose_props": loose_props,
        "characters": characters,
        "charai_characters": charai_characters,
    })
    return request.model_copy(update={"scene": scene})


def apply_render_profile(
    requests: list[SceneRenderRequest],
    profile: RenderProfileName = "source",
) -> tuple[list[SceneRenderRequest], int]:
    """Apply a render profile while preserving complete scene-space geometry."""
    if profile not in _PROFILE_SETTINGS:
        raise ValueError("Unknown render profile. Choose source, draft, standard, or high.")
    target_height, fps = _PROFILE_SETTINGS[profile]
    if target_height is None:
        return list(requests), fps

    profiled: list[SceneRenderRequest] = []
    for request in requests:
        source_width = request.scene.width
        source_height = request.scene.height
        scale = min(
            target_height / source_height,
            7680 / source_width,
            4320 / source_height,
        )
        width = round(source_width * scale)
        height = round(source_height * scale)
        if width < 320:
            width = 320
            height = round(source_height * width / source_width)
        if height < 180:
            height = 180
            width = round(source_width * height / source_height)
        if width > 7680 or height > 4320:
            cap = min(7680 / width, 4320 / height)
            width = round(width * cap)
            height = round(height * cap)
        scaled = _scale_scene(request, width, height)
        profiled.append(scaled.model_copy(update={"fps": fps}))
    return profiled, fps
