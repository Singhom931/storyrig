from __future__ import annotations

import io

import pytest
from PIL import Image

from storyrig.render.chromium_raster import _chromium_gpu_renderer
from storyrig.render.raster import rasterize_svg


def test_chromium_gpu_renderer_reports_nvidia_hardware() -> None:
    renderer, verified = _chromium_gpu_renderer(
        {
            "gpu": {
                "auxAttributes": {
                    "glRenderer": "ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 Laptop GPU)",
                    "glVendor": "Google Inc. (NVIDIA)",
                }
            }
        }
    )
    assert verified is True
    assert "NVIDIA" in renderer


@pytest.mark.parametrize(
    "renderer_name",
    ["Google SwiftShader", "llvmpipe (LLVM 18.1.0)", "Software Rasterizer"],
)
def test_chromium_gpu_renderer_rejects_software_renderers(renderer_name: str) -> None:
    renderer, verified = _chromium_gpu_renderer(
        {"gpu": {"auxAttributes": {"glRenderer": renderer_name}}}
    )
    assert verified is False
    assert renderer.startswith("software:")


def test_chromium_gpu_renderer_reports_unknown_or_other_hardware() -> None:
    renderer, verified = _chromium_gpu_renderer(
        {"gpu": {"auxAttributes": {"glRenderer": "ANGLE (Intel, Intel UHD Graphics)"}}}
    )
    assert verified is False
    assert "Intel" in renderer
    assert _chromium_gpu_renderer({}) == ("GPU details unavailable", False)


