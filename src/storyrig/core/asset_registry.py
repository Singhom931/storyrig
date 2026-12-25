from __future__ import annotations

import json
from pathlib import Path

from storyrig.core.assets import AssetRecord


def _asset_directory(asset_root: str | Path, asset_id: str) -> Path:
    if not asset_id or not all(char.isalnum() or char in "_-" for char in asset_id):
        raise ValueError("Invalid asset ID.")
    root = Path(asset_root).resolve()
    directory = (root / asset_id).resolve()
    if directory.parent != root:
        raise ValueError("Invalid asset path.")
    return directory


def get_image_asset(asset_root: str | Path, asset_id: str) -> AssetRecord | None:
    directory = _asset_directory(asset_root, asset_id)
    metadata_path = directory / "metadata.json"
    if not metadata_path.is_file():
        return None
    return AssetRecord.model_validate_json(metadata_path.read_text(encoding="utf-8"))


def list_image_assets(
    asset_root: str | Path,
    *,
    query: str | None = None,
    tags: list[str] | None = None,
) -> list[AssetRecord]:
    root = Path(asset_root)
    if not root.exists():
        return []
    search = (query or "").strip().casefold()
    wanted_tags = {tag.strip().casefold() for tag in (tags or []) if tag.strip()}
    records: list[AssetRecord] = []
    for metadata_path in sorted(root.glob("*/metadata.json")):
        try:
            record = AssetRecord.model_validate_json(
                metadata_path.read_text(encoding="utf-8")
            )
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if search and search not in record.name.casefold() and search not in record.id.casefold():
            continue
        if wanted_tags and not wanted_tags.issubset(set(record.tags)):
            continue
        records.append(record)
    return records
