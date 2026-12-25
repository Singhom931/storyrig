from __future__ import annotations

import hashlib
import json
import re
import zipfile
from collections.abc import Callable
from html import escape
from pathlib import Path

from storyrig.core.asset_registry import get_image_asset
from storyrig.render.cancellation import raise_if_cancelled
from storyrig.render.raster import rasterize_svg
from storyrig.render.scene_svg import SceneRenderRequest, render_scene_sequence


def _resolve_asset_urls(svg: str, asset_root: Path) -> str:
    root = asset_root.resolve()

    def resolve(match: re.Match[str]) -> str:
        asset_id = match.group(1)
        record = get_image_asset(root, asset_id)
        if record is None:
            raise ValueError(f"Unknown image asset: {asset_id}")
        path = (root / record.original_path).resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError(f"Image asset file is missing or outside its registry: {asset_id}")
        return f'href="{escape(path.as_uri(), quote=True)}"'

    return re.sub(r'href="/api/v1/assets/([a-zA-Z0-9_-]+)/file"', resolve, svg)


def export_scene_zip(
    request: SceneRenderRequest,
    archive_path: str | Path,
    *,
    cache_root: str | Path,
    asset_root: str | Path,
    max_bytes: int = 256 * 1024 * 1024,
    progress_callback: Callable[[int, int], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> dict[str, object]:
    """Write a bounded, deterministic PNG frame archive and JSON manifest."""
    if max_bytes < 1:
        raise ValueError("Archive byte limit must be positive.")
    archive = Path(archive_path)
    archive.parent.mkdir(parents=True, exist_ok=True)
    sequence = render_scene_sequence(request)
    manifest: dict[str, object] = {
        "schema_version": 1,
        "scene_id": sequence["scene_id"],
        "timeline_id": sequence["timeline_id"],
        "fps": sequence["fps"],
        "duration_seconds": sequence["duration_seconds"],
        "frame_count": sequence["frame_count"],
        "width": sequence["width"],
        "height": sequence["height"],
        "frames": [],
    }
    frame_manifest: list[dict[str, object]] = []
    try:
        with zipfile.ZipFile(
            archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
        ) as bundle:
            total_frames = len(sequence["frames"])
            if progress_callback is not None:
                progress_callback(0, total_frames)
            for frame in sequence["frames"]:
                raise_if_cancelled(cancel_check)
                index = int(frame["index"])
                svg = _resolve_asset_urls(str(frame["svg"]), Path(asset_root))
                rendered = rasterize_svg(
                    svg,
                    cache_root,
                    width=request.scene.width,
                    height=request.scene.height,
                )
                if rendered.path.stat().st_size + archive.stat().st_size > max_bytes:
                    raise ValueError(f"PNG sequence export exceeds {max_bytes} bytes.")
                member = f"frames/frame_{index:06d}.png"
                bundle.write(rendered.path, member, compress_type=zipfile.ZIP_STORED)
                frame_manifest.append(
                    {
                        "index": index,
                        "time_seconds": frame["time_seconds"],
                        "file": member,
                        "sha256": hashlib.sha256(rendered.path.read_bytes()).hexdigest(),
                        "events": frame["events"],
                    }
                )
                if progress_callback is not None:
                    progress_callback(index + 1, total_frames)
                raise_if_cancelled(cancel_check)
                if archive.stat().st_size > max_bytes:
                    raise ValueError(f"PNG sequence export exceeds {max_bytes} bytes.")
            manifest["frames"] = frame_manifest
            payload = json.dumps(
                manifest, ensure_ascii=False, sort_keys=True, indent=2
            ).encode("utf-8")
            if archive.stat().st_size + len(payload) > max_bytes:
                raise ValueError(f"PNG sequence export exceeds {max_bytes} bytes.")
            bundle.writestr("manifest.json", payload, compress_type=zipfile.ZIP_DEFLATED)
        if archive.stat().st_size > max_bytes:
            raise ValueError(f"PNG sequence export exceeds {max_bytes} bytes.")
    except Exception:
        archive.unlink(missing_ok=True)
        raise
    return {
        "path": archive,
        "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "size_bytes": archive.stat().st_size,
        "frame_count": len(frame_manifest),
    }