def test_chromium_rasterizes_nested_svg_camera_transform_and_floor(
    tmp_path, monkeypatch
) -> None:
    pytest.importorskip("playwright.sync_api")
    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "chromium")
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" width="320" height="180"
         viewBox="0 0 320 180">
      <g transform="translate(10 5)">
        <rect x="0" y="0" width="320" height="180" fill="#263445"/>
        <g transform="translate(40 15) scale(1.5)">
          <svg x="10" y="10" width="60" height="90" viewBox="0 0 60 90"
               preserveAspectRatio="xMidYMid meet">
            <rect x="10" y="5" width="30" height="70" rx="8" fill="#e85d4a"/>
          </svg>
        </g>
        <path d="M0 150 H320" stroke="#f5d76e" stroke-width="3"/>
      </g>
    </svg>
    """

    rendered = rasterize_svg(svg, tmp_path / "cache", width=320, height=180)
    assert rendered.renderer.startswith("Chromium")
    assert rendered.backend == "chromium"
    assert rendered.width == 320
    assert rendered.height == 180

    image = Image.open(io.BytesIO(rendered.path.read_bytes())).convert("RGBA")
    assert image.size == (320, 180)
    assert image.getpixel((85, 45))[:3] == (232, 93, 74)
    assert image.getpixel((100, 155))[:3] == (245, 215, 110)
    assert image.getpixel((319, 0))[3] == 0


def test_chromium_raster_cache_is_keyed_separately_from_cairosvg(
    tmp_path, monkeypatch
) -> None:
    pytest.importorskip("playwright.sync_api")
    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "chromium")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8">'
        '<circle cx="4" cy="4" r="3" fill="red"/></svg>'
    )
    first = rasterize_svg(svg, tmp_path / "cache", width=8, height=8)
    second = rasterize_svg(svg, tmp_path / "cache", width=8, height=8)
    assert first.sha256 == second.sha256
    assert first.cache_hit is False
    assert second.cache_hit is True
    assert second.renderer.startswith("Chromium")


def test_chromium_inlines_local_image_assets(tmp_path, monkeypatch) -> None:
    pytest.importorskip("playwright.sync_api")
    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "chromium")
    asset = Image.new("RGB", (4, 4), (25, 180, 90))
    asset_path = tmp_path / "character.png"
    asset.save(asset_path)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24">'
        f'<image x="4" y="4" width="16" height="16" href="{asset_path.as_uri()}"/>'
        "</svg>"
    )
    rendered = rasterize_svg(svg, tmp_path / "cache", width=24, height=24)
    image = Image.open(rendered.path).convert("RGBA")
    assert image.getpixel((10, 10))[:3] == (25, 180, 90)
    assert image.getpixel((1, 1))[3] == 0


def test_real_charai_actor_survives_chromium_production_rasterization(
    tmp_path, monkeypatch
) -> None:
    """Verify the real CharAI SVG survives the Chromium production raster path."""
    pytest.importorskip("playwright.sync_api")
    from storyrig.render.charai_renderer import (
        CharAIRenderCharacter,
        render_charai_svg_frames,
    )
    from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "chromium")
    character = CharAIRenderCharacter(
        id="chromium_visible_kai",
        form="skin",
        base_character="kai",
        x=640,
    )
    request = ScenePreviewRequest(
        id="real_charai_chromium",
        title="Real CharAI Chromium raster",
        width=1280,
        height=720,
        camera_mode="manual",
        camera_x=0,
        camera_y=360,
        camera_zoom=1,
        charai_characters=[character],
    )
    charai_svg = render_charai_svg_frames(
        [character], [0.0], duration_seconds=1.0, width=1280, ground_y=560
    )[0]
    # Isolate CharAI output from StoryRig scene composition.
    raw = rasterize_svg(
        charai_svg, tmp_path / "raw-charai-chromium-cache", width=1280, height=720
    )
    # The standalone layer is transparent. Count alpha-bearing pixels rather
    # than converting transparent pixels to black, which would falsely count
    # the entire canvas as visible.
    raw_image = Image.open(raw.path).convert("RGBA")
    raw_visible_pixels = sum(
        1
        for alpha in raw_image.getchannel("A").getdata()
        if alpha > 8
    )
    assert raw_visible_pixels > 500, (
        "CharAI standalone SVG is not visible in Chromium; "
        f"detected {raw_visible_pixels} non-background pixels."
    )

    svg = render_scene_svg(request, charai_svg=charai_svg)
    rendered = rasterize_svg(
        svg, tmp_path / "real-charai-chromium-cache", width=1280, height=720
    )
    image = Image.open(rendered.path).convert("RGB")
    background = (220, 232, 242)
    visible_pixels = sum(
        1
        for y in range(150, 680)
        for x in range(350, 930)
        if image.getpixel((x, y)) != background
    )
    assert rendered.renderer.startswith("Chromium")
    assert visible_pixels > 500, (
        "The bundled CharAI actor did not survive Chromium production rasterization."
    )



def test_real_charai_skin_survives_chromium_production_mp4_export(
    tmp_path, monkeypatch
) -> None:
    """Exercise real CharAI SVG through Chromium PNG rasterization and H.264."""
    import shutil
    import subprocess

    pytest.importorskip("playwright.sync_api")
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("FFmpeg is required for the production video integration test.")

    encoders = subprocess.run(
        [ffmpeg, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if "libx264" not in encoders:
        pytest.skip("The available FFmpeg build does not include libx264.")

    from storyrig.animation.timeline import AnimationTimeline
    from storyrig.render.charai_renderer import CharAIRenderCharacter
    from storyrig.render.scene_svg import ScenePreviewRequest, SceneRenderRequest
    from storyrig.render.video import export_scene_video

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "chromium")
    request = SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="real_charai_chromium_mp4",
            title="Real CharAI Chromium MP4 export",
            width=1280,
            height=720,
            camera_mode="manual",
            camera_x=0,
            camera_y=360,
            camera_zoom=1,
            charai_characters=[
                CharAIRenderCharacter(
                    id="chromium_mp4_kai",
                    form="skin",
                    base_character="kai",
                    x=640,
                )
            ],
        ),
        timeline=AnimationTimeline(
            id="real_charai_chromium_mp4_timeline", duration_seconds=1
        ),
        fps=2,
    )
    output = tmp_path / "real-charai-chromium.mp4"
    result = export_scene_video(
        request,
        output,
        cache_root=tmp_path / "real-charai-chromium-cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path=ffmpeg,
        max_bytes=20_000_000,
        timeout_seconds=90,
    )

    assert result["frame_count"] == 2
    assert result["raster_renderer"].startswith("Chromium")
    decoded = tmp_path / "real-charai-chromium-decoded.png"
    subprocess.run(
        [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(output), "-frames:v", "1", str(decoded),
        ],
        capture_output=True,
        check=True,
    )
    image = Image.open(decoded).convert("RGB")
    background = (220, 232, 242)
    visible_pixels = sum(
        1
        for y in range(150, 680)
        for x in range(350, 930)
        if image.getpixel((x, y)) != background
    )
    assert visible_pixels > 500, (
        "The bundled CharAI skin disappeared during Chromium production "
        "rasterization or MP4 encoding."
    )



@pytest.mark.parametrize(("width", "height"), [(640, 360), (1280, 720)])
@pytest.mark.parametrize(
    ("start_x", "destination_x", "facing"),
    [(0.30, 0.68, "right"), (0.72, 0.32, "left")],
)
def test_moving_charai_pixel_output_matches_cpu_and_chromium(
    tmp_path, monkeypatch, width, height, start_x, destination_x, facing
) -> None:
    """Compare the same moving CharAI SVG through CPU and Chromium rasterizers."""
    pytest.importorskip("playwright.sync_api")
    from storyrig.render.charai_renderer import (
        CharAIActionKeyframe,
        CharAIRenderCharacter,
        render_charai_svg_frames,
    )

    character = CharAIRenderCharacter(
        id=f"backend_parity_{width}_{facing}",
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
    frames = render_charai_svg_frames(
        [character],
        [0.15, 1.0, 2.4],
        duration_seconds=3.0,
        width=width,
        ground_y=560,
    )

    def render_backend(svg: str, backend: str, index: int) -> Image.Image:
        monkeypatch.setenv("STORYRIG_RASTER_BACKEND", backend)
        rendered = rasterize_svg(
            svg,
            tmp_path / f"{backend}-{width}-{height}-cache",
            width=width,
            height=height,
        )
        assert rendered.backend == backend
        if backend == "chromium":
            assert rendered.renderer.startswith("Chromium")
        with Image.open(rendered.path) as image:
            return image.convert("RGBA").copy()

    for index, svg in enumerate(frames):
        cpu = render_backend(svg, "cpu", index)
        chromium = render_backend(svg, "chromium", index)
        cpu_mask = cpu.getchannel("A").point(lambda value: 255 if value > 8 else 0)
        chromium_mask = chromium.getchannel("A").point(
            lambda value: 255 if value > 8 else 0
        )
        cpu_bounds = cpu_mask.getbbox()
        chromium_bounds = chromium_mask.getbbox()
        assert cpu_bounds is not None and chromium_bounds is not None
        assert all(
            abs(cpu_edge - chromium_edge) <= max(8, round(width * 0.01))
            for cpu_edge, chromium_edge in zip(cpu_bounds, chromium_bounds, strict=True)
        ), (
            f"CPU/Chromium actor bounds diverged at {width}x{height}, "
            f"frame {index}: CPU={cpu_bounds}, Chromium={chromium_bounds}"
        )

        cpu_pixels = cpu_mask.getdata()
        chromium_pixels = chromium_mask.getdata()
        intersection = sum(
            1 for left, right in zip(cpu_pixels, chromium_pixels, strict=True) if left and right
        )
        union = sum(
            1 for left, right in zip(cpu_pixels, chromium_pixels, strict=True) if left or right
        )
        overlap = intersection / union if union else 0.0
        assert overlap >= 0.72, (
            f"CPU/Chromium actor silhouette overlap was {overlap:.3f} "
            f"at {width}x{height}, frame {index}"
        )



@pytest.mark.parametrize(("width", "height"), [(640, 360), (1280, 720)])
def test_composed_charai_scene_pixels_match_cpu_and_chromium(
    tmp_path, monkeypatch, width, height
) -> None:
    """Compare CharAI actor framing after the full StoryRig scene SVG is composed."""
    pytest.importorskip("playwright.sync_api")
    from storyrig.render.charai_renderer import (
        CharAIRenderCharacter,
        render_charai_svg_frames,
    )
    from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg

    ground_y = round(height * 0.78)
    character = CharAIRenderCharacter(
        id=f"composed_parity_{width}",
        form="skin",
        base_character="kai",
        x=width / 2,
    )
    request = ScenePreviewRequest(
        id=f"composed_charai_{width}",
        title="Composed CharAI parity",
        width=width,
        height=height,
        camera_mode="manual",
        camera_x=0,
        camera_y=height / 2,
        camera_zoom=1,
        ground_y=ground_y,
        charai_characters=[character],
    )
    charai_svg = render_charai_svg_frames(
        [character],
        [0.0],
        duration_seconds=1.0,
        width=width,
        ground_y=ground_y,
    )[0]
    # This is the final composed scene SVG, not the standalone CharAI layer.
    composed_svg = render_scene_svg(request, charai_svg=charai_svg)
    background = (220, 232, 242)

    def actor_mask(backend: str) -> Image.Image:
        monkeypatch.setenv("STORYRIG_RASTER_BACKEND", backend)
        rendered = rasterize_svg(
            composed_svg,
            tmp_path / f"{backend}-composed-{width}-cache",
            width=width,
            height=height,
        )
        assert rendered.backend == backend
        with Image.open(rendered.path) as source:
            image = source.convert("RGB").copy()
        mask = Image.new("1", (width, height), 0)
        source_pixels = image.load()
        mask_pixels = mask.load()
        # Exclude the ground line itself; the mask should measure the actor's
        # visible silhouette and framing after the camera/group transforms.
        for y in range(max(0, ground_y - 4)):
            for x in range(width):
                if source_pixels[x, y] != background:
                    mask_pixels[x, y] = 1
        return mask

    cpu_mask = actor_mask("cpu")
    chromium_mask = actor_mask("chromium")
    cpu_bounds = cpu_mask.getbbox()
    chromium_bounds = chromium_mask.getbbox()
    assert cpu_bounds is not None and chromium_bounds is not None
    tolerance = max(8, round(width * 0.01))
    assert all(
        abs(cpu_edge - chromium_edge) <= tolerance
        for cpu_edge, chromium_edge in zip(cpu_bounds, chromium_bounds, strict=True)
    ), (
        f"Composed CPU/Chromium actor bounds diverged at {width}x{height}: "
        f"CPU={cpu_bounds}, Chromium={chromium_bounds}"
    )

    cpu_pixels = cpu_mask.getdata()
    chromium_pixels = chromium_mask.getdata()
    intersection = sum(
        1 for left, right in zip(cpu_pixels, chromium_pixels, strict=True) if left and right
    )
    union = sum(
        1 for left, right in zip(cpu_pixels, chromium_pixels, strict=True) if left or right
    )
    overlap = intersection / union if union else 0.0
    assert overlap >= 0.72, (
        f"Composed CPU/Chromium actor silhouette overlap was {overlap:.3f} "
        f"at {width}x{height}"
    )
