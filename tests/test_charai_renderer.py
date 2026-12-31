from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

from storyrig.render.charai_renderer import (
    CharAIActionKeyframe,
    CharAIRenderCharacter,
    CharAIRenderProp,
    _build_film_script,
    render_charai_svg_frame,
    render_charai_svg_frames,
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
    assert "stage width=1280 ground=560.000 scale=68" in script
    assert "actor Actor0 = skin draft_kai at 640" in script


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        ("jump()", "jump(to=420)"),
        ("jump(height=1.8)", "jump(height=1.8, to=420)"),
        ("jump(to=900)", "jump(to=900)"),
        ("run()", "run(to=420)"),
        ("walk(speed=1.2)", "walk(speed=1.2, to=420)"),
    ],
)
def test_charai_script_defaults_missing_movement_destination_to_actor_start(
    action: str, expected: str
) -> None:
    character = CharAIRenderCharacter(
        id="stationary_destination",
        form="skin",
        base_character="kai",
        x=420,
        actions=[CharAIActionKeyframe(time_seconds=0, action=action)],
    )

    script = _build_film_script(
        [character], duration_seconds=2, width=1280, ground_y=560
    )

    assert f"0.000 Actor0: {expected}" in script


def test_charai_node_renderer_executes_jump_without_authored_destination() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    character = CharAIRenderCharacter(
        id="default_destination_jump",
        form="skin",
        base_character="kai",
        x=420,
        actions=[
            CharAIActionKeyframe(time_seconds=0, action="jump()"),
            CharAIActionKeyframe(time_seconds=1.5, action="jump(height=1.8)"),
        ],
    )

    frames = render_charai_svg_frames(
        [character], [0.1, 0.5, 1.6, 1.9], duration_seconds=2
    )

    assert len(frames) == 4
    assert all(frame.startswith("<svg") for frame in frames)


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


def test_charai_node_renderer_renders_more_than_600_real_frames() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    character = CharAIRenderCharacter(
        id="long_real_render",
        form="skin",
        base_character="kai",
    )
    frames = render_charai_svg_frames(
        [character],
        [index / 24 for index in range(721)],
        duration_seconds=30,
    )

    assert len(frames) == 721
    assert all(frame.startswith("<svg") for frame in frames)


def test_charai_renderer_accepts_more_than_600_frames(monkeypatch) -> None:
    from storyrig.render import charai_renderer

    monkeypatch.setattr(charai_renderer.shutil, "which", lambda _binary: "node")
    monkeypatch.setattr(
        charai_renderer.subprocess,
        "run",
        lambda *_args, **_kwargs: SimpleNamespace(
            returncode=0,
            stdout=json.dumps({"frames": ["<svg></svg>"] * 721}),
            stderr="",
        ),
    )
    character = CharAIRenderCharacter(
        id="long_render", form="skin", base_character="kai", x=420
    )

    frames = render_charai_svg_frames(
        [character], [index / 24 for index in range(721)], duration_seconds=30
    )

    assert len(frames) == 721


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


def test_real_charai_actor_survives_camera_translation_and_rasterization(tmp_path) -> None:
    """Exercise the bundled CharAI engine through the production SVG rasterizer."""
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    from PIL import Image

    from storyrig.render.raster import rasterize_svg
    from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg

    character = CharAIRenderCharacter(
        id="camera_visible_kai",
        form="skin",
        base_character="kai",
        x=900,
    )
    charai_svg = render_charai_svg_frames(
        [character],
        [0.0],
        duration_seconds=1.0,
        width=1280,
        ground_y=560,
    )[0]
    request = ScenePreviewRequest(
        id="real_charai_camera_raster",
        title="Real CharAI camera raster",
        width=1280,
        height=720,
        camera_mode="manual",
        camera_x=900,
        camera_y=360,
        camera_zoom=0.75,
        charai_characters=[character],
    )

    svg = render_scene_svg(request, charai_svg=charai_svg)
    rendered = rasterize_svg(
        svg,
        tmp_path / "real-charai-camera-cache",
        width=1280,
        height=720,
    )
    with Image.open(rendered.path) as frame:
        frame.load()
        background = (220, 232, 242)
        # The translated actor should occupy the central camera region. Count
        # pixels that differ from the scene background, rather than relying on
        # an implementation-specific CharAI SVG path or color.
        visible_pixels = sum(
            1
            for y in range(250, 680)
            for x in range(70, 260)
            if frame.getpixel((x, y))[:3] != background
        )
        assert visible_pixels > 500, (
            "The real CharAI actor did not survive camera translation and "
            "production SVG rasterization."
        )



