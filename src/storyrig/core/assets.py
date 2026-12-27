from __future__ import annotations

import hashlib
import json
import os
import shutil
import uuid
from pathlib import Path
from typing import Literal

from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict, Field


class AssetProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_kind: Literal["created", "third_party", "user_upload", "ai_generated"]
    creator: str | None = None
    source_reference: str | None = None
    notes: str = ""


class AssetLicense(BaseModel):
    model_config = ConfigDict(extra="forbid")

    license_name: str = Field(min_length=1, max_length=120)
    attribution: str = ""
    source_url: str | None = None
    usage_notes: str = ""


class AssetRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=160)
    filename: str
    media_type: Literal["image/png", "image/jpeg", "image/webp", "image/gif"]
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    size_bytes: int = Field(gt=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    thumbnail_path: str
    original_path: str
    tags: list[str] = Field(default_factory=list)
    provenance: AssetProvenance
    license: AssetLicense


_FORMATS: dict[str, tuple[str, str]] = {
    "PNG": ("image/png", ".png"),
    "JPEG": ("image/jpeg", ".jpg"),
    "WEBP": ("image/webp", ".webp"),
    "GIF": ("image/gif", ".gif"),
}
_MAX_IMAGE_BYTES = 50 * 1024 * 1024
_MAX_IMAGE_PIXELS = 16_000_000
_THUMBNAIL_SIZE = (256, 256)


def import_image_asset(
    source_path: str | Path,
    asset_root: str | Path,
    *,
    asset_id: str,
    name: str,
    tags: list[str] | None = None,
    provenance: AssetProvenance,
    license: AssetLicense,
) -> AssetRecord:
    """Validate, hash, copy, and thumbnail a raster image into the asset library."""
    if not asset_id or not all(char.isalnum() or char in "_-" for char in asset_id):
        raise ValueError("Asset ID may contain only letters, digits, underscores, and hyphens.")
    if not name.strip():
        raise ValueError("Asset name cannot be blank.")

    source = Path(source_path)
    if not source.is_file():
        raise FileNotFoundError(f"Asset source does not exist: {source}")
    size_bytes = source.stat().st_size
    if size_bytes <= 0 or size_bytes > _MAX_IMAGE_BYTES:
        raise ValueError("Image file must be between 1 byte and 50 MiB.")

    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    try:
        with Image.open(source) as image:
            image_format = (image.format or "").upper()
            if image_format not in _FORMATS:
                raise ValueError("Only PNG, JPEG, WebP, and GIF images are supported.")
            if image.width * image.height > _MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions cannot exceed 16 million pixels.")
            image.seek(0)
            oriented = ImageOps.exif_transpose(image).convert("RGBA")
            width, height = oriented.size
            if width <= 0 or height <= 0:
                raise ValueError("Image dimensions must be positive.")
            thumbnail = oriented.copy()
            thumbnail.thumbnail(_THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Source file is not a readable image.") from exc

    media_type, extension = _FORMATS[image_format]
    root = Path(asset_root)
    destination = root / asset_id
    if destination.exists():
        raise FileExistsError(f"Asset '{asset_id}' already exists.")

    clean_tags = sorted({tag.strip().lower() for tag in (tags or []) if tag.strip()})
    record = AssetRecord(
        id=asset_id,
        name=name.strip(),
        filename=source.name,
        media_type=media_type,
        sha256=digest.hexdigest(),
        size_bytes=size_bytes,
        width=width,
        height=height,
        thumbnail_path=f"{asset_id}/thumbnail.webp",
        original_path=f"{asset_id}/original{extension}",
        tags=clean_tags,
        provenance=provenance,
        license=license,
    )

    root.mkdir(parents=True, exist_ok=True)
    staging = root / f".{asset_id}.{uuid.uuid4().hex}.tmp"
    try:
        staging.mkdir()
        shutil.copyfile(source, staging / f"original{extension}")
        thumbnail.save(staging / "thumbnail.webp", format="WEBP", quality=82, method=6)
        (staging / "metadata.json").write_text(
            json.dumps(record.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.replace(staging, destination)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return record
