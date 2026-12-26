from __future__ import annotations

import pytest

from storyrig.animation.timeline import AnimationTimeline
from storyrig.render.profiles import apply_render_profile
from storyrig.render.scene_svg import ScenePreviewRequest, SceneRenderRequest


def make_requests():
    return [
        SceneRenderRequest(
            scene=ScenePreviewRequest(id="opening", title="Opening", width=640, height=360),
            timeline=AnimationTimeline(id="opening_timeline", duration_seconds=2),
        ),
        SceneRenderRequest(
            scene=ScenePreviewRequest(id="ending", title="Ending", width=1280, height=720),
            timeline=AnimationTimeline(id="ending_timeline", duration_seconds=2),
        ),
    ]


def test_source_profile_preserves_authored_dimensions_and_uses_default_fps():
    requests = make_requests()
    profiled, fps = apply_render_profile(requests, "source")
    assert fps == 24
    assert [(item.scene.width, item.scene.height) for item in profiled] == [
        (640, 360), (1280, 720)
    ]


@pytest.mark.parametrize(
    ("profile", "height", "fps", "widths"),
    [
        ("draft", 360, 12, [640, 640]),
        ("standard", 720, 24, [1280, 1280]),
        ("high", 1080, 30, [1920, 1920]),
    ],
)
def test_profiles_scale_all_scenes_consistently(profile, height, fps, widths):
    profiled, actual_fps = apply_render_profile(make_requests(), profile)
    assert actual_fps == fps
    assert [item.fps for item in profiled] == [fps, fps]
    assert [item.scene.height for item in profiled] == [height, height]
    assert [item.scene.width for item in profiled] == widths


def test_profile_preserves_non_wide_aspect_ratio():
    request = SceneRenderRequest(
        scene=ScenePreviewRequest(id="portrait", title="Portrait", width=720, height=1280),
        timeline=AnimationTimeline(id="portrait_timeline", duration_seconds=1),
    )
    profiled, _ = apply_render_profile([request], "draft")
    assert profiled[0].scene.width == 320
    assert profiled[0].scene.height == 569


def test_unknown_profile_is_rejected():
    with pytest.raises(ValueError, match="Unknown render profile"):
        apply_render_profile(make_requests(), "ultra")
