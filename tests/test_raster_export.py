import pytest

from storyrig.render.raster import rasterize_svg

SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="10">'
    '<rect width="20" height="10" fill="#ffffff"/></svg>'
)


def test_raster_export_creates_png_and_reuses_content_cache(tmp_path):
    first = rasterize_svg(SVG, tmp_path, width=40, height=20)
    second = rasterize_svg(SVG, tmp_path, width=40, height=20)

    assert first.path.is_file()
    assert first.path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert first.cache_hit is False
    assert second.cache_hit is True
    assert first.sha256 == second.sha256
    assert first.path == second.path


def test_raster_cache_key_includes_output_dimensions(tmp_path):
    small = rasterize_svg(SVG, tmp_path, width=40, height=20)
    large = rasterize_svg(SVG, tmp_path, width=80, height=40)

    assert small.sha256 != large.sha256
    assert small.path != large.path


@pytest.mark.parametrize(("width", "height"), [(0, 10), (10, 0), (7681, 10), (10, 4321)])
def test_raster_export_rejects_out_of_bounds_dimensions(tmp_path, width, height):
    with pytest.raises(ValueError, match="Raster dimensions"):
        rasterize_svg(SVG, tmp_path, width=width, height=height)



def test_raster_export_preserves_nested_charai_svg_layer(tmp_path, monkeypatch):
    """Production rasterization must retain actors embedded as nested SVG roots."""
    from PIL import Image

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "cpu")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20" '
        'viewBox="0 0 40 20">'
        '<rect width="40" height="20" fill="#ffffff"/>'
        '<g data-camera-framing="true" transform="translate(0 0) scale(1)">'
        '<ns0:svg xmlns:ns0="http://www.w3.org/2000/svg" '
        'data-charai-layer="true" x="10" y="0" width="20" height="20" '
        'viewBox="0 0 20 20" preserveAspectRatio="xMidYMid meet">'
        '<ns0:circle cx="10" cy="10" r="8" fill="#ff0000"/>'
        '</ns0:svg></g></svg>'
    )

    rendered = rasterize_svg(svg, tmp_path, width=40, height=20)
    with Image.open(rendered.path) as image:
        image = image.convert("RGB")
        assert image.getpixel((20, 10)) == (255, 0, 0)
        assert image.getpixel((2, 10)) == (255, 255, 255)
