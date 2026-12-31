from __future__ import annotations

import pytest
from PIL import Image

from storyrig.render.raster import rasterize_svg


@pytest.mark.parametrize(("width", "height"), [(640, 360), (1280, 720)])
@pytest.mark.parametrize(
    ("start_x", "destination_x", "facing"),
    [(0.30, 0.68, "right"), (0.72, 0.32, "left")],
)
def test_moving_charai_scene_cut_pixels_match_cpu_and_chromium(
    tmp_path, monkeypatch, width, height, start_x, destination_x, facing
) -> None:
    """Verify composed moving actors stay grounded and visually aligned across backends."""
    pytest.importorskip("playwright.sync_api")
    from storyrig.render.charai_renderer import (
        CharAIActionKeyframe,
        CharAIRenderCharacter,
        render_charai_svg_frames,
    )
    from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg

    ground_y = 560.0
    expected_ground = ground_y * height / 720.0
    character = CharAIRenderCharacter(
        id=f"scene_cut_{width}_{facing}",
        form="skin",
        base_character="kai",
        x=width * start_x,
        facing=facing,
        actions=[
            CharAIActionKeyframe(
                time_seconds=0.0,
                action=f"walk(to={width * destination_x:.0f}, speed=1.2)",
            )
        ],
    )
    times = (0.15, 1.0, 2.4)
    charai_frames = render_charai_svg_frames(
        [character],
        times,
        duration_seconds=3.0,
        width=width,
        ground_y=ground_y,
    )
    assert len(charai_frames) == len(times)

    scene = ScenePreviewRequest(
        id=f"moving_scene_cut_{width}_{facing}",
        title="Moving CharAI scene-cut parity",
        width=width,
        height=height,
        ground_y=ground_y,
        camera_mode="manual",
        camera_x=0,
        camera_y=height / 2,
        camera_zoom=1,
        charai_characters=[character],
    )
    background = (220, 232, 242)
    ground_tolerance = max(12.0, height * 0.025)
    bounds_tolerance = max(8, round(width * 0.01))

    for index, charai_svg in enumerate(charai_frames):
        raw = rasterize_svg(
            charai_svg,
            tmp_path / f"raw-{width}-{facing}-{index}",
            width=width,
            height=height,
        )
        with Image.open(raw.path) as source:
            raw_bounds = source.convert("RGBA").getchannel("A").getbbox()
        assert raw_bounds is not None, f"Actor disappeared in raw frame {index}"
        left, top, right, bottom = raw_bounds
        assert left > 0 and right < width, f"Actor clipped horizontally: {raw_bounds}"
        assert top > 0 and bottom < height, f"Actor clipped vertically: {raw_bounds}"
        assert abs(bottom - expected_ground) <= ground_tolerance, (
            f"Actor foot/ground mismatch in frame {index}: "
            f"bottom={bottom}, expected={expected_ground:.1f}"
        )

        composed_svg = render_scene_svg(scene, charai_svg=charai_svg)

        def actor_mask(
            backend: str, svg: str = composed_svg, frame_index: int = index
        ) -> Image.Image:
            monkeypatch.setenv("STORYRIG_RASTER_BACKEND", backend)
            rendered = rasterize_svg(
                svg,
                tmp_path / f"{backend}-{width}-{facing}-{frame_index}",
                width=width,
                height=height,
            )
            assert rendered.backend == backend
            with Image.open(rendered.path) as source:
                image = source.convert("RGB").copy()
            mask = Image.new("1", (width, height), 0)
            pixels = image.load()
            mask_pixels = mask.load()
            # The ground is excluded from silhouette comparison; raw CharAI
            # alpha bounds above independently verify foot-to-ground contact.
            for y in range(max(0, int(expected_ground) - 4)):
                for x in range(width):
                    if pixels[x, y] != background:
                        mask_pixels[x, y] = 1
            return mask

        cpu_mask = actor_mask("cpu")
        chromium_mask = actor_mask("chromium")
        cpu_bounds = cpu_mask.getbbox()
        chromium_bounds = chromium_mask.getbbox()
        assert cpu_bounds is not None and chromium_bounds is not None
        assert all(
            abs(cpu_edge - chromium_edge) <= bounds_tolerance
            for cpu_edge, chromium_edge in zip(cpu_bounds, chromium_bounds, strict=True)
        ), (
            f"Composed actor bounds diverged at {width}x{height}, frame {index}: "
            f"CPU={cpu_bounds}, Chromium={chromium_bounds}"
        )

        cpu_pixels = cpu_mask.getdata()
        chromium_pixels = chromium_mask.getdata()
        intersection = sum(
            1 for left_pixel, right_pixel in zip(cpu_pixels, chromium_pixels, strict=True)
            if left_pixel and right_pixel
        )
        union = sum(
            1 for left_pixel, right_pixel in zip(cpu_pixels, chromium_pixels, strict=True)
            if left_pixel or right_pixel
        )
        overlap = intersection / union if union else 0.0
        assert overlap >= 0.72, (
            f"Composed CPU/Chromium silhouette overlap was {overlap:.3f} "
            f"at {width}x{height}, frame {index}"
        )
