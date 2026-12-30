from __future__ import annotations

import pytest

from storyrig.animation.timeline import AnimationTimeline
from storyrig.render.charai_renderer import CharAIRenderCharacter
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


def test_profile_scales_charai_positions_with_scene_width_without_mutating_source():
    source_scene = ScenePreviewRequest(
        id="charai-wide",
        title="CharAI wide scene",
        width=1280,
        height=720,
        charai_characters=[
            CharAIRenderCharacter(
                id="hero", form="skin", base_character="kai", x=1040
            )
        ],
    )
    request = SceneRenderRequest(
        scene=source_scene,
        timeline=AnimationTimeline(id="charai-wide-timeline", duration_seconds=2),
    )

    profiled, _ = apply_render_profile([request], "draft")

    assert profiled[0].scene.width == 640
    assert profiled[0].scene.charai_characters[0].x == 520
    assert request.scene.width == 1280
    assert request.scene.charai_characters[0].x == 1040


def test_profile_scaled_charai_positions_pass_scene_bounds_validation():
    request = SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="charai-edge",
            title="CharAI edge scene",
            width=1280,
            height=720,
            charai_characters=[
                CharAIRenderCharacter(
                    id="hero", form="skin", base_character="kai", x=1280
                )
            ],
        ),
        timeline=AnimationTimeline(id="charai-edge-timeline", duration_seconds=2),
    )

    profiled, _ = apply_render_profile([request], "draft")

    assert profiled[0].scene.charai_characters[0].x == profiled[0].scene.width

def test_profile_scales_camera_and_environment_geometry_without_mutating_source():
    from storyrig.render.scene_svg import EnvironmentLayer, EnvironmentShape

    scene = ScenePreviewRequest(
        id="scaled-scene",
        title="Scaled scene",
        width=1280,
        height=720,
        camera_x=120,
        camera_y=360,
        environment_layers=[
            EnvironmentLayer(
                id="foreground",
                shapes=[EnvironmentShape(kind="rect", x=100, y=200, width=300, height=80)],
            )
        ],
    )
    request = SceneRenderRequest(
        scene=scene,
        timeline=AnimationTimeline(id="scaled-timeline", duration_seconds=2),
    )

    profiled, _ = apply_render_profile([request], "draft")
    scaled = profiled[0].scene

    assert (scaled.width, scaled.height) == (640, 360)
    assert (scaled.camera_x, scaled.camera_y) == (60, 180)
    shape = scaled.environment_layers[0].shapes[0]
    assert (shape.x, shape.y, shape.width, shape.height) == (50, 100, 150, 40)
    assert (scene.width, scene.height) == (1280, 720)


def test_charai_actor_size_stays_in_logical_stage_units_at_draft_resolution():
    from storyrig.render.charai_renderer import _build_film_script

    character = CharAIRenderCharacter(
        id="hero", form="skin", base_character="kai", x=320
    )

    draft = _build_film_script(
        [character], duration_seconds=2, width=640, ground_y=280
    )
    source = _build_film_script(
        [character], duration_seconds=2, width=1280, ground_y=560
    )

    assert "stage width=1280 ground=280.000 scale=68" in draft
    assert "stage width=1280 ground=560.000 scale=68" in source
    assert "actor Actor0 = skin hero at 640" in draft
    assert "actor Actor0 = skin hero at 320" in source



def test_production_render_submission_defaults_to_standard_quality():
    from storyrig.api.render_jobs import ProductionRenderJobSubmission

    submission = ProductionRenderJobSubmission(story_id="quality-default")
    assert submission.render_profile == "standard"
