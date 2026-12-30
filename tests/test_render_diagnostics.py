from __future__ import annotations

import json

from storyrig.core.render_diagnostics import (
    read_render_diagnostics,
    record_render_diagnostic,
)
from storyrig.api.render_jobs import _charai_diagnostic_positions
from storyrig.render.charai_renderer import CharAIRenderCharacter
from storyrig.render.scene_svg import ScenePreviewRequest


def test_render_diagnostics_append_bounded_events(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("STORYRIG_RENDER_DIAGNOSTICS_ROOT", str(tmp_path))
    record_render_diagnostic("job-1", "manifest", "ready", {"timeline_id": "saved"})
    record_render_diagnostic("job-1", "render", "completed", {"frames": 12})

    events = read_render_diagnostics("job-1")

    assert [event["stage"] for event in events] == ["manifest", "render"]
    assert events[0]["details"] == {"timeline_id": "saved"}
    assert json.loads((tmp_path / "job-1.json").read_text()) == events


def test_render_diagnostics_reject_invalid_job_id(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("STORYRIG_RENDER_DIAGNOSTICS_ROOT", str(tmp_path))
    record_render_diagnostic("../outside", "worker", "started")
    assert list(tmp_path.iterdir()) == []



def test_charai_render_diagnostics_uses_scene_ground_line() -> None:
    scene = ScenePreviewRequest(
        id="charai-diagnostics",
        title="CharAI diagnostics",
        ground_y=548,
        charai_characters=[
            CharAIRenderCharacter(
                id="hero",
                form="skin",
                base_character="kai",
                x=420,
            )
        ],
    )

    positions = _charai_diagnostic_positions(scene)

    assert positions == [{"id": "hero", "x": 420, "ground_y": 548}]
