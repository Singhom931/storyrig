from __future__ import annotations

import base64
import sys
import types

import pytest

from storyrig.render.gpu_raster import embed_local_svg_images
from storyrig.render.raster import _verified_nvidia_device, rasterize_svg


def test_embed_local_svg_image_as_data_uri(tmp_path):
    image = tmp_path / "background.png"
    image.write_bytes(b"fake-png-bytes")
    svg = f'<svg><image href="{image.as_uri()}"/></svg>'.encode()

    result = embed_local_svg_images(svg).decode()

    expected = base64.b64encode(b"fake-png-bytes").decode("ascii")
    assert f"data:image/png;base64,{expected}" in result
    assert "file://" not in result


def test_embed_local_svg_image_rejects_missing_asset(tmp_path):
    missing = (tmp_path / "missing.png").as_uri()
    with pytest.raises(RuntimeError, match="does not exist"):
        embed_local_svg_images(f'<svg><image href="{missing}"/></svg>'.encode())


def test_gpu_backend_is_selected_and_cached_separately(tmp_path, monkeypatch):
    calls = []

    def fake_gpu(svg, width, height, output):
        calls.append((svg, width, height))
        output.write_bytes(bytes([137, 80, 78, 71, 13, 10, 26, 10]) + b"GPU")
        return "NVIDIA Test Renderer"

    fake_module = types.ModuleType("storyrig.render.gpu_raster")
    fake_module.rasterize_svg_gpu = fake_gpu
    monkeypatch.setitem(sys.modules, "storyrig.render.gpu_raster", fake_module)
    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "skia-opengl")

    first = rasterize_svg("<svg/>", tmp_path / "cache", width=320, height=180)
    second = rasterize_svg("<svg/>", tmp_path / "cache", width=320, height=180)

    assert len(calls) == 1
    assert first.path == second.path
    assert first.cache_hit is False
    assert first.backend == "skia-opengl"
    assert first.renderer == "NVIDIA Test Renderer"
    assert first.gpu_verified is True
    assert first.gpu_device == "NVIDIA Test Renderer"
    assert second.cache_hit is True
    assert second.renderer == first.renderer
    assert second.renderer == "NVIDIA Test Renderer"
    assert second.gpu_verified is True
    assert second.gpu_device == "NVIDIA Test Renderer"


def test_raster_backend_rejects_unknown_value(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "cuda-magic")
    with pytest.raises(
        ValueError, match="must be cpu, skia-opengl, or chromium"
    ):
        rasterize_svg("<svg/>", tmp_path, width=320, height=180)



def test_gpu_device_is_only_reported_for_verified_nvidia_renderers():
    assert (
        _verified_nvidia_device("skia-opengl", "NVIDIA GeForce RTX 3050 Laptop GPU")
        == "NVIDIA GeForce RTX 3050 Laptop GPU"
    )
    assert (
        _verified_nvidia_device(
            "chromium", "Chromium (ANGLE (NVIDIA, NVIDIA GeForce RTX 3050))"
        )
        == "ANGLE (NVIDIA, NVIDIA GeForce RTX 3050)"
    )
    assert _verified_nvidia_device("chromium", "Chromium") is None
    assert _verified_nvidia_device("skia-opengl", "llvmpipe (LLVM 18.1.0)") is None
    assert _verified_nvidia_device("skia-opengl", "Intel UHD Graphics") is None
    assert _verified_nvidia_device("cpu", "CairoSVG") is None
