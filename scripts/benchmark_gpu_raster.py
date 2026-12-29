from __future__ import annotations

import argparse
import json
import statistics
import tempfile
import time
from pathlib import Path
from urllib.parse import unquote, urlparse


def _external_file_references(svg: str) -> list[str]:
    import re

    references = re.findall(r"""(?:href|xlink:href)=["']([^"']+)["']""", svg)
    return [
        value
        for value in references
        if urlparse(value).scheme == "file"
    ]


def _render_cpu(svg: bytes, width: int, height: int, output: Path) -> None:
    import cairosvg

    cairosvg.svg2png(
        bytestring=svg,
        write_to=str(output),
        output_width=width,
        output_height=height,
    )


def _render_gpu(
    svg: bytes, width: int, height: int, output: Path, skia, context, surface
) -> None:
    stream = skia.MemoryStream.MakeCopy(svg)
    dom = skia.SVGDOM.MakeFromStream(stream)
    if dom is None:
        raise RuntimeError("Skia could not parse the SVG document.")
    dom.setContainerSize(skia.Size.Make(width, height))
    canvas = surface.getCanvas()
    canvas.clear(skia.ColorTRANSPARENT)
    dom.render(canvas)
    surface.flushAndSubmit()
    image = surface.makeImageSnapshot()
    if image is None:
        raise RuntimeError("Skia could not create the rendered image snapshot.")
    # GPU-backed snapshots may not encode directly on some skia-python builds.
    # Explicitly copy to a raster image so PNG encoding reads CPU-visible pixels.
    raster_image = image.makeRasterImage()
    if raster_image is None:
        raise RuntimeError("Skia could not read back the GPU image into raster memory.")
    encoded = raster_image.encodeToData()
    if encoded is None:
        raise RuntimeError("Skia raster-image PNG encoding returned no data.")
    output.write_bytes(bytes(encoded))


def _median_seconds(samples: list[float]) -> float:
    return statistics.median(samples) if samples else 0.0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compare CairoSVG CPU rasterization with Skia OpenGL GPU rasterization "
            "for one StoryRig SVG frame."
        )
    )
    parser.add_argument("svg", type=Path, help="Path to a rendered StoryRig SVG frame")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument(
        "--allow-non-nvidia",
        action="store_true",
        help="Permit benchmarking on a non-NVIDIA OpenGL renderer (not recommended).",
    )
    args = parser.parse_args()

    if not args.svg.is_file():
        parser.error(f"SVG file does not exist: {args.svg}")
    if not 1 <= args.width <= 7680 or not 1 <= args.height <= 4320:
        parser.error("Dimensions must be within 1x1 and 7680x4320.")
    if args.iterations < 1 or args.warmup < 0:
        parser.error("iterations must be positive and warmup cannot be negative.")

    svg = args.svg.read_bytes()
    external_files = _external_file_references(svg.decode("utf-8", errors="replace"))
    report: dict[str, object] = {
        "svg": str(args.svg.resolve()),
        "dimensions": [args.width, args.height],
        "iterations": args.iterations,
        "warmup": args.warmup,
        "external_file_references": len(external_files),
        "external_file_reference_paths": [
            unquote(urlparse(value).path) for value in external_files[:20]
        ],
        "warning": (
            "This SVG references local file:// images. Confirm that the Skia output "
            "contains those images before considering the backend production-ready."
            if external_files
            else None
        ),
    }

    with tempfile.TemporaryDirectory(prefix="storyrig-gpu-benchmark-") as directory:
        root = Path(directory)
        cpu_output = root / "cpu.png"
        cpu_samples: list[float] = []
        for index in range(args.warmup + args.iterations):
            started = time.perf_counter()
            _render_cpu(svg, args.width, args.height, cpu_output)
            elapsed = time.perf_counter() - started
            if index >= args.warmup:
                cpu_samples.append(elapsed)

        try:
            import glfw
            import skia
            from OpenGL import GL
        except ImportError as exc:
            raise SystemExit(
                "GPU benchmark dependencies are missing. Install "
                'pip install -e ".[gpu-raster]".'
            ) from exc

        if not glfw.init():
            raise SystemExit(
                "GLFW could not initialize an OpenGL context. Check desktop session "
                "and graphics driver availability."
            )

        window = None
        context = None
        try:
            glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
            glfw.window_hint(glfw.STENCIL_BITS, 8)
            glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
            glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
            window = glfw.create_window(
                args.width, args.height, "StoryRig GPU benchmark", None, None
            )
            if not window:
                raise SystemExit("GLFW could not create a hidden OpenGL 3.3 window.")
            glfw.make_context_current(window)
            renderer_raw = GL.glGetString(GL.GL_RENDERER)
            renderer = (
                renderer_raw.decode("utf-8", errors="replace")
                if renderer_raw
                else "unknown"
            )
            report["opengl_renderer"] = renderer
            if "nvidia" not in renderer.lower() and not args.allow_non_nvidia:
                raise SystemExit(
                    f"Refusing to call this an NVIDIA GPU benchmark: OpenGL renderer is "
                    f"{renderer!r}. Use --allow-non-nvidia only for diagnostic comparison."
                )

            context = skia.GrDirectContext.MakeGL()
            if context is None:
                raise SystemExit(
                    "Skia could not create a GPU context for the current OpenGL device."
                )
            info = skia.ImageInfo.MakeN32Premul(args.width, args.height)
            surface = skia.Surface.MakeRenderTarget(context, skia.Budgeted.kNo, info)
            if surface is None:
                raise SystemExit("Skia could not allocate an OpenGL render target.")

            gpu_output = root / "gpu.png"
            gpu_samples: list[float] = []
            for index in range(args.warmup + args.iterations):
                started = time.perf_counter()
                _render_gpu(
                    svg, args.width, args.height, gpu_output, skia, context, surface
                )
                elapsed = time.perf_counter() - started
                if index >= args.warmup:
                    gpu_samples.append(elapsed)

            from PIL import Image, ImageChops, ImageStat

            cpu_image = Image.open(cpu_output).convert("RGBA")
            gpu_image = Image.open(gpu_output).convert("RGBA")
            if cpu_image.size != gpu_image.size:
                difference = None
            else:
                diff = ImageChops.difference(cpu_image, gpu_image)
                difference = {
                    "mean_absolute_channel_error": round(
                        sum(ImageStat.Stat(diff).mean) / 4, 4
                    ),
                    "identical_pixels": all(channel.getbbox() is None for channel in diff.split()),
                }

            cpu_median = _median_seconds(cpu_samples)
            gpu_median = _median_seconds(gpu_samples)
            report["cpu_cairosvg"] = {
                "median_seconds": round(cpu_median, 6),
                "frames_per_second": round(1 / cpu_median, 2) if cpu_median else None,
            }
            report["gpu_skia_opengl"] = {
                "median_seconds": round(gpu_median, 6),
                "frames_per_second": round(1 / gpu_median, 2) if gpu_median else None,
            }
            report["gpu_speedup"] = (
                round(cpu_median / gpu_median, 3) if gpu_median else None
            )
            report["pixel_comparison"] = difference
            report["production_ready"] = (
                not external_files
                and difference is not None
                and difference["mean_absolute_channel_error"] <= 2.0
            )
            print(json.dumps(report, indent=2))
        finally:
            if context is not None:
                context.abandonContext()
            if window is not None:
                glfw.destroy_window(window)
            glfw.terminate()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
