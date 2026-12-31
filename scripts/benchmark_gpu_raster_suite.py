from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from benchmark_gpu_raster import (
    _benchmark_backend,
    _compare_images,
    _load_svg,
    _svg_feature_counts,
)


def aggregate_throughput(median_seconds: list[float], iterations: int) -> dict[str, float]:
    """Aggregate per-scene median samples without treating scenes as cache hits."""
    if not median_seconds or any(value <= 0 for value in median_seconds):
        raise ValueError("Benchmark medians must be a non-empty list of positive values")
    total_seconds = sum(value * iterations for value in median_seconds)
    total_frames = len(median_seconds) * iterations
    return {
        "estimated_total_seconds": round(total_seconds, 6),
        "frames_per_second": round(total_frames / total_seconds, 3),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Benchmark multiple exported StoryRig scenes on CairoSVG CPU and "
            "Skia/OpenGL, at both standard output resolutions."
        )
    )
    parser.add_argument(
        "--scene-json",
        type=Path,
        nargs="+",
        required=True,
        help="One or more exported ScenePreviewRequest JSON files.",
    )
    parser.add_argument(
        "--resolutions",
        nargs="+",
        choices=("640x360", "1280x720"),
        default=("640x360", "1280x720"),
        help="Output sizes to benchmark (default: both standard sizes).",
    )
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("gpu-raster-suite"),
        help="Directory for per-scene pixel comparisons and report.json.",
    )
    args = parser.parse_args()

    if args.iterations < 1 or args.warmup < 0:
        parser.error("iterations must be positive and warmup cannot be negative")
    missing = [str(path) for path in args.scene_json if not path.is_file()]
    if missing:
        parser.error("Scene JSON file(s) do not exist: " + ", ".join(missing))
    resolved_inputs = [path.resolve() for path in args.scene_json]
    if len(set(resolved_inputs)) != len(resolved_inputs):
        parser.error("Pass each scene JSON file only once")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, object] = {
        "scene_count": len(resolved_inputs),
        "scene_inputs": [str(path) for path in resolved_inputs],
        "iterations_per_scene": args.iterations,
        "warmup_per_scene": args.warmup,
        "resolutions": [],
    }
    all_gpu_verified = True
    all_pixel_equivalent = True
    any_gpu_failure = False

    with tempfile.TemporaryDirectory(prefix="storyrig-gpu-suite-") as directory:
        temp_root = Path(directory)
        for resolution in args.resolutions:
            width, height = (int(value) for value in resolution.split("x"))
            resolution_dir = output_dir / resolution
            resolution_dir.mkdir(parents=True, exist_ok=True)
            scene_results: list[dict[str, object]] = []
            cpu_medians: list[float] = []
            gpu_medians: list[float] = []

            for index, scene_path in enumerate(resolved_inputs):
                svg, source = _load_svg(None, scene_path, width, height)
                scene_dir = resolution_dir / f"scene-{index + 1:02d}"
                scene_dir.mkdir(parents=True, exist_ok=True)
                cpu_root = temp_root / f"{resolution}-scene-{index}-cpu"
                cpu_root.mkdir(parents=True, exist_ok=True)
                cpu_seconds, cpu_png, cpu_renderer, _, _ = _benchmark_backend(
                    svg,
                    "cpu",
                    cpu_root,
                    width,
                    height,
                    args.warmup,
                    args.iterations,
                )
                cpu_medians.append(cpu_seconds)
                scene_result: dict[str, object] = {
                    "source": source,
                    "svg_features": _svg_feature_counts(svg),
                    "cpu_cairosvg": {
                        "median_seconds_per_frame": round(cpu_seconds, 6),
                        "renderer": cpu_renderer,
                    },
                }
                try:
                    gpu_root = temp_root / f"{resolution}-scene-{index}-gpu"
                    gpu_root.mkdir(parents=True, exist_ok=True)
                    (
                        gpu_seconds,
                        gpu_png,
                        gpu_renderer,
                        gpu_verified,
                        gpu_device,
                    ) = _benchmark_backend(
                        svg,
                        "skia-opengl",
                        gpu_root,
                        width,
                        height,
                        args.warmup,
                        args.iterations,
                    )
                    gpu_medians.append(gpu_seconds)
                    comparison = _compare_images(cpu_png, gpu_png, scene_dir)
                    equivalent = comparison["mean_absolute_channel_error"] <= 2.0
                    all_pixel_equivalent = all_pixel_equivalent and equivalent
                    all_gpu_verified = all_gpu_verified and gpu_verified and bool(gpu_device)
                    scene_result["gpu_skia_opengl"] = {
                        "median_seconds_per_frame": round(gpu_seconds, 6),
                        "renderer": gpu_renderer,
                        "gpu_verified": gpu_verified,
                        "gpu_device": gpu_device,
                    }
                    scene_result["pixel_comparison"] = comparison
                    scene_result["pixel_equivalent_at_mae_2"] = equivalent
                except Exception as exc:
                    any_gpu_failure = True
                    all_gpu_verified = False
                    all_pixel_equivalent = False
                    scene_result["gpu_error"] = str(exc)
                scene_results.append(scene_result)

            cpu_aggregate = aggregate_throughput(cpu_medians, args.iterations)
            gpu_aggregate = (
                aggregate_throughput(gpu_medians, args.iterations)
                if len(gpu_medians) == len(resolved_inputs)
                else None
            )
            speedup = (
                gpu_aggregate["frames_per_second"] / cpu_aggregate["frames_per_second"]
                if gpu_aggregate and gpu_aggregate["frames_per_second"] > 0
                else None
            )
            resolution_result = {
                "dimensions": [width, height],
                "cpu_cairosvg": cpu_aggregate,
                "gpu_skia_opengl": gpu_aggregate,
                "gpu_speedup": round(speedup, 3) if speedup is not None else None,
                "scenes": scene_results,
            }
            report["resolutions"].append(resolution_result)

    report["gpu_verified_for_all_scenes"] = all_gpu_verified and not any_gpu_failure
    report["pixel_equivalent_for_all_scenes"] = all_pixel_equivalent and not any_gpu_failure
    report["production_ready"] = bool(
        report["gpu_verified_for_all_scenes"]
        and report["pixel_equivalent_for_all_scenes"]
        and all(
            item["gpu_speedup"] is not None and item["gpu_speedup"] > 1.0
            for item in report["resolutions"]
        )
    )
    report_path = output_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved benchmark report: {report_path}")
    return 0 if not any_gpu_failure else 2


if __name__ == "__main__":
    raise SystemExit(main())
