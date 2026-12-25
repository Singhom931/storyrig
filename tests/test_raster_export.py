from pathlib import Path

import pytest

from storyrig.render.raster import rasterize_svg


SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="10">'
    '<rect width="20" height="10" fill="#ffffff"/></svg>'
)


def test_raster_export_creates_png_and_reuses_content_cache(tmp_path: Path):
    first = rasterize_svg(SVG, tmp_path, width=40, height=20)
    second = rasterize_svg(SVG, tmp_path, width=40, height=20)

    assert first.path.is_file()
    assert first.path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert first.cache_hit is False
    assert second.cache_hit is True
    assert first.sha256 == second.sha256
    assert first.path == second.path


def test_raster_cache_key_includes_output_dimensions(tmp_path: Path):
    small = rasterize_svg(SVG, tmp_path, width=40, height=20)
    large = rasterize_svg(SVG, tmp_path, width=80, height=40)

    assert small.sha256 != large.sha256
    assert small.path != large.path


@pytest.mark.parametrize(("width", "height"), [(0, 10), (10, 0), (7681, 10), (10, 4321)])
def test_raster_export_rejects_out_of_bounds_dimensions(tmp_path: Path, width: int, height: int):
    with pytest.raises(ValueError, match="Raster dimensions"):
        rasterize_svg(SVG, tmp_path, width=width, height=height)