def test_charai_script_applies_authored_facing_and_native_speech_acting():
    character = CharAIRenderCharacter(
        id="dialogue_kai",
        form="skin",
        base_character="kai",
        x=900,
        facing="left",
        speech_intervals=[
            {"start_seconds": 0.5, "end_seconds": 2.0},
        ],
        speech_cues=[
            {
                "start_seconds": 0.5,
                "end_seconds": 2.0,
                "text": "Hello there.",
                "style": "calm",
            },
        ],
    )
    listener = CharAIRenderCharacter(
        id="dialogue_listener",
        form="skin",
        base_character="kai",
        x=300,
        facing="right",
    )
    script = _build_film_script(
        [character, listener], duration_seconds=5, width=1280, ground_y=560
    )
    assert "0.000 Actor0: turn()" in script
    assert "0.200 Actor0: idle()" in script
    assert '0.500 Actor0: say("Hello there.", for=1.500, style=calm)' in script
    assert "face(mood=excited)" not in script
    assert "0.500 Actor0: look(at=Actor1)" in script
    assert "0.500 Actor1: look(at=Actor0)" in script
    assert "1.400 Actor1: nod()" in script





def test_charai_group_listener_tracks_nearest_active_speaker_without_gaze_cycling():
    actors = [
        CharAIRenderCharacter(
            id="speaker_left",
            form="skin",
            base_character="kai",
            x=100,
            speech_intervals=[{"start_seconds": 0.5, "end_seconds": 2.0}],
        ),
        CharAIRenderCharacter(
            id="speaker_right",
            form="skin",
            base_character="kai",
            x=600,
            speech_intervals=[{"start_seconds": 3.0, "end_seconds": 4.5}],
        ),
        CharAIRenderCharacter(
            id="listener",
            form="skin",
            base_character="kai",
            x=700,
        ),
    ]

    script = _build_film_script(
        actors, duration_seconds=5, width=1280, ground_y=560
    )

    assert "0.500 Actor2: look(at=Actor0)" in script
    assert "3.000 Actor2: look(at=Actor1)" in script
    assert "3.000 Actor2: look(at=Actor0)" not in script
    assert "0.500 Actor0: nod()" not in script

def test_charai_speech_starts_on_time_while_actor_turns():
    character = CharAIRenderCharacter(
        id="early_dialogue",
        form="skin",
        base_character="kai",
        facing="left",
        speech_cues=[
            {
                "start_seconds": 0.0,
                "end_seconds": 1.5,
                "text": "Good morning.",
            },
        ],
    )
    script = _build_film_script(
        [character], duration_seconds=2, width=1280, ground_y=560
    )
    assert "0.000 Actor0: turn()" in script
    assert '0.000 Actor0: say("Good morning.", for=1.500, style=calm)' in script

def test_charai_speech_text_is_escaped_in_native_say_calls():
    character = CharAIRenderCharacter(
        id="quoted_dialogue",
        form="skin",
        base_character="kai",
        speech_cues=[
            {
                "start_seconds": 0,
                "end_seconds": 2,
                "text": 'She said, "hello"\\nand smiled.',
            },
        ],
    )
    script = _build_film_script(
        [character], duration_seconds=3, width=1280, ground_y=560
    )
    assert r'say("She said, \"hello\"\\nand smiled.", for=2.000, style=calm)' in script


def test_charai_renderer_uses_real_face_motion_for_dialogue_and_idle():
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    talking = CharAIRenderCharacter(
        id="talking_kai",
        form="skin",
        base_character="kai",
        facing="left",
        speech_cues=[
            {
                "start_seconds": 0.0,
                "end_seconds": 1.6,
                "text": "Hello there, how are you?",
                "style": "calm",
            },
        ],
    )
    frames = render_charai_svg_frames(
        [talking], [0.1, 0.3, 0.5, 0.7, 1.0], duration_seconds=2
    )
    assert len(set(frames)) > 1

    idle = CharAIRenderCharacter(
        id="idle_kai", form="skin", base_character="kai"
    )
    idle_frames = render_charai_svg_frames(
        [idle], [0.1, 0.7, 1.2, 1.9, 2.4], duration_seconds=3
    )
    assert len(set(idle_frames)) > 1



def test_charai_idle_body_layers_under_arm_only_performances():
    character = CharAIRenderCharacter(
        id="gesture_kai",
        form="skin",
        base_character="kai",
        actions=[
            {"time_seconds": 0.0, "action": "hi()"},
            {"time_seconds": 2.0, "action": "clap()"},
            {"time_seconds": 3.0, "action": "shrug()"},
        ],
    )
    script = _build_film_script(
        [character], duration_seconds=6, width=1280, ground_y=560
    )
    assert "0.000 Actor0: hi()" in script
    assert "0.000 Actor0: idle()" in script


