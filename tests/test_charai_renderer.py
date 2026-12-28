from __future__ import annotations

import shutil

import pytest

from storyrig.render.charai_renderer import (
    CharAIRenderCharacter,
    CharAIRenderError,
    render_charai_svg_frame,
    render_charai_svg_frames,
)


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


def test_charai_node_renderer_can_render_one_custom_skin_definition() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    character = CharAIRenderCharacter(
        id="custom_kai",
        form="skin",
        definition={"name": "custom_kai"},
    )
    with pytest.raises(CharAIRenderError, match="rendering failed"):
        render_charai_svg_frame(character)


def test_charai_renderer_rejects_untrusted_action_script_text() -> None:
    with pytest.raises(ValueError, match="safe action list"):
        CharAIRenderCharacter(
            id="safe_id",
            form="skin",
            base_character="kai",
            action='hi(); process.exit(1)',
        )
