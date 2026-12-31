from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import tempfile
import time
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image, ImageChops, ImageStat

from storyrig.api.routes import get_studio_scene_starter
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg


def _load_svg(
    svg_path: Path | None,
    scene_json: Path | None,
    width: int,
    height: int,
) -> tuple[str, str]:
    if svg_path is not None:
        return svg_path.read_text(encoding="utf-8"), str(svg_path.resolve())
    if scene_json is None:
        payload = get_studio_scene_starter()["scene"]
    else:
        payload = json.loads(scene_json.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and "scene" in payload:
            payload = payload["scene"]
    scene = ScenePreviewRequest.model_validate(payload).model_copy(
        update={"width": width, "height": height}
    )
    return render_scene_svg(scene), scene.title


def _svg_feature_counts(svg: str) -> dict[str, int]:
    root = ElementTree.fromstring(svg)
    tags = Counter(
        element.tag.rsplit("}", 1)[-1].lower()
        for element in root.iter()
    )
    attributes = Counter(
        attribute.rsplit("}", 1)[-1].lower()
        for element in root.iter()
        for attribute in element.attrib
    )
    interesting = (
        "text", "image", "use", "path", "mask", "clip-path", "filter",
        "lineargradient", "radialgradient", "pattern", "foreignobject",
    )
    return {
        key: tags.get(key, 0) + attributes.get(key, 0)
        for key in interesting
        if tags.get(key, 0) + attributes.get(key, 0)
    }


def _benchmark_backend(
    svg: str,
    backend: str,
    root: Path,
    width: int,
    height: int,
    warmup: int,
    iterations: int,
) -> tuple[float, Path, str, bool, str | None]:
    samples: list[float] = []
    first_output = root / f"{backend}.png"
    os.environ["STORYRIG_RASTER_BACKEND"] = backend
    frame = None
    for index in range(warmup + iterations):
        # A fresh cache root forces a real rasterization on every sample rather
        # than accidentally measuring content-addressed PNG cache hits.
        cache = root / f"{backend}-cache-{index}"
        started = time.perf_counter()
        frame = rasterize_svg(svg, cache, width=width, height=height)
        elapsed = time.perf_counter() - started
        if index == 0:
            shutil.copyfile(frame.path, first_output)
        if index >= warmup:
            samples.append(elapsed)
    assert frame is not None
    return (
        statistics.median(samples),
        first_output,
        frame.renderer,
        frame.gpu_verified,
        frame.gpu_device,
    )


def _compare_images(cpu_path: Path, gpu_path: Path, output_dir: Path) -> dict[str, object]:
    cpu_image = Image.open(cpu_path).convert("RGBA")
    gpu_image = Image.open(gpu_path).convert("RGBA")
    if cpu_image.size != gpu_image.size:
        raise RuntimeError(
            f"Raster dimensions differ: CPU {cpu_image.size}, GPU {gpu_image.size}"
        )

    diff = ImageChops.difference(cpu_image, gpu_image)
    channel_means = ImageStat.Stat(diff).mean
    mean_error = sum(channel_means) / 4
    pixels = diff.load()
    changed = sum(
        1
        for y in range(diff.height)
        for x in range(diff.width)
        if max(pixels[x, y]) > 2
    )
    total = diff.width * diff.height
    Image.eval(
        diff.convert("RGB"), lambda value: min(255, value * 4)
    ).save(output_dir / "difference-amplified.png")
    cpu_image.save(output_dir / "cpu-cairosvg.png")
    gpu_image.save(output_dir / "gpu-skia-opengl.png")

    return {
        "mean_absolute_channel_error": round(mean_error, 4),
        "mean_absolute_error_by_channel_rgba": [
            round(value, 4) for value in channel_means
        ],
        "pixels_changed_over_2": changed,
        "pixels_changed_percent": round(100 * changed / total, 3) if total else 0,
        "identical_pixels": changed == 0,
        "difference_image": str((output_dir / "difference-amplified.png").resolve()),
        "cpu_image": str((output_dir / "cpu-cairosvg.png").resolve()),
        "gpu_image": str((output_dir / "gpu-skia-opengl.png").resolve()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compare CairoSVG and Skia/OpenGL rasterization. Accepts an SVG file "
            "or generates the default Studio starter scene."
        )
    )
    parser.add_argument(
        "svg",
        nargs="?",
        type=Path,
        help="Optional SVG file to compare (backward-compatible positional argument).",
    )
    parser.add_argument(
        "--scene-json",
        type=Path,
        help="Optional exported ScenePreviewRequest JSON.",
    )
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("gpu-raster-benchmark"),
        help="Directory for CPU/GPU PNGs and an amplified difference image.",
    )
    args = parser.parse_args()

    if args.svg is not None and args.scene_json is not None:
        parser.error("Pass either an SVG file or --scene-json, not both.")
    if args.svg is not None and not args.svg.is_file():
        parser.error(f"SVG file does not exist: {args.svg}")
    if args.scene_json is not None and not args.scene_json.is_file():
        parser.error(f"Scene JSON does not exist: {args.scene_json}")
    if not 1 <= args.width <= 7680 or not 1 <= args.height <= 4320:
        parser.error("Dimensions must be within 1x1 and 7680x4320.")
    if args.iterations < 1 or args.warmup < 0:
        parser.error("iterations must be positive and warmup cannot be negative.")

    svg, source = _load_svg(
        args.svg, args.scene_json, args.width, args.height
    )
    try:
        feature_counts = _svg_feature_counts(svg)
    except ElementTree.ParseError as exc:
        parser.error(f"Input is not valid XML/SVG: {exc}")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="storyrig-gpu-benchmark-") as directory:
        root = Path(directory)
        cpu_seconds, cpu_png, cpu_renderer, _, _ = _benchmark_backend(
            svg, "cpu", root, args.width, args.height,
            args.warmup, args.iterations,
        )
        try:
            (
                gpu_seconds,
                gpu_png,
                gpu_renderer,
                gpu_verified,
                gpu_device,
            ) = _benchmark_backend(
                svg, "skia-opengl", root, args.width, args.height,
                args.warmup, args.iterations,
            )
        except Exception as exc:
            print(json.dumps({
                "source": source,
                "dimensions": [args.width, args.height],
                "cpu_cairosvg_median_seconds": round(cpu_seconds, 6),
                "cpu_renderer": cpu_renderer,
                "svg_features": feature_counts,
                "gpu_error": str(exc),
                "gpu_speedup": None,
                "gpu_verified": False,
                "production_ready": False,
            }, indent=2))
            return 2

        saved_cpu = output_dir / "cpu-cairosvg.png"
        saved_gpu = output_dir / "gpu-skia-opengl.png"
        shutil.copyfile(cpu_png, saved_cpu)
        shutil.copyfile(gpu_png, saved_gpu)
        comparison = _compare_images(saved_cpu, saved_gpu, output_dir)
        speedup = cpu_seconds / gpu_seconds if gpu_seconds else None
        report = {
            "source": source,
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
                "gpu_verified": gpu_verified,
                "gpu_device": gpu_device,
            },
            "gpu_speedup": round(speedup, 3) if speedup is not None else None,
            "svg_features": feature_counts,
            "pixel_comparison": comparison,
            # A renderer name containing "NVIDIA" is not sufficient: require
            # the same explicit verification signal exposed by render jobs.
            "production_ready": (
                gpu_verified
                and bool(gpu_device)
                and speedup is not None
                and speedup > 1.0
                and comparison["mean_absolute_channel_error"] <= 2.0
            ),
        }
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
