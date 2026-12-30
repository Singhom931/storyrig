import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from storyrig.animation.timeline import AnimationTimeline, TimelineEvent
from storyrig.api.app import app
from storyrig.render.scene_svg import (
    ScenePreviewRequest,
    SceneRenderRequest,
    render_scene_sequence,
)

client = TestClient(app)


def make_request(*, max_frames: int = 36000) -> SceneRenderRequest:
    return SceneRenderRequest(
        scene=ScenePreviewRequest(id="sequence", title="Sequence", width=640, height=360),
        timeline=AnimationTimeline(
            id="timeline",
            duration_seconds=1,
            events=[
                TimelineEvent(id="start", time_seconds=0, name="scene.start"),
                TimelineEvent(id="middle", time_seconds=0.5, name="sound.hit"),
                TimelineEvent(id="end", time_seconds=1, name="scene.end"),
            ],
        ),
        fps=2,
        max_frames=max_frames,
    )


def test_scene_sequence_renders_timestamped_frames_and_emits_events_once():
    request = make_request()
    result = render_scene_sequence(request)

    assert result["frame_count"] == 3
    assert result["fps"] == 2
    assert [frame["time_seconds"] for frame in result["frames"]] == [0, 0.5, 1]
    assert [
        event["id"]
        for frame in result["frames"]
        for event in frame["events"]
    ] == ["start", "middle", "end"]
    assert all(
        ET.fromstring(frame["svg"]).tag == "{http://www.w3.org/2000/svg}svg"
        for frame in result["frames"]
    )


def test_scene_sequence_is_deterministic():
    request = make_request()
    first = render_scene_sequence(request)
    second = render_scene_sequence(request)

    assert first == second


def test_default_frame_budget_accepts_30_second_24fps_render():
    request = make_request().model_copy(
        update={
            "timeline": make_request().timeline.model_copy(
                update={"duration_seconds": 30}
            ),
            "fps": 24,
        }
    )

    assert len(request.frame_times) == 721


def test_scene_sequence_rejects_excessive_frame_count():
    with pytest.raises(ValidationError, match="exceeding max_frames"):
        make_request(max_frames=2)


def test_scene_sequence_api_returns_metadata_and_frames():
    response = client.post(
        "/api/v1/scenes/render",
        json=make_request().model_dump(mode="json"),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["output_format"] == "svg_sequence"
    assert payload["frame_count"] == 3
    assert payload["frames"][1]["events"][0]["name"] == "sound.hit"


def test_scene_sequence_api_rejects_frame_budget_overflow():
    request = make_request()
    payload = request.model_dump(mode="json")
    payload["max_frames"] = 2

    response = client.post("/api/v1/scenes/render", json=payload)

    assert response.status_code == 422
