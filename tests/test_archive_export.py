import io
import json
import zipfile

import pytest
from fastapi.testclient import TestClient

from storyrig.animation.timeline import AnimationTimeline
from storyrig.api.app import app
from storyrig.render.archive import export_scene_zip
from storyrig.render.scene_svg import ScenePreviewRequest, SceneRenderRequest

client = TestClient(app)


def make_request() -> SceneRenderRequest:
    return SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="zip_scene", title="ZIP scene", width=320, height=180
        ),
        timeline=AnimationTimeline(id="zip_timeline", duration_seconds=1),
        fps=2,
    )


def test_scene_zip_export_contains_png_frames_and_manifest(tmp_path):
    request = make_request()
    archive = tmp_path / "scene.zip"
    result = export_scene_zip(
        request,
        archive,
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
    )

    assert result["frame_count"] == 3
    assert result["size_bytes"] == archive.stat().st_size
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.namelist() == [
            "frames/frame_000000.png",
            "frames/frame_000001.png",
            "frames/frame_000002.png",
            "manifest.json",
        ]
        manifest = json.loads(bundle.read("manifest.json"))
        assert manifest["schema_version"] == 1
        assert manifest["fps"] == 2
        assert manifest["frame_count"] == 3
        assert len(manifest["frames"]) == 3
        assert all(
            bundle.read(frame["file"]).startswith(b"\x89PNG\r\n\x1a\n")
            for frame in manifest["frames"]
        )


def test_scene_zip_export_enforces_archive_byte_budget(tmp_path):
    archive = tmp_path / "too-large.zip"
    with pytest.raises(ValueError, match="exceeds"):
        export_scene_zip(
            make_request(),
            archive,
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            max_bytes=1,
        )
    assert not archive.exists()


def test_scene_zip_export_api_returns_download_and_metadata(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    response = client.post(
        "/api/v1/scenes/render.zip",
        json=make_request().model_dump(mode="json"),
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert response.headers["x-storyrig-frame-count"] == "3"
    assert int(response.headers["x-storyrig-export-bytes"]) == len(response.content)
    with zipfile.ZipFile(io.BytesIO(response.content)) as bundle:
        assert "manifest.json" in bundle.namelist()
        assert len([name for name in bundle.namelist() if name.endswith(".png")]) == 3


def test_scene_zip_export_removes_partial_archive_when_cancelled(tmp_path):
    from storyrig.render.cancellation import RenderCancelledError

    archive = tmp_path / "cancelled.zip"
    with pytest.raises(RenderCancelledError, match="cancellation requested"):
        export_scene_zip(
            make_request(),
            archive,
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            cancel_check=lambda: True,
        )
    assert not archive.exists()
