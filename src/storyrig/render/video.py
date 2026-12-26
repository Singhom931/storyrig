from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

from storyrig.render.archive import _resolve_asset_urls
from storyrig.render.audio_mix import build_audio_filter_graph
from storyrig.render.cancellation import raise_if_cancelled
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import SceneRenderRequest, render_scene_sequence
from storyrig.render.validation import validate_mp4_output


def export_scene_video(
    request: SceneRenderRequest,
    output_path: str | Path,
    *,
    cache_root: str | Path,
    asset_root: str | Path,
    audio_root: str | Path | None = None,
    ffmpeg_path: str | None = None,
    max_bytes: int = 512 * 1024 * 1024,
    max_total_pixels: int = 120_000_000,
    timeout_seconds: int = 900,
    progress_callback: Callable[[int, int], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> dict[str, object]:
    """Encode deterministic PNG frames as an H.264 MP4 using a local FFmpeg binary."""
    if max_bytes < 1:
        raise ValueError("Video byte limit must be positive.")
    if max_total_pixels < 1:
        raise ValueError("Video pixel budget must be positive.")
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

    sequence = render_scene_sequence(request)
    total_pixels = request.scene.width * request.scene.height * int(sequence["frame_count"])
    if total_pixels > max_total_pixels:
        raise ValueError(
            f"Video export requires {total_pixels} pixels, exceeding "
            f"max_total_pixels={max_total_pixels}."
        )
    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = destination.with_name(f".{destination.name}.tmp.mp4")
    video_frames = [
        frame
        for frame in sequence["frames"]
        if float(frame["time_seconds"]) < float(sequence["duration_seconds"]) - 1e-9
    ]
    try:
        with tempfile.TemporaryDirectory(prefix="storyrig-video-") as working:
            workdir = Path(working)
            total_frames = len(video_frames)
            total_units = total_frames + 1
            if progress_callback is not None:
                progress_callback(0, total_units)
            for frame in video_frames:
                raise_if_cancelled(cancel_check)
                index = int(frame["index"])
                svg = _resolve_asset_urls(str(frame["svg"]), Path(asset_root))
                rendered = rasterize_svg(
                    svg,
                    cache_root,
                    width=request.scene.width,
                    height=request.scene.height,
                )
                (workdir / f"frame_{index:06d}.png").write_bytes(
                    rendered.path.read_bytes()
                )
                if progress_callback is not None:
                    progress_callback(index + 1, total_units)
                raise_if_cancelled(cancel_check)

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
            command.extend([
                "-t", str(sequence["duration_seconds"]),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-fs",
                str(max_bytes),
                str(temporary_output),
            ])
            started = time.monotonic()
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
                        raise RuntimeError(detail or "FFmpeg encoding failed.")
                    raise_if_cancelled(cancel_check)
                    if progress_callback is not None:
                        progress_callback(total_units, total_units)
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.wait()

        if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
            raise RuntimeError("FFmpeg completed without producing an MP4 file.")
        size = temporary_output.stat().st_size
        if size >= max_bytes:
            raise ValueError(f"MP4 export exceeds {max_bytes} bytes.")
        if shutil.which(str(executable)) or Path(executable).is_file():
            validate_mp4_output(
                temporary_output,
                width=request.scene.width,
                height=request.scene.height,
                fps=request.fps,
                frame_count=len(video_frames),
                duration_seconds=float(sequence["duration_seconds"]),
                expect_audio=bool(audio_paths),
            )
        os.replace(temporary_output, destination)
    finally:
        temporary_output.unlink(missing_ok=True)

    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    return {
        "path": destination,
        "sha256": digest,
        "size_bytes": destination.stat().st_size,
        "frame_count": len(video_frames),
        "fps": request.fps,
        "width": request.scene.width,
        "height": request.scene.height,
        "duration_seconds": sequence["duration_seconds"],
    }
