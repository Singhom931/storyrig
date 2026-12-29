from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest

from storyrig.render.charai_renderer import (
    CharAIActionKeyframe,
    CharAIRenderCharacter,
    _build_film_script,
    render_charai_svg_frame,
    render_charai_svg_frames,
    render_charai_svg_frames_with_camera_samples,
)


def test_charai_film_script_scales_draft_scene_coordinates_to_native_stage():
    character = CharAIRenderCharacter(
        id="draft_kai",
        form="skin",
        base_character="kai",
        x=320,
    )
    script = _build_film_script(
        [character],
        duration_seconds=2,
        width=640,
        ground_y=560,
    )
    assert "stage width=1280 ground=560.000 scale=136.000" in script
    assert "actor Actor0 = skin draft_kai at 640" in script


def test_charai_node_renderer_outputs_human_and_animal_svg_frames() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    characters = [
        CharAIRenderCharacter(
            id="preview_kai",
            form="skin",
            base_character="kai",
            x=420,
        ),
        CharAIRenderCharacter(
            id="preview_dog",
            form="puppet",
            base_character="dog",
            x=850,
        ),
    ]
    frames = render_charai_svg_frames(
        characters,
        [0, 0.5, 1.0],
        duration_seconds=2,
    )
    assert len(frames) == 3
    assert all(frame.startswith("<svg") for frame in frames)
    assert all('viewBox="0 0 1280 720"' in frame for frame in frames)


def test_charai_renderer_returns_per_frame_camera_samples_without_extra_render_pass() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    characters = [
        CharAIRenderCharacter(
            id="sampled_kai",
            form="skin",
            base_character="kai",
            x=420,
        ),
        CharAIRenderCharacter(
            id="sampled_dog",
            form="puppet",
            base_character="dog",
            x=850,
        ),
    ]
    frames, samples = render_charai_svg_frames_with_camera_samples(
        characters,
        [0.0, 0.5],
        duration_seconds=2,
    )

    assert len(frames) == len(samples) == 2
    assert [item["id"] for item in samples[0]["actors"]] == ["sampled_kai"]
    assert [item["id"] for item in samples[0]["puppets"]] == ["sampled_dog"]
    actor = samples[0]["actors"][0]
    assert isinstance(actor["x"], (int, float))
    assert isinstance(actor["y"], (int, float))
    assert actor["joints"]["head"]
    assert isinstance(samples[0]["puppets"][0]["x"], (int, float))


def test_charai_renderer_accepts_every_bundled_action_module_for_skins() -> None:
    asset_path = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "storyrig"
        / "static"
        / "charai-actions.js"
    )
    source = asset_path.read_text(encoding="utf-8")
    names = re.findall(
        r"CharActions\s*=\s*g\.CharActions\s*\|\|\s*\{\}\)\.([A-Za-z0-9_]+)",
        source,
    )
    assert len(names) == 70
    assert len(set(names)) == 70
    for index, name in enumerate(names):
        CharAIRenderCharacter(
            id=f"action_skin_{index}",
            form="skin",
            base_character="kai",
            actions=[CharAIActionKeyframe(time_seconds=0, action=f"{name}()")],
        )


def test_charai_renderer_executes_action_modules_for_skin_performances() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")
    character = CharAIRenderCharacter(
        id="action_performance",
        form="skin",
        base_character="kai",
        actions=[
            CharAIActionKeyframe(time_seconds=0, action="armscrossed()"),
            CharAIActionKeyframe(time_seconds=1, action="facepalm()"),
            CharAIActionKeyframe(time_seconds=2, action="salute()"),
        ],
    )
    frames = render_charai_svg_frames(
        [character], [0, 1, 2], duration_seconds=3
    )
    assert len(frames) == 3
    assert all(frame.startswith("<svg") for frame in frames)


def test_charai_renderer_rejects_human_action_modules_for_animal_puppets() -> None:
    with pytest.raises(ValueError, match="species-compatible"):
        CharAIRenderCharacter(
            id="dog_with_human_action",
            form="puppet",
            base_character="dog",
            actions=[
                CharAIActionKeyframe(time_seconds=0, action="armscrossed()")
            ],
        )


def test_charai_renderer_requires_a_definition_or_library_base() -> None:
    with pytest.raises(ValueError, match="needs a saved definition"):
        CharAIRenderCharacter(id="missing_base", form="skin")


def test_charai_renderer_rejects_untrusted_action_script_text() -> None:
    with pytest.raises(ValueError, match="safe action library"):
        CharAIRenderCharacter(
            id="safe_id",
            form="skin",
            base_character="kai",
            action='hi(); process.exit(1)',
        )


def test_charai_node_renderer_single_frame_wrapper() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    character = CharAIRenderCharacter(
        id="single_frame_kai",
        form="skin",
        base_character="kai",
    )
    frame = render_charai_svg_frame(character)
    assert frame.startswith("<svg")
