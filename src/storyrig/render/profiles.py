from __future__ import annotations

from typing import Literal

from storyrig.render.scene_svg import SceneRenderRequest

RenderProfileName = Literal["source", "draft", "standard", "high"]

_PROFILE_SETTINGS: dict[str, tuple[int | None, int]] = {
    "source": (None, 24),
    "draft": (360, 12),
    "standard": (720, 24),
    "high": (1080, 30),
}


def apply_render_profile(
    requests: list[SceneRenderRequest],
    profile: RenderProfileName | str = "source",
) -> tuple[list[SceneRenderRequest], int]:
    """Apply a consistent output profile while preserving each scene's aspect ratio.

    ``source`` keeps authored dimensions and uses the established 24 fps default.
    Other profiles target a vertical resolution and scale each scene proportionally.
    """
    if profile not in _PROFILE_SETTINGS:
        raise ValueError(
            "Unknown render profile. Choose source, draft, standard, or high."
        )
    target_height, fps = _PROFILE_SETTINGS[profile]
    if target_height is None:
        return list(requests), fps

    profiled: list[SceneRenderRequest] = []
    for request in requests:
        source_width = request.scene.width
        source_height = request.scene.height
        scale = target_height / source_height
        scale = min(scale, 7680 / source_width, 4320 / source_height)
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
        # Character positions are expressed in scene-space pixels. Keep them in
        # sync with the resized CharAI stage, otherwise a valid source position
        # can fall outside a draft/standard/high render canvas.
        x_scale = width / source_width
        charai_characters = [
            character.model_copy(update={"x": round(character.x * x_scale, 3)})
            for character in request.scene.charai_characters
        ]
        scene = request.scene.model_copy(
            update={
                "width": width,
                "height": height,
                "charai_characters": charai_characters,
            }
        )
        profiled.append(request.model_copy(update={"scene": scene, "fps": fps}))
    return profiled, fps
