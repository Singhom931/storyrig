from __future__ import annotations

import hashlib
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

    payload = svg.encode("utf-8")
    digest = hashlib.sha256(
        b"storyrig-raster-v1\0"
        + width.to_bytes(4, "big")
        + height.to_bytes(4, "big")
        + payload
    ).hexdigest()
    root = Path(cache_root)
    root.mkdir(parents=True, exist_ok=True)
    destination = root / f"{digest}.png"

    if destination.is_file():
        with destination.open("rb") as stream:
            if stream.read(8) == b"\x89PNG\r\n\x1a\n":
                return RasterizedFrame(destination, digest, True, width, height)
        destination.unlink(missing_ok=True)

    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError(
            "Raster export requires the optional CairoSVG renderer dependency."
        ) from exc

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=root, prefix=f".{digest}.", suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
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
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return RasterizedFrame(destination, digest, False, width, height)
