from __future__ import annotations

import json

from fastapi.testclient import TestClient
from PIL import Image

from storyrig.api.app import app


def test_asset_upload_list_search_and_download(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    source = tmp_path / "forest.png"
    Image.new("RGB", (320, 160), "green").save(source)
    provenance = {
        "source_kind": "user_upload",
        "creator": "tester",
        "source_reference": "fixture",
    }
    license_data = {"license_name": "CC0-1.0", "attribution": "Test image"}

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/assets",
            files={"file": ("forest.png", source.read_bytes(), "image/png")},
            data={
                "name": "Forest Background",
                "asset_id": "forest_bg",
                "tags": "environment,forest",
                "provenance": json.dumps(provenance),
                "license": json.dumps(license_data),
            },
        )
        assert response.status_code == 201
        uploaded = response.json()
        assert uploaded["id"] == "forest_bg"
        assert uploaded["tags"] == ["environment", "forest"]

        listing = client.get("/api/v1/assets", params={"q": "forest", "tag": "environment"})
        assert listing.status_code == 200
        assert [item["id"] for item in listing.json()["assets"]] == ["forest_bg"]

        detail = client.get("/api/v1/assets/forest_bg")
        assert detail.status_code == 200
        assert detail.json()["license"]["license_name"] == "CC0-1.0"

        thumbnail = client.get("/api/v1/assets/forest_bg/thumbnail")
        assert thumbnail.status_code == 200
        assert thumbnail.headers["content-type"] == "image/webp"

        original = client.get("/api/v1/assets/forest_bg/file")
        assert original.status_code == 200
        assert original.headers["content-type"] == "image/png"
        assert original.headers["cache-control"] == "public, max-age=31536000, immutable"
        assert uploaded["sha256"] in original.headers["etag"]
        assert original.headers["cache-control"] == "public, max-age=31536000, immutable"
        assert uploaded["sha256"] in original.headers["etag"]


def test_asset_api_returns_404_for_unknown_asset(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    with TestClient(app) as client:
        assert client.get("/api/v1/assets/missing").status_code == 404
        assert client.get("/api/v1/assets/missing/thumbnail").status_code == 404


def test_asset_upload_rejects_invalid_metadata(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    source = tmp_path / "image.png"
    Image.new("RGB", (4, 4), "red").save(source)
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/assets",
            files={"file": ("image.png", source.read_bytes(), "image/png")},
            data={
                "name": "Image",
                "provenance": "{bad json",
                "license": '{"license_name":"CC0"}',
            },
        )
    assert response.status_code == 422
