from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Event, Lock

from storyrig.core.production import (
    ProductionManifest,
)
from storyrig.render.audio_mix import build_audio_filter_graph
from storyrig.render.scene_svg import AudioTrack, ScenePreviewRequest, SceneRenderRequest


def _production_scene_workers(scene_count: int) -> int:
    """Bound concurrent scene exports to avoid saturating RAM and NVENC sessions."""
    raw = os.environ.get("STORYRIG_SCENE_RENDER_WORKERS", "auto").strip().lower()
    if os.environ.get("STORYRIG_RASTER_BACKEND", "cpu").strip().lower() == "chromium":
        return 1
    if raw == "auto":
        return max(1, min(scene_count, os.cpu_count() or 1, 2))
    try:
        workers = int(raw)
    except ValueError as exc:
        raise ValueError(
            "STORYRIG_SCENE_RENDER_WORKERS must be auto or an integer between 1 and 4."
        ) from exc
    if not 1 <= workers <= 4:
        raise ValueError(
            "STORYRIG_SCENE_RENDER_WORKERS must be auto or an integer between 1 and 4."
        )
    return max(1, min(scene_count, workers))


def _production_frame_workers(scene_workers: int) -> int:
    """Share a conservative CPU raster budget across parallel scene exports."""
    raw = os.environ.get("STORYRIG_FRAME_WORKERS", "auto").strip().lower()
    if raw == "auto":
        return max(1, min(8, os.cpu_count() or 1) // max(1, scene_workers))
    try:
        workers = int(raw)
    except ValueError as exc:
        raise ValueError(
            "STORYRIG_FRAME_WORKERS must be auto or an integer between 1 and 16."
        ) from exc
    if not 1 <= workers <= 16:
        raise ValueError(
            "STORYRIG_FRAME_WORKERS must be auto or an integer between 1 and 16."
        )
    return max(1, workers // max(1, scene_workers))


def build_production_render_requests(
    manifest: ProductionManifest,
    scene_requests: dict[str, ScenePreviewRequest],
    *,
    fps: int = 24,
    max_frames_per_scene: int = 36000,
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
        # Render this scene as a window over the original global timeline.
        # The Studio preview samples that same timeline at story time; slicing and
        # rebasing clips here can change transition/channel evaluation and camera
        # framing. Keep scene-local output duration while preserving global samples.
        requests.append(
            SceneRenderRequest(
                scene=composition,
                timeline=manifest.timeline,
                timeline_offset_seconds=scene.start_seconds,
                render_duration_seconds=scene.duration_seconds,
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
    audio_tracks: list[AudioTrack] | None = None,
    audio_root: str | None = None,
    ffmpeg_path: str | None = None,
    max_bytes: int = 512 * 1024 * 1024,
    timeout_seconds: int = 7200,
    fps: int = 24,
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
    from storyrig.render.quality import analyze_mp4_quality
    from storyrig.render.validation import validate_mp4_output
    from storyrig.render.video import export_scene_video

    if max_bytes < 1 or timeout_seconds < 1:
        raise ValueError("Production export limits must be positive.")
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is not installed or was not found on PATH.")

    audio_directory = Path(
        audio_root or os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
    ).resolve()
    audio_paths: list[Path] = []
    tracks = audio_tracks or []
    for track in tracks:
        audio_path = (audio_directory / track.file).resolve()
        if audio_directory not in audio_path.parents or not audio_path.is_file():
            raise ValueError(
                f"Audio file is missing or outside STORYRIG_AUDIO_ROOT: {track.file}"
            )
        audio_paths.append(audio_path)

    requests = build_production_render_requests(manifest, scene_requests, fps=fps)
    first = requests[0]
    dimensions = (first.scene.width, first.scene.height, first.fps)
    if any(
        (item.scene.width, item.scene.height, item.fps) != dimensions
        for item in requests[1:]
    ):
        raise ValueError(
            "All production scenes must use the same width, height, and fps."
        )

    frame_counts = [len(item.video_frame_times) for item in requests]
    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = destination.with_name(f".{destination.name}.tmp.mp4")
    segment_units = [count + 1 for count in frame_counts]
    total_units = sum(segment_units) + 1
    used_video_encoders: set[str] = set()
    used_raster_backends: set[str] = set()
    used_raster_renderers: set[str] = set()
    verified_gpu_devices: set[str] = set()
    scene_stage_timings: list[dict[str, object] | None] = [None] * len(requests)
    scene_workers = _production_scene_workers(len(requests))
    frame_workers = (
        1
        if os.environ.get("STORYRIG_RASTER_BACKEND", "cpu").strip().lower()
        in {"skia-opengl", "chromium"}
        else _production_frame_workers(scene_workers)
    )
    progress_lock = Lock()
    scene_abort = Event()
    def combined_cancel_check() -> bool:
        return scene_abort.is_set() or (
            cancel_check is not None and cancel_check()
        )

    progress_by_scene = [0 for _ in requests]
    quality_enabled = (
        os.environ.get("STORYRIG_RENDER_QUALITY_ANALYSIS", "0")
        .strip()
        .lower()
        in {"1", "true", "yes", "on"}
    )
    started = time.monotonic()
    production_timings: dict[str, float] = {}
    try:
        with tempfile.TemporaryDirectory(prefix="storyrig-production-") as working:
            workdir = Path(working)
            segment_paths: list[Path | None] = [None] * len(requests)

            def render_segment(index: int, request: SceneRenderRequest) -> dict[str, object]:
                raise_if_cancelled(combined_cancel_check)
                segment = workdir / f"scene_{index:04d}.mp4"
                units = segment_units[index]

                def report_segment(completed: int, total: int) -> None:
                    if progress_callback is None:
                        return
                    with progress_lock:
                        progress_by_scene[index] = min(completed, units)
                        progress_callback(sum(progress_by_scene), total_units)

                remaining_timeout = timeout_seconds - (time.monotonic() - started)
                if remaining_timeout <= 0:
                    raise RuntimeError(
                        f"Production video export exceeded {timeout_seconds} seconds."
                    )
                result = export_scene_video(
                    request,
                    segment,
                    cache_root=cache_root,
                    asset_root=asset_root,
                    ffmpeg_path=str(executable),
                    max_bytes=max_bytes,
                    timeout_seconds=max(1, int(remaining_timeout)),
                    progress_callback=report_segment,
                    cancel_check=combined_cancel_check,
                    validate_output=False,
                    frame_workers=frame_workers,
                    compute_hash=False,
                )
                return {"index": index, "path": segment, "result": result}

            # Scene rendering and NVENC encoding can overlap. The automatic
            # limit is two scenes; each scene receives a share of the CPU raster
            # budget so concurrent exports do not oversubscribe a laptop.
            scene_render_started = time.perf_counter()
            with ThreadPoolExecutor(
                max_workers=scene_workers,
                thread_name_prefix="storyrig-scene",
            ) as executor:
                futures = {
                    executor.submit(render_segment, index, request): index
                    for index, request in enumerate(requests)
                }
                for future in as_completed(futures):
                    raise_if_cancelled(cancel_check)
                    try:
                        item = future.result()
                    except BaseException:
                        scene_abort.set()
                        for pending_future in futures:
                            pending_future.cancel()
                        raise
                    index = int(item["index"])
                    segment_paths[index] = Path(item["path"])
                    segment_result = item["result"]
                    used_video_encoders.add(
                        str(segment_result.get("video_encoder", "unknown"))
                    )
                    used_raster_backends.add(
                        str(segment_result.get("raster_backend", "unknown"))
                    )
                    used_raster_renderers.add(
                        str(segment_result.get("raster_renderer", "unknown"))
                    )
                    verified_gpu_devices.update(
                        str(device)
                        for device in segment_result.get("raster_gpu_devices", [])
                        if isinstance(device, str) and device
                    )
                    scene_stage_timings[index] = {
                        "scene_index": index,
                        "video_encoder": segment_result.get("video_encoder"),
                        "raster_backend": segment_result.get("raster_backend"),
                        "raster_renderer": segment_result.get("raster_renderer"),
                        "raster_gpu_verified": bool(
                            segment_result.get("raster_gpu_verified")
                        ),
                        "raster_gpu_devices": segment_result.get(
                            "raster_gpu_devices", []
                        ),
                        "stage_timings_seconds": segment_result.get(
                            "stage_timings_seconds", {}
                        ),
                    }
                    with progress_lock:
                        progress_by_scene[index] = segment_units[index]
                        if progress_callback is not None:
                            progress_callback(sum(progress_by_scene), total_units)
                    raise_if_cancelled(cancel_check)

            production_timings["parallel_scene_render_total"] = (
                time.perf_counter() - scene_render_started
            )
            ordered_segment_paths = [path for path in segment_paths if path is not None]
            concat_file = workdir / "segments.ffconcat"
            concat_file.write_text(
                "ffconcat version 1.0\n"
                + "".join(f"file {path.name}\n" for path in ordered_segment_paths),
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
            ]
            for audio_path in audio_paths:
                command.extend(["-i", str(audio_path)])
            if audio_paths:
                command.extend([
                    "-filter_complex",
                    build_audio_filter_graph(tracks),
                    "-map", "0:v:0",
                    "-map", "[aout]",
                    "-c:v", "copy",
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-t", str(manifest.duration_seconds),
                ])
            else:
                command.extend(["-c", "copy"])
            command.extend([
                "-movflags",
                "+faststart",
                "-fs",
                str(max_bytes),
                str(temporary_output),
            ])
            concat_started = time.perf_counter()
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

        production_timings["concat_and_audio_mix"] = time.perf_counter() - concat_started
        if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
            raise RuntimeError("FFmpeg completed without producing a production MP4.")
        size = temporary_output.stat().st_size
        if size >= max_bytes:
            raise ValueError(f"Production MP4 export exceeds {max_bytes} bytes.")
        finalize_started = time.perf_counter()
        quality_report: dict[str, object] = {}
        if shutil.which(str(executable)) or Path(executable).is_file():
            remaining_timeout = timeout_seconds - (time.monotonic() - started)
            if remaining_timeout <= 0:
                raise RuntimeError(
                    f"Production video export exceeded {timeout_seconds} seconds."
                )
            validate_mp4_output(
                temporary_output,
                width=first.scene.width,
                height=first.scene.height,
                fps=first.fps,
                frame_count=sum(frame_counts),
                duration_seconds=float(manifest.duration_seconds),
                expect_audio=bool(audio_paths),
                timeout_seconds=remaining_timeout,
            )
            if quality_enabled:
                remaining_timeout = timeout_seconds - (time.monotonic() - started)
                if remaining_timeout <= 0:
                    raise RuntimeError(
                        f"Production video export exceeded {timeout_seconds} seconds."
                    )
                quality_report = analyze_mp4_quality(
                    temporary_output,
                    expect_audio=bool(audio_paths),
                    ffmpeg_path=str(executable),
                    timeout_seconds=remaining_timeout,
                )
            else:
                quality_report = {
                    "status": "skipped",
                    "reason": "Set STORYRIG_RENDER_QUALITY_ANALYSIS=1 to run the full decode scan.",
                }
        os.replace(temporary_output, destination)
        production_timings["final_validation_and_finalize"] = time.perf_counter() - finalize_started
        if progress_callback is not None:
            progress_callback(total_units, total_units)
    finally:
        temporary_output.unlink(missing_ok=True)

    hash_started = time.perf_counter()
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
        "video_encoders": sorted(used_video_encoders),
        "raster_backends": sorted(used_raster_backends),
        "raster_renderers": sorted(used_raster_renderers),
        "raster_gpu_verified": bool(verified_gpu_devices),
        "raster_gpu_devices": sorted(verified_gpu_devices),
        "scene_render_workers": scene_workers,
        "frame_render_workers_per_scene": frame_workers,
        "scene_stage_timings": [item for item in scene_stage_timings if item is not None],
        "stage_timings_seconds": {
            **production_timings,
            "sha256": time.perf_counter() - hash_started,
        },
        "quality": quality_report,
    }
