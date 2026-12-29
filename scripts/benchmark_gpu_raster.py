from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from storyrig.api.routes import get_studio_scene_starter
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg


def _load_scene(path: Path | None) -> ScenePreviewRequest:
    if path is None:
        payload = get_studio_scene_starter()["scene"]
    else:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and "scene" in payload:
            payload = payload["scene"]
    return ScenePreviewRequest.model_validate(payload)


def _benchmark_backend(
    svg: str,
    backend: str,
    root: Path,
    width: int,
    height: int,
    warmup: int,
    iterations: int,
) -> tuple[float, Path, str]:
    samples: list[float] = []
    first_output = root / f"{backend}.png"
    os.environ["STORYRIG_RASTER_BACKEND"] = backend
    for index in range(warmup + iterations):
        cache = root / f"{backend}-cache-{index}"
        started = time.perf_counter()
        frame = rasterize_svg(svg, cache, width=width, height=height)
        elapsed = time.perf_counter() - started
        if index == 0:
            shutil.copyfile(frame.path, first_output)
        if index >= warmup:
            samples.append(elapsed)
    return statistics.median(samples), first_output, frame.renderer


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Benchmark StoryRig's real Studio starter scene using CairoSVG and "
            "the persistent Skia/OpenGL renderer. No SVG file is required."
        )
    )
    parser.add_argument(
        "--scene-json",
        type=Path,
        help=(
            "Optional exported ScenePreviewRequest JSON; defaults to Studio's "
            "two-character starter."
        ),
    )
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=3)
    args = parser.parse_args()

    if not 1 <= args.width <= 7680 or not 1 <= args.height <= 4320:
        parser.error("Dimensions must be within 1x1 and 7680x4320.")
    if args.iterations < 1 or args.warmup < 0:
        parser.error("iterations must be positive and warmup cannot be negative.")
    if args.scene_json is not None and not args.scene_json.is_file():
        parser.error(f"Scene JSON does not exist: {args.scene_json}")

    scene = _load_scene(args.scene_json).model_copy(
        update={"width": args.width, "height": args.height}
    )
    svg = render_scene_svg(scene)
    with tempfile.TemporaryDirectory(prefix="storyrig-gpu-benchmark-") as directory:
        root = Path(directory)
        cpu_seconds, cpu_png, cpu_renderer = _benchmark_backend(
            svg, "cpu", root, args.width, args.height,
            args.warmup, args.iterations,
        )
        try:
            gpu_seconds, gpu_png, gpu_renderer = _benchmark_backend(
                svg, "skia-opengl", root, args.width, args.height,
                args.warmup, args.iterations,
            )
        except Exception as exc:
            print(json.dumps({
                "scene": scene.title,
                "dimensions": [args.width, args.height],
                "cpu_cairosvg_median_seconds": round(cpu_seconds, 6),
                "cpu_renderer": cpu_renderer,
                "gpu_error": str(exc),
                "gpu_speedup": None,
                "production_ready": False,
            }, indent=2))
            return 2

        cpu_image = Image.open(cpu_png).convert("RGBA")
        gpu_image = Image.open(gpu_png).convert("RGBA")
        diff = ImageChops.difference(cpu_image, gpu_image)
        mean_error = sum(ImageStat.Stat(diff).mean) / 4
        speedup = cpu_seconds / gpu_seconds if gpu_seconds else None
        report = {
            "scene": scene.title,
            "dimensions": [args.width, args.height],
            "iterations": args.iterations,
            "warmup": args.warmup,
            "cpu_cairosvg": {
                "median_seconds": round(cpu_seconds, 6),
                "frames_per_second": round(1 / cpu_seconds, 2),
                "renderer": cpu_renderer,
            },
            "gpu_skia_opengl": {
                "median_seconds": round(gpu_seconds, 6),
                "frames_per_second": round(1 / gpu_seconds, 2),
                "renderer": gpu_renderer,
            },
            "gpu_speedup": round(speedup, 3) if speedup is not None else None,
            "pixel_comparison": {
                "mean_absolute_channel_error": round(mean_error, 4),
                "identical_pixels": all(channel.getbbox() is None for channel in diff.split()),
            },
            "production_ready": (
                "nvidia" in gpu_renderer.lower()
                and speedup is not None
                and speedup > 1.0
                and mean_error <= 2.0
            ),
        }
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
