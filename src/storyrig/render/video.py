from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from functools import lru_cache
from pathlib import Path

from storyrig.render.archive import _resolve_asset_urls
from storyrig.render.audio_mix import build_audio_filter_graph
from storyrig.render.cancellation import raise_if_cancelled
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import SceneRenderRequest, render_scene_sequence
from storyrig.render.validation import validate_mp4_output


@lru_cache(maxsize=8)
def _ffmpeg_encoders(executable: str) -> str:
    if not shutil.which(executable) and not Path(executable).is_file():
        return ""
    try:
        result = subprocess.run(
            [executable, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return (result.stdout or "") + (result.stderr or "")


def _video_encoder(executable: str) -> tuple[str, bool]:
    preference = os.environ.get("STORYRIG_VIDEO_ENCODER", "auto").strip().lower()
    if preference not in {"auto", "cpu", "nvenc"}:
        raise ValueError("STORYRIG_VIDEO_ENCODER must be auto, cpu, or nvenc.")
    if preference == "cpu":
        return "libx264", False
    if preference == "nvenc":
        return "h264_nvenc", False
    return (
        ("h264_nvenc", True)
        if "h264_nvenc" in _ffmpeg_encoders(executable)
        else ("libx264", True)
    )


def _frame_render_workers(frame_count: int, worker_limit: int | None = None) -> int:
    """Choose bounded parallel raster workers to keep the video encoder fed."""
    raw = os.environ.get("STORYRIG_FRAME_WORKERS", "auto").strip().lower()
    if raw == "auto":
        return max(1, min(frame_count, os.cpu_count() or 1, 8, worker_limit or 8))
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
    return max(1, min(frame_count, workers, worker_limit or workers))


def _nvenc_preset() -> str:
    """Return the balanced NVENC quality preset, overridable for faster exports."""
    preset = os.environ.get("STORYRIG_NVENC_PRESET", "p4").strip().lower()
    if preset not in {f"p{index}" for index in range(1, 8)}:
        raise ValueError("STORYRIG_NVENC_PRESET must be p1 through p7.")
    return preset


def _nvenc_quality() -> int:
    """Return a bounded constant-quality target (lower is higher quality)."""
    raw = os.environ.get("STORYRIG_NVENC_CQ", "18").strip()
    try:
        quality = int(raw)
    except ValueError as exc:
        raise ValueError("STORYRIG_NVENC_CQ must be an integer between 0 and 51.") from exc
    if not 0 <= quality <= 51:
        raise ValueError("STORYRIG_NVENC_CQ must be an integer between 0 and 51.")
    return quality


def _run_ffmpeg(
    command: list[str],
    *,
    timeout_seconds: int,
    started: float,
    cancel_check: Callable[[], bool] | None,
    workdir: Path,
) -> None:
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
                if cancel_check is not None and cancel_check():
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                    raise_if_cancelled(cancel_check)
                if time.monotonic() - started >= timeout_seconds:
                    process.kill()
                    process.wait()
                    raise RuntimeError(
                        f"FFmpeg video export exceeded {timeout_seconds} seconds."
                    )
                time.sleep(0.05)
            error_log.seek(0)
            detail = error_log.read().strip()[-2000:]
            if process.returncode != 0:
                raise RuntimeError(detail or "FFmpeg video export failed.")
            raise_if_cancelled(cancel_check)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()


def export_scene_video(
    request: SceneRenderRequest,
    output_path: str | Path,
    *,
    cache_root: str | Path,
    asset_root: str | Path,
    audio_root: str | Path | None = None,
    ffmpeg_path: str | None = None,
    max_bytes: int = 512 * 1024 * 1024,
    timeout_seconds: int = 900,
    progress_callback: Callable[[int, int], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
    validate_output: bool = True,
    frame_workers: int | None = None,
    compute_hash: bool = True,
) -> dict[str, object]:
    """Encode deterministic PNG frames as an H.264 MP4 using a local FFmpeg binary."""
    if max_bytes < 1:
        raise ValueError("Video byte limit must be positive.")
    if timeout_seconds < 1:
        raise ValueError("Video export timeout must be positive.")
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is not installed or was not found on PATH.")

    audio_directory = Path(
        audio_root or os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
    ).resolve()
    audio_paths: list[Path] = []
    for track in request.audio_tracks:
        audio_path = (audio_directory / track.file).resolve()
        if audio_directory not in audio_path.parents or not audio_path.is_file():
            raise ValueError(
                f"Audio file is missing or outside STORYRIG_AUDIO_ROOT: {track.file}"
            )
        audio_paths.append(audio_path)

    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = destination.with_name(f".{destination.name}.tmp.mp4")
    if progress_callback is not None:
        progress_callback(0, len(request.video_frame_times) + 1)
    stage_timings: dict[str, float] = {}
    stage_started = time.perf_counter()
    sequence = render_scene_sequence(request)
    stage_timings["scene_svg_generation"] = time.perf_counter() - stage_started
    video_frames = [
        frame
        for frame in sequence["frames"]
        if float(frame["time_seconds"]) < float(sequence["duration_seconds"]) - 1e-9
    ]
    frames_by_index = {int(frame["index"]): frame for frame in video_frames}
    try:
        with tempfile.TemporaryDirectory(prefix="storyrig-video-") as working:
            workdir = Path(working)
            total_frames = len(video_frames)
            total_units = total_frames + 1
            if progress_callback is not None:
                progress_callback(0, total_units)
            raster_backends: set[str] = set()
            raster_renderers: set[str] = set()
            raster_cache_hits = 0
            raster_cache_misses = 0
            verified_gpu_devices: set[str] = set()

            def rasterize_frame(
                frame: dict[str, object]
            ) -> tuple[int, Path, str, str, bool, bool, str | None]:
                index = int(frame["index"])
                svg = _resolve_asset_urls(str(frame["svg"]), Path(asset_root))
                rendered = rasterize_svg(
                    svg,
                    cache_root,
                    width=request.scene.width,
                    height=request.scene.height,
                )
                return (
                    index,
                    rendered.path,
                    rendered.backend,
                    rendered.renderer,
                    rendered.cache_hit,
                    rendered.gpu_verified,
                    rendered.gpu_device,
                )

            raster_backend_preference = os.environ.get(
                "STORYRIG_RASTER_BACKEND", "cpu"
            ).strip().lower()
            workers = (
                1
                if raster_backend_preference in {"skia-opengl", "chromium"}
                else (
                    max(1, min(len(video_frames), frame_workers))
                    if frame_workers is not None
                    else _frame_render_workers(len(video_frames))
                )
            )
            frame_iterator = iter(video_frames)
            pending = {}
            completed_frames = 0

            def submit_next(executor: ThreadPoolExecutor) -> bool:
                try:
                    frame = next(frame_iterator)
                except StopIteration:
                    return False
                future = executor.submit(rasterize_frame, frame)
                pending[future] = int(frame["index"])
                return True

            # Keep only a small multiple of the worker count in flight. Submitting
            # every frame at once retains hundreds of futures and SVG strings.
            raster_started = time.perf_counter()
            with ThreadPoolExecutor(
                max_workers=workers,
                thread_name_prefix="storyrig-raster",
            ) as executor:
                for _ in range(min(len(video_frames), workers * 2)):
                    submit_next(executor)
                while pending:
                    raise_if_cancelled(cancel_check)
                    completed, _ = wait(
                        tuple(pending),
                        return_when=FIRST_COMPLETED,
                    )
                    for future in completed:
                        pending.pop(future, None)
                        (
                            index,
                            rendered_path,
                            raster_backend,
                            raster_renderer,
                            cache_hit,
                            gpu_verified,
                            gpu_device,
                        ) = future.result()
                        raster_backends.add(raster_backend)
                        raster_renderers.add(raster_renderer)
                        if gpu_verified and gpu_device:
                            verified_gpu_devices.add(gpu_device)
                        if cache_hit:
                            raster_cache_hits += 1
                        else:
                            raster_cache_misses += 1
                        frame_path = workdir / f"frame_{index:06d}.png"
                        try:
                            # Cache and work directories often share a volume;
                            # hardlinks avoid copying large PNG files in that case.
                            os.link(rendered_path, frame_path)
                        except OSError:
                            shutil.copyfile(rendered_path, frame_path)
                        # Release each large SVG as soon as its PNG is ready.
                        frames_by_index[index].pop("svg", None)
                        completed_frames += 1
                        if progress_callback is not None:
                            progress_callback(completed_frames, total_units)
                        raise_if_cancelled(cancel_check)
                        submit_next(executor)

            stage_timings["svg_rasterization_and_png_cache"] = time.perf_counter() - raster_started
            command = [
                str(executable),
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "image2",
                "-framerate",
                str(request.fps),
                "-start_number",
                "0",
                "-i",
                str(workdir / "frame_%06d.png"),
            ]
            for audio_path in audio_paths:
                command.extend(["-i", str(audio_path)])
            command.extend([
                "-frames:v",
                str(len(video_frames)),
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            ])
            if audio_paths:
                command.extend([
                    "-filter_complex",
                    build_audio_filter_graph(request.audio_tracks),
                    "-map", "0:v:0",
                    "-map", "[aout]",
                    "-c:a", "aac",
                    "-b:a", "192k",
                ])
            else:
                command.append("-an")
            encoder, allow_fallback = _video_encoder(str(executable))
            command.extend([
                "-t", str(sequence["duration_seconds"]),
                "-c:v",
                encoder,
            ])
            if encoder == "h264_nvenc":
                command.extend([
                    "-preset", _nvenc_preset(),
                    "-cq", str(_nvenc_quality()),
                    "-b:v", "0",
                ])
            else:
                command.extend(["-preset", "medium", "-crf", "18"])
            command.extend([
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-fs",
                str(max_bytes),
                str(temporary_output),
            ])
            actual_encoder = encoder
            started = time.monotonic()
            try:
                _run_ffmpeg(
                    command,
                    timeout_seconds=timeout_seconds,
                    started=started,
                    cancel_check=cancel_check,
                    workdir=workdir,
                )
            except RuntimeError:
                if (
                    encoder != "h264_nvenc"
                    or not allow_fallback
                    or (cancel_check is not None and cancel_check())
                    or time.monotonic() - started >= timeout_seconds
                ):
                    raise
                temporary_output.unlink(missing_ok=True)
                fallback_command = list(command)
                fallback_command[fallback_command.index("-c:v") + 1] = "libx264"
                for option in ("-preset", "-cq", "-b:v"):
                    if option in fallback_command:
                        option_index = fallback_command.index(option)
                        del fallback_command[option_index : option_index + 2]
                actual_encoder = "libx264"
                fallback_command[-1:-1] = ["-preset", "medium", "-crf", "18"]
                _run_ffmpeg(
                    fallback_command,
                    timeout_seconds=timeout_seconds,
                    started=started,
                    cancel_check=cancel_check,
                    workdir=workdir,
                )
            stage_timings["ffmpeg_encode"] = time.perf_counter() - started
            if progress_callback is not None:
                progress_callback(total_units, total_units)

        if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
            raise RuntimeError("FFmpeg completed without producing an MP4 file.")
        size = temporary_output.stat().st_size
        if size >= max_bytes:
            raise ValueError(f"MP4 export exceeds {max_bytes} bytes.")
        validation_started = time.perf_counter()
        if validate_output and (shutil.which(str(executable)) or Path(executable).is_file()):
            validate_mp4_output(
                temporary_output,
                width=request.scene.width,
                height=request.scene.height,
                fps=request.fps,
                frame_count=len(video_frames),
                duration_seconds=float(sequence["duration_seconds"]),
                expect_audio=bool(audio_paths),
            )
        stage_timings["validation_and_finalize"] = time.perf_counter() - validation_started
        os.replace(temporary_output, destination)
    finally:
        temporary_output.unlink(missing_ok=True)

    hash_started = time.perf_counter()
    digest = None
    if compute_hash:
        digest_builder = hashlib.sha256()
        with destination.open("rb") as video_file:
            for chunk in iter(lambda: video_file.read(1024 * 1024), b""):
                digest_builder.update(chunk)
        digest = digest_builder.hexdigest()
    return {
        "path": destination,
        "sha256": digest,
        "size_bytes": destination.stat().st_size,
        "frame_count": len(video_frames),
        "fps": request.fps,
        "width": request.scene.width,
        "height": request.scene.height,
        "duration_seconds": sequence["duration_seconds"],
        "video_encoder": actual_encoder,
        "raster_backend": (
            next(iter(raster_backends))
            if len(raster_backends) == 1
            else "mixed" if raster_backends else "unknown"
        ),
        "raster_renderer": (
            next(iter(raster_renderers))
            if len(raster_renderers) == 1
            else "mixed" if raster_renderers else "unknown"
        ),
        "raster_gpu_verified": bool(verified_gpu_devices),
        "raster_gpu_devices": sorted(verified_gpu_devices),
        "stage_timings_seconds": {**stage_timings, "sha256": time.perf_counter() - hash_started},
        "stage_throughput_fps": {
            stage: round(len(video_frames) / elapsed, 2)
            for stage, elapsed in stage_timings.items()
            if stage in {"scene_svg_generation", "svg_rasterization_and_png_cache"}
            and elapsed > 0
        } | (
            {"ffmpeg_encode": round(len(video_frames) / stage_timings["ffmpeg_encode"], 2)}
            if stage_timings.get("ffmpeg_encode", 0) > 0
            else {}
        ),
        "raster_cache": {
            "hits": raster_cache_hits,
            "misses": raster_cache_misses,
            "hit_rate": (
                round(raster_cache_hits / (raster_cache_hits + raster_cache_misses), 4)
                if raster_cache_hits + raster_cache_misses
                else 0.0
            ),
        },
        "raster_workers": workers,
    }
