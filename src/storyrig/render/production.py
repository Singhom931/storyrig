from __future__ import annotations

from storyrig.core.production import (
    ProductionManifest,
    extract_production_scene_timeline,
)
from storyrig.render.scene_svg import ScenePreviewRequest, SceneRenderRequest


def build_production_render_requests(
    manifest: ProductionManifest,
    scene_requests: dict[str, ScenePreviewRequest],
    *,
    fps: int = 24,
    max_frames_per_scene: int = 600,
) -> list[SceneRenderRequest]:
    """Prepare validated, scene-local render requests in production order.

    The caller supplies the visual composition for each scene; this function binds
    those compositions to the approved manifest's authoritative timelines and order.
    """
    expected_ids = {scene.scene_id for scene in manifest.scenes}
    supplied_ids = set(scene_requests)
    missing = sorted(expected_ids - supplied_ids)
    unexpected = sorted(supplied_ids - expected_ids)
    if missing or unexpected:
        details = []
        if missing:
            details.append(f"Missing scene compositions: {', '.join(missing)}.")
        if unexpected:
            details.append(f"Unknown scene compositions: {', '.join(unexpected)}.")
        raise ValueError(" ".join(details))

    requests: list[SceneRenderRequest] = []
    for scene in manifest.scenes:
        composition = scene_requests[scene.scene_id]
        if composition.id != scene.scene_id:
            raise ValueError(
                f"Scene composition key '{scene.scene_id}' must match "
                f"its scene id '{composition.id}'."
            )
        timeline = extract_production_scene_timeline(manifest, scene.scene_id)
        requests.append(
            SceneRenderRequest(
                scene=composition,
                timeline=timeline,
                fps=fps,
                max_frames=max_frames_per_scene,
            )
        )
    return requests