def test_charai_action_catalog_covers_combat_stunts_and_reactions():
    for action in (
        "punchblock()", "punchfall()", "push()", "shove()", "throw()",
        "liedown()", "getup()", "tripfall()", "tantrum()", "gasp()",
    ):
        character = CharAIRenderCharacter(
            id="actor", form="skin", base_character="kai",
            actions=[{"time_seconds": 0, "action": action}],
        )
        script = _build_film_script(
            [character], duration_seconds=3, width=1280, ground_y=560
        )
        assert action in script



@pytest.mark.parametrize(
    "action",
    [
        "bow(deep=1.4)",
        "clap(times=3, beat=0.25)",
        "count(n=5)",
        "swing(times=2, hands=1)",
        "stepback(dist=0.8, v2=0)",
        "dance(for=8)",
        "wave(hand=both)",
        "mood(name=angry, strength=1.5)",
        "turn(to=threequarter)",
        "run(to=1200, speed=2.2, end=skid)",
        "give(with=Actor1, prop=parcel)",
        "hold(prop=parcel, quick=1)",
    ],
)
def test_charai_renderer_accepts_validated_parameterized_actions(action: str) -> None:
    character = CharAIRenderCharacter(
        id="parameterized_actor",
        form="skin",
        base_character="kai",
        actions=[CharAIActionKeyframe(time_seconds=0, action=action)],
    )
    script = _build_film_script(
        [character], duration_seconds=4, width=1280, ground_y=560
    )
    assert f"Actor0: {action}" in script


@pytest.mark.parametrize(
    "action",
    [
        "bow(deep=999)",
        "clap(times=2, execute=process.exit)",
        "swing(times=1.5)",
        "wave(hand=teleport)",
        "give(prop=../../secret)",
        "dance(for=1); process.exit(1)",
        "face(mood=system)",
        "turn(to=back)",
        "clap(times=2, times=3)",
        "hi(arbitrary=1)",
    ],
)
def test_charai_renderer_rejects_unsafe_or_invalid_action_arguments(action: str) -> None:
    with pytest.raises(ValueError):
        CharAIActionKeyframe(time_seconds=0, action=action)


def test_charai_renderer_executes_parameterized_charai_action_modules() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")
    character = CharAIRenderCharacter(
        id="parameterized_action_performance",
        form="skin",
        base_character="kai",
        actions=[
            CharAIActionKeyframe(time_seconds=0, action="bow(deep=1.4)"),
            CharAIActionKeyframe(time_seconds=1.8, action="clap(times=3, beat=0.25)"),
            CharAIActionKeyframe(time_seconds=3.0, action="swing(times=2, hands=1)"),
        ],
    )
    frames = render_charai_svg_frames(
        [character], [0.2, 1.0, 2.2, 3.4], duration_seconds=4
    )
    assert len(frames) == 4
    assert all(frame.startswith("<svg") for frame in frames)



def test_charai_renderer_accepts_composed_parameter_rich_movement() -> None:
    action = (
        "walk(to=right, speed=1.2, gait=stroll, stride=1.2, cadence=1.1, "
        "swing=1.3, bounce=0.8, lean=5)"
    )
    character = CharAIRenderCharacter(
        id="parameter_rich_actor",
        form="skin",
        base_character="kai",
        actions=[CharAIActionKeyframe(time_seconds=0, action=action)],
    )
    assert character.actions[0].action == action



def test_charai_film_script_declares_native_storyrig_props():
    prop = CharAIRenderProp(
        id="srp0",
        x=420,
        width=30,
        height=50,
        color="#A87942",
        material="wood",
    )
    script = _build_film_script(
        [CharAIRenderCharacter(id="prop_actor", form="skin", base_character="kai")],
        duration_seconds=2,
        width=1280,
        ground_y=560,
        props=[prop],
    )
    assert "prop srp0 at 420" in script


def test_charai_renderer_starts_with_carried_prop_already_held():
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    prop = CharAIRenderProp(
        id="carried_lantern",
        x=520,
        width=34,
        height=48,
        color="#A87942",
        material="wood",
    )
    actor = CharAIRenderCharacter(
        id="receiving_actor",
        form="skin",
        base_character="kai",
        x=520,
        actions=[
            CharAIActionKeyframe(
                time_seconds=0,
                action="hold(prop=carried_lantern, quick=1)",
            )
        ],
    )

    frames = render_charai_svg_frames(
        [actor],
        [0.0, 0.1, 0.25],
        duration_seconds=1,
        props=[prop],
    )

    assert len(frames) == 3
    assert all("#A87942" in frame for frame in frames)


