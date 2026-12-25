from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from storyrig.render.archive import _resolve_asset_urls
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import SceneRenderRequest, render_scene_sequence


def export_scene_video(
    request: SceneRenderRequest,
    output_path: str | Path,
    *,
    cache_root: str | Path,
    asset_root: str | Path,
    ffmpeg_path: str | None = None,
    max_bytes: int = 512 * 1024 * 1024,
    max_total_pixels: int = 120_000_000,
    timeout_seconds: int = 900,
    progress_callback: Callable[[int, int], None] | None = None,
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
    try:
        with tempfile.TemporaryDirectory(prefix="storyrig-video-") as working:
            workdir = Path(working)
            total_frames = len(sequence["frames"])
            total_units = total_frames + 1
            if progress_callback is not None:
                progress_callback(0, total_units)
            for frame in sequence["frames"]:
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
                "-frames:v",
                str(sequence["frame_count"]),
                "-an",
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-fs",
                str(max_bytes),
                str(temporary_output),
            ]
            try:
                subprocess.run(
                    command,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=timeout_seconds,
                    cwd=workdir,
                )
                if progress_callback is not None:
                    progress_callback(total_units, total_units)
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError(
                    f"FFmpeg video export exceeded {timeout_seconds} seconds."
                ) from exc
            except subprocess.CalledProcessError as exc:
                detail = (exc.stderr or "FFmpeg encoding failed.").strip()[-2000:]
                raise RuntimeError(detail) from exc

        if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
            raise RuntimeError("FFmpeg completed without producing an MP4 file.")
        size = temporary_output.stat().st_size
        if size >= max_bytes:
            raise ValueError(f"MP4 export exceeds {max_bytes} bytes.")
        os.replace(temporary_output, destination)
    finally:
        temporary_output.unlink(missing_ok=True)

    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    return {
        "path": destination,
        "sha256": digest,
        "size_bytes": destination.stat().st_size,
        "frame_count": sequence["frame_count"],
        "fps": request.fps,
        "width": request.scene.width,
        "height": request.scene.height,
        "duration_seconds": sequence["duration_seconds"],
    }
