from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError

from storyrig.animation.timeline import AnimationTimeline, TimelineEvent
from storyrig.api.app import app
from storyrig.render.contact_sheet import (
    SceneContactSheetRequest,
    render_scene_contact_sheet,
)
from storyrig.render.scene_svg import ScenePreviewRequest


def make_request(**overrides) -> SceneContactSheetRequest:
    values = {
        "scene": ScenePreviewRequest(
            id="contact_sheet",
            title="Contact sheet",
            width=320,
            height=180,
        ),
        "timeline": AnimationTimeline(
            id="timeline",
            duration_seconds=1,
            events=[
                TimelineEvent(id="start", time_seconds=0, name="scene.start"),
                TimelineEvent(id="middle", time_seconds=0.5, name="sound.hit"),
                TimelineEvent(id="end", time_seconds=1, name="scene.end"),
            ],
        ),
        "sample_count": 3,
        "columns": 2,
        "thumbnail_width": 240,
    }
    values.update(overrides)
    return SceneContactSheetRequest(**values)


def test_contact_sheet_samples_timeline_and_is_deterministic():
    request = make_request()
    rasterized_sizes = []

    def rasterize(_svg, width, height):
        rasterized_sizes.append((width, height))
        return Image.new("RGB", (width, height), "#6A8CAF")

    first = render_scene_contact_sheet(request, rasterize=rasterize)
    second = render_scene_contact_sheet(request, rasterize=rasterize)

    assert first.sample_times == [0, 0.5, 1]
    assert rasterized_sizes == [(240, 135)] * 6
    assert first.image_png == second.image_png
    with Image.open(BytesIO(first.image_png)) as sheet:
        assert sheet.size == (516, 366)


def test_contact_sheet_accepts_explicit_sample_times():
    request = make_request(sample_times=[0.1, 0.7])

    assert request.resolved_sample_times == [0.1, 0.7]


@pytest.mark.parametrize(
    ("sample_times", "message"),
    [
        ([0.5, 0.5], "strictly increasing"),
        ([0.7, 0.2], "strictly increasing"),
        ([0, 1.1], "within the timeline duration"),
        ([0, float("nan")], "finite timestamps"),
    ],
)
def test_contact_sheet_rejects_invalid_explicit_times(sample_times, message):
    with pytest.raises(ValidationError, match=message):
        make_request(sample_times=sample_times)


def test_contact_sheet_api_returns_png_and_sample_metadata(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    request = make_request()

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/scenes/contact-sheet.png",
            json=request.model_dump(mode="json"),
        )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.headers["x-storyrig-sample-count"] == "3"
    assert response.headers["x-storyrig-sample-times"] == "0.000000,0.500000,1.000000"
    with Image.open(BytesIO(response.content)) as sheet:
        assert sheet.size == (516, 366)


def test_contact_sheet_api_rejects_too_many_samples():
    payload = make_request().model_dump(mode="json")
    payload["sample_count"] = 17

    with TestClient(app) as client:
        response = client.post("/api/v1/scenes/contact-sheet.png", json=payload)

    assert response.status_code == 422
