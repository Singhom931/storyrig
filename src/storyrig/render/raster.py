from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import NamedTuple


class RasterizedFrame(NamedTuple):
    path: Path
    sha256: str
    cache_hit: bool
    width: int
    height: int
    backend: str = "cairosvg"
    renderer: str = "CairoSVG"
    gpu_verified: bool = False
    gpu_device: str | None = None


def _verified_nvidia_device(backend: str, renderer: str) -> str | None:
    """Return a device only when the active context identifies NVIDIA hardware."""
    lowered = renderer.lower()
    software_markers = (
        "swiftshader",
        "llvmpipe",
        "softpipe",
        "software rasterizer",
    )
    if any(marker in lowered for marker in software_markers):
        return None
    if "nvidia" not in lowered:
        return None
    if backend == "skia-opengl":
        return renderer
    if backend == "chromium" and renderer.startswith("Chromium ("):
        return renderer.removeprefix("Chromium (").removesuffix(")")
    return None


def rasterize_svg(
    svg: str,
    cache_root: str | Path,
    *,
    width: int,
    height: int,
) -> RasterizedFrame:
    """Rasterize renderer-owned SVG into a content-addressed, atomically cached PNG."""
    if not 1 <= width <= 7680 or not 1 <= height <= 4320:
        raise ValueError("Raster dimensions must be within 1x1 and 7680x4320.")

    backend = os.environ.get("STORYRIG_RASTER_BACKEND", "cpu").strip().lower()
    if backend not in {"cpu", "skia-opengl", "chromium"}:
        raise ValueError(
            "STORYRIG_RASTER_BACKEND must be cpu, skia-opengl, or chromium."
        )

    payload = svg.encode("utf-8")
    digest = hashlib.sha256(
        b"storyrig-raster-v4\0"
        + backend.encode("ascii")
        + b"\0"
        + width.to_bytes(4, "big")
        + height.to_bytes(4, "big")
        + payload
    ).hexdigest()
    root = Path(cache_root)
    root.mkdir(parents=True, exist_ok=True)
    destination = root / f"{digest}.png"

    metadata_path = root / f"{digest}.json"
    if destination.is_file() and metadata_path.is_file():
        try:
            with destination.open("rb") as stream:
                valid_png = stream.read(8) == b"\x89PNG\r\n\x1a\n"
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            cached_renderer = metadata.get("renderer")
            if valid_png and isinstance(cached_renderer, str) and cached_renderer:
                return RasterizedFrame(
                    destination,
                    digest,
                    True,
                    width,
                    height,
                    backend,
                    cached_renderer,
                    _verified_nvidia_device(backend, cached_renderer) is not None,
                    _verified_nvidia_device(backend, cached_renderer),
                )
        except (OSError, ValueError, TypeError):
            pass
    # A PNG without matching renderer metadata cannot provide truthful
    # device diagnostics, so regenerate it instead of inventing a label.
    destination.unlink(missing_ok=True)
    metadata_path.unlink(missing_ok=True)

    renderer = "CairoSVG"
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=root, prefix=f".{digest}.", suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        if backend == "skia-opengl":
            try:
                from storyrig.render.gpu_raster import rasterize_svg_gpu
            except ImportError as exc:
                raise RuntimeError(
                    "GPU rasterization requires the optional gpu-raster dependencies. "
                    'Install with pip install -e ".[gpu-raster]".'
                ) from exc
            renderer = rasterize_svg_gpu(payload, width, height, temporary_path)
        elif backend == "chromium":
            try:
                from storyrig.render.chromium_raster import rasterize_svg_chromium
            except ImportError as exc:
                raise RuntimeError(
                    "Chromium rasterization requires the optional chromium-raster dependency. "
                    'Install with pip install -e ".[chromium-raster]" and run '
                    "python -m playwright install chromium."
                ) from exc
            renderer = rasterize_svg_chromium(
                svg, width, height, temporary_path
            )
        else:
            try:
                import cairosvg
            except ImportError as exc:
                raise RuntimeError(
                    "Raster export requires the optional CairoSVG renderer dependency."
                ) from exc
            cairosvg.svg2png(
                bytestring=payload,
                write_to=str(temporary_path),
                output_width=width,
                output_height=height,
            )
        with temporary_path.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise RuntimeError("SVG rasterizer did not produce a valid PNG.")
        os.replace(temporary_path, destination)
        metadata_temp: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=root,
                prefix=f".{metadata_path.name}.",
                suffix=".tmp",
                mode="w",
                encoding="utf-8",
                delete=False,
            ) as metadata_file:
                metadata_temp = Path(metadata_file.name)
                metadata_file.write(json.dumps({"renderer": renderer}, sort_keys=True))
            os.replace(metadata_temp, metadata_path)
        finally:
            if metadata_temp is not None:
                metadata_temp.unlink(missing_ok=True)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    gpu_device = _verified_nvidia_device(backend, renderer)
    return RasterizedFrame(
        destination,
        digest,
        False,
        width,
        height,
        backend,
        renderer,
        gpu_device is not None,
        gpu_device,
    )
