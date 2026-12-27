from __future__ import annotations

import json

import pytest
from PIL import Image

import storyrig.core.assets as assets
from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset


def metadata():
    return {
        "provenance": AssetProvenance(
            source_kind="user_upload", creator="StoryRig test", source_reference="fixture"
        ),
        "license": AssetLicense(license_name="CC0-1.0", attribution="Test fixture"),
    }


def test_import_image_creates_original_thumbnail_and_metadata(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (640, 320), "orange").save(source)

    record = import_image_asset(
        source,
        tmp_path / "library",
        asset_id="forest_bg",
        name="Forest Background",
        tags=["Environment", " forest ", "environment"],
        **metadata(),
    )

    asset_dir = tmp_path / "library" / "forest_bg"
    assert record.width == 640
    assert record.height == 320
    assert record.tags == ["environment", "forest"]
    assert len(record.sha256) == 64
    assert (asset_dir / "original.png").is_file()
    assert (asset_dir / "thumbnail.webp").is_file()
    saved = json.loads((asset_dir / "metadata.json").read_text(encoding="utf-8"))
    assert saved["sha256"] == record.sha256
    assert saved["license"]["license_name"] == "CC0-1.0"
    with Image.open(asset_dir / "thumbnail.webp") as thumbnail:
        assert thumbnail.size == (256, 128)


def test_import_rejects_unsupported_or_corrupt_files(tmp_path):
    source = tmp_path / "not-image.txt"
    source.write_text("not an image", encoding="utf-8")
    with pytest.raises(ValueError, match="readable image|supported"):
        import_image_asset(
            source, tmp_path / "library", asset_id="bad", name="Bad", **metadata()
        )


def test_import_rejects_duplicate_asset_ids(tmp_path):
    source = tmp_path / "source.webp"
    Image.new("RGB", (8, 8), "blue").save(source, format="WEBP")
    args = dict(asset_id="duplicate", name="Duplicate", **metadata())
    import_image_asset(source, tmp_path / "library", **args)
    with pytest.raises(FileExistsError, match="already exists"):
        import_image_asset(source, tmp_path / "library", **args)


def test_import_rejects_invalid_id_and_oversized_input(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (8, 8), "blue").save(source)
    args = dict(name="Test", **metadata())
    with pytest.raises(ValueError, match="Asset ID"):
        import_image_asset(source, tmp_path / "library", asset_id="../escape", **args)


def test_import_rejects_excessive_pixel_count_before_decoding(tmp_path, monkeypatch):
    source = tmp_path / "source.png"
    source.write_bytes(b"image placeholder")

    class ImageHeader:
        format = "PNG"
        width = 5000
        height = 5000

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def seek(self, _frame):
            raise AssertionError("oversized image must be rejected before decoding")

    monkeypatch.setattr(assets.Image, "open", lambda _source: ImageHeader())

    with pytest.raises(ValueError, match="16 million pixels"):
        import_image_asset(
            source,
            tmp_path / "library",
            asset_id="large",
            name="Large image",
            **metadata(),
        )