def test_charai_renderer_draws_and_animates_native_storyrig_prop(tmp_path):
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    from PIL import Image

    from storyrig.render.raster import rasterize_svg

    prop = CharAIRenderProp(
        id="srp0",
        x=520,
        width=34,
        height=48,
        color="#A87942",
        material="wood",
    )
    actor = CharAIRenderCharacter(
        id="native_prop_actor",
        form="skin",
        base_character="kai",
        x=360,
        actions=[
            CharAIActionKeyframe(time_seconds=0.2, action="pickup(prop=srp0)"),
            CharAIActionKeyframe(time_seconds=4.5, action="drop()"),
        ],
    )
    # Native pickup first approaches the prop, then performs its reach and
    # attaches it at the action's grab key. Sample after that full sequence.
    frames = render_charai_svg_frames(
        [actor],
        [0.1, 3.0, 4.0, 5.2, 5.8],
        duration_seconds=6,
        props=[prop],
    )
    assert len(frames) == 5
    assert all("#A87942" in frame for frame in frames)

    def prop_center(frame: str, index: int) -> tuple[float, float]:
        rendered = rasterize_svg(
            frame,
            tmp_path / f"prop-frame-{index}",
            width=1280,
            height=720,
        )
        with Image.open(rendered.path) as image:
            pixels = image.convert("RGB")
            prop_points = [
                (pixel_index % pixels.width, pixel_index // pixels.width)
                for pixel_index, pixel in enumerate(pixels.getdata())
                if pixel == (168, 121, 66)
            ]
        assert prop_points, "The native prop fill must remain visible in the rasterized frame."
        return (
            sum(point[0] for point in prop_points) / len(prop_points),
            sum(point[1] for point in prop_points) / len(prop_points),
        )

    initial_x, initial_y = prop_center(frames[0], 0)
    held_x, held_y = prop_center(frames[2], 2)
    dropped_x, dropped_y = prop_center(frames[4], 4)
    pickup_distance = ((initial_x - held_x) ** 2 + (initial_y - held_y) ** 2) ** 0.5
    assert pickup_distance > 60, (
        "Picking up the prop should move its rendered pixels from the authored "
        "ground position to the character's hand."
    )
    assert abs(held_x - dropped_x) < 80, (
        "Dropping the prop should leave it near the character rather than "
        "snapping it back to its original authored position."
    )
    assert dropped_y > held_y + 40, (
        "Dropping the prop should move it down from the character's hand."
    )

def test_charai_renderer_repairs_overlapping_action_timing(monkeypatch):
    from storyrig.render import charai_renderer

    monkeypatch.setattr(charai_renderer.shutil, "which", lambda _binary: "node")
    calls = []

    def fake_run(_args, *, input, **_kwargs):
        calls.append(json.loads(input)["script"])
        if len(calls) == 1:
            return SimpleNamespace(
                returncode=1,
                stdout="",
                stderr=json.dumps([{
                    "code": "overlap",
                    "line": 5,
                    "severity": "error",
                    "message": (
                        "Actor0's backaway from line 4 runs until 2.97s, "
                        "but this line starts run at 2.80s and cuts it short."
                    ),
                    "timing": True,
                }]),
            )
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps({"frames": ["<svg></svg>"]}),
            stderr="",
        )

    monkeypatch.setattr(charai_renderer.subprocess, "run", fake_run)
    actor = CharAIRenderCharacter(
        id="overlap_repair",
        form="skin",
        base_character="kai",
        actions=[
            CharAIActionKeyframe(time_seconds=2.0, action="backaway()"),
            CharAIActionKeyframe(time_seconds=2.8, action="run(to=420)"),
        ],
    )

    frames = charai_renderer.render_charai_svg_frames(
        [actor], [2.9], duration_seconds=4
    )

    assert frames == ["<svg></svg>"]
    assert len(calls) == 2
    assert "2.800 Actor0: run(to=420)" in calls[0]
    assert "2.970 Actor0: run(to=420)" in calls[1]




