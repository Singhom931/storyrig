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


def export_production_video(
    manifest: ProductionManifest,
    scene_requests: dict[str, ScenePreviewRequest],
    output_path: str,
    *,
    cache_root: str,
    asset_root: str,
    ffmpeg_path: str | None = None,
    max_bytes: int = 512 * 1024 * 1024,
    max_total_pixels: int = 120_000_000,
    timeout_seconds: int = 900,
    progress_callback=None,
    cancel_check=None,
) -> dict[str, object]:
    """Render scene segments and join them into one deterministic H.264 MP4."""
    import hashlib
    import os
    import shutil
    import subprocess
    import tempfile
    import time
    from pathlib import Path

    from storyrig.render.cancellation import raise_if_cancelled
    from storyrig.render.video import export_scene_video

    if max_bytes < 1 or max_total_pixels < 1 or timeout_seconds < 1:
        raise ValueError("Production export limits must be positive.")
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is not installed or was not found on PATH.")

    requests = build_production_render_requests(manifest, scene_requests)
    first = requests[0]
    dimensions = (first.scene.width, first.scene.height, first.fps)
    if any(
        (item.scene.width, item.scene.height, item.fps) != dimensions
        for item in requests[1:]
    ):
        raise ValueError(
            "All production scenes must use the same width, height, and fps."
        )

    frame_counts = [len(item.frame_times) for item in requests]
    total_pixels = sum(
        item.scene.width * item.scene.height * count
        for item, count in zip(requests, frame_counts, strict=True)
    )
    if total_pixels > max_total_pixels:
        raise ValueError(
            f"Production export requires {total_pixels} pixels, exceeding "
            f"max_total_pixels={max_total_pixels}."
        )

    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = destination.with_name(f".{destination.name}.tmp.mp4")
    segment_units = [count + 1 for count in frame_counts]
    total_units = sum(segment_units) + 1
    completed_before = 0
    started = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix="storyrig-production-") as working:
            workdir = Path(working)
            segment_paths: list[Path] = []
            for index, (request, units) in enumerate(
                zip(requests, segment_units, strict=True)
            ):
                raise_if_cancelled(cancel_check)
                segment = workdir / f"scene_{index:04d}.mp4"

                def report_segment(
                    completed: int,
                    total: int,
                    base: int = completed_before,
                    limit: int = units,
                    denominator: int = total_units,
                ) -> None:
                    if progress_callback is not None:
                        progress_callback(
                            base + min(completed, limit), denominator
                        )

                remaining_timeout = timeout_seconds - (time.monotonic() - started)
                if remaining_timeout <= 0:
                    raise RuntimeError(
                        f"Production video export exceeded {timeout_seconds} seconds."
                    )
                export_scene_video(
                    request,
                    segment,
                    cache_root=cache_root,
                    asset_root=asset_root,
                    ffmpeg_path=str(executable),
                    max_bytes=max_bytes,
                    max_total_pixels=max_total_pixels,
                    timeout_seconds=max(1, int(remaining_timeout)),
                    progress_callback=report_segment,
                    cancel_check=cancel_check,
                )
                segment_paths.append(segment)
                completed_before += units
                raise_if_cancelled(cancel_check)

            concat_file = workdir / "segments.ffconcat"
            concat_file.write_text(
                "ffconcat version 1.0\\n"
                + "".join(f"file {path.name}\\n" for path in segment_paths),
                encoding="utf-8",
            )
            command = [
                str(executable),
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                str(concat_file),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                "-fs",
                str(max_bytes),
                str(temporary_output),
            ]
            with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as error_log:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.DEVNULL,
                    stderr=error_log,
                    text=True,
                    cwd=workdir,
                )
                try:
                    while process.poll() is None:
                        raise_if_cancelled(cancel_check)
                        if time.monotonic() - started >= timeout_seconds:
                            process.kill()
                            process.wait()
                            raise RuntimeError(
                                f"Production video export exceeded {timeout_seconds} seconds."
                            )
                        time.sleep(0.05)
                    error_log.seek(0)
                    detail = error_log.read().strip()[-2000:]
                    if process.returncode != 0:
                        raise RuntimeError(detail or "FFmpeg production concatenation failed.")
                    raise_if_cancelled(cancel_check)
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.wait()

        if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
            raise RuntimeError("FFmpeg completed without producing a production MP4.")
        size = temporary_output.stat().st_size
        if size >= max_bytes:
            raise ValueError(f"Production MP4 export exceeds {max_bytes} bytes.")
        os.replace(temporary_output, destination)
        if progress_callback is not None:
            progress_callback(total_units, total_units)
    finally:
        temporary_output.unlink(missing_ok=True)

    digest_builder = hashlib.sha256()
    with destination.open("rb") as video_file:
        for chunk in iter(lambda: video_file.read(1024 * 1024), b""):
            digest_builder.update(chunk)
    digest = digest_builder.hexdigest()
    return {
        "path": destination,
        "sha256": digest,
        "size_bytes": destination.stat().st_size,
        "scene_count": len(requests),
        "frame_count": sum(frame_counts),
        "fps": first.fps,
        "width": first.scene.width,
        "height": first.scene.height,
        "duration_seconds": manifest.duration_seconds,
    }
