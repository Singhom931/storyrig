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
        width = max(320, round(source_width * scale))
        height = max(180, round(source_height * scale))
        scene = request.scene.model_copy(update={"width": width, "height": height})
        profiled.append(request.model_copy(update={"scene": scene, "fps": fps}))
    return profiled, fps