def test_charai_node_renderer_executes_paired_prop_handover_and_throw() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    parcel = CharAIRenderProp(
        id="parcel",
        x=640,
        width=34,
        height=42,
        color="#A87942",
        material="wood",
    )
    sender = CharAIRenderCharacter(
        id="paired_sender",
        form="skin",
        base_character="kai",
        x=420,
        actions=[
            CharAIActionKeyframe(time_seconds=0.1, action="pickup(prop=parcel)"),
            CharAIActionKeyframe(
                time_seconds=1.0, action="give(with=Actor1, prop=parcel)"
            ),
        ],
    )
    receiver = CharAIRenderCharacter(
        id="paired_receiver",
        form="skin",
        base_character="kai",
        x=860,
        actions=[
            CharAIActionKeyframe(
                time_seconds=2.5, action="throwto(with=Actor0, prop=parcel)"
            ),
        ],
    )

    frames = render_charai_svg_frames(
        [sender, receiver],
        [0.2, 0.8, 1.2, 2.0, 2.8, 3.4, 4.0],
        duration_seconds=4.5,
        props=[parcel],
    )

    assert len(frames) == 7
    assert all(frame.startswith("<svg") for frame in frames)
    assert any("#A87942" in frame for frame in frames)
    assert len(set(frames)) > 1

@pytest.mark.parametrize(("width", "height"), [(640, 360), (1280, 720)])
@pytest.mark.parametrize(
    ("scene_id", "start_x", "destination_x", "facing"),
    [
        ("entrance", 0.30, 0.68, "right"),
        ("return", 0.72, 0.32, "left"),
    ],
)
def test_charai_pixel_output_keeps_moving_actor_framed_and_grounded_across_scene_cuts(
    tmp_path, monkeypatch, width, height, scene_id, start_x, destination_x, facing
) -> None:
    """Check raster pixels, not SVG markup, at both production aspect resolutions."""
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    from PIL import Image

    from storyrig.render.raster import rasterize_svg
    from storyrig.render.scene_svg import ScenePreviewRequest, render_scene_svg

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "cpu")
    ground_y = 560.0
    character = CharAIRenderCharacter(
        id=f"{scene_id}_walker",
        form="skin",
        base_character="kai",
        x=width * start_x,
        facing=facing,
        actions=[
            CharAIActionKeyframe(
                time_seconds=0.0,
                action=f"walk(to={width * destination_x:.0f}, speed=1.2)",
            )
        ],
    )

    # Each scene is rendered independently, as in production scene segments.
    # Sample early, mid-action, and late frames to catch clipping during travel.
    times = (0.15, 1.0, 2.4)
    charai_frames = render_charai_svg_frames(
        [character],
        times,
        duration_seconds=3.0,
        width=width,
        ground_y=ground_y,
    )
    assert len(charai_frames) == len(times)

    scene = ScenePreviewRequest(
        id=f"{scene_id}_{width}x{height}",
        title=f"{scene_id} pixel regression",
        width=width,
        height=height,
        ground_y=ground_y,
        camera_mode="manual",
        camera_x=0,
        camera_y=height / 2,
        camera_zoom=1,
        charai_characters=[character],
    )

    expected_ground = ground_y * height / 720.0
    ground_tolerance = max(12.0, height * 0.025)
    for index, charai_svg in enumerate(charai_frames):
        raw = rasterize_svg(
            charai_svg,
            tmp_path / f"{scene_id}-{width}-raw-cache",
            width=width,
            height=height,
        )
        with Image.open(raw.path) as image:
            alpha = image.convert("RGBA").getchannel("A")
            bounds = alpha.getbbox()
            assert bounds is not None, f"{scene_id} frame {index} is fully transparent"
            left, top, right, bottom = bounds
            assert left > 0 and right < width, (
                f"{scene_id} frame {index} is horizontally clipped: {bounds}"
            )
            assert top > 0 and bottom < height, (
                f"{scene_id} frame {index} is vertically clipped: {bounds}"
            )
            assert abs(bottom - expected_ground) <= ground_tolerance, (
                f"{scene_id} frame {index} foot/ground mismatch: "
                f"actor bottom={bottom}, expected ground={expected_ground:.1f}"
            )

        composed_svg = render_scene_svg(scene, charai_svg=charai_svg)
        composed = rasterize_svg(
            composed_svg,
            tmp_path / f"{scene_id}-{width}-composed-cache",
            width=width,
            height=height,
        )
        with Image.open(composed.path) as image:
            rgba = image.convert("RGBA")
            background = scene.background_color
            background_rgb = tuple(
                int(background[offset : offset + 2], 16) for offset in (1, 3, 5)
            )
            pixels = rgba.load()
            visible = sum(
                1
                for y in range(height)
                for x in range(width)
                if pixels[x, y][:3] != background_rgb
            )
            assert visible > 500, (
                f"{scene_id} frame {index} lost its actor during scene composition"
            )

