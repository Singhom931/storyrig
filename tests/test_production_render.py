from __future__ import annotations

import pytest

from storyrig.core.dialogue import DialogueCue, DialogueTrack
from storyrig.core.director import (
    DirectorSceneDraft,
    StoryDraft,
    approve_story_draft,
)
from storyrig.core.production import compile_production_manifest
from storyrig.render.dialogue import compile_dialogue_viseme_clips
from storyrig.render.production import build_production_render_requests
from storyrig.render.scene_svg import ScenePreviewRequest


def _create_symlink_or_skip(link, target):
    try:
        link.symlink_to(target)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip(
                "Windows symlink creation requires Developer Mode or elevated privileges."
            )
        raise


def make_manifest():
    draft = StoryDraft(
        story_id="render_short",
        title="Render short",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="The story begins.",
                dramatic_purpose="Introduce the setting.",
                duration_seconds=4,
                character_ids=["hero"],
            ),
            DirectorSceneDraft(
                scene_id="ending",
                title="Ending",
                summary="The story ends.",
                dramatic_purpose="Resolve the story.",
                duration_seconds=6,
                character_ids=["hero"],
            ),
        ],
    )
    approved = approve_story_draft(
        draft, approved_by="test-editor", confirmation=True
    )
    return compile_production_manifest(approved)


def compositions():
    return {
        scene_id: ScenePreviewRequest(
            id=scene_id,
            title=scene_id.title(),
            width=320,
            height=180,
        )
        for scene_id in ("opening", "ending")
    }


def test_builds_render_requests_in_manifest_order_with_local_durations():
    manifest = make_manifest()

    requests = build_production_render_requests(
        manifest, compositions(), fps=12
    )

    assert [request.scene.id for request in requests] == ["opening", "ending"]
    assert all(request.timeline is manifest.timeline for request in requests)
    assert [request.timeline_offset_seconds for request in requests] == [0, 4]
    assert [request.duration_seconds for request in requests] == [4, 6]
    assert [request.frame_times[-1] for request in requests] == [4, 6]
    assert [request.fps for request in requests] == [12, 12]


def test_requires_a_composition_for_every_manifest_scene():
    manifest = make_manifest()
    supplied = compositions()
    supplied.pop("ending")

    with pytest.raises(ValueError, match="Missing scene compositions: ending"):
        build_production_render_requests(manifest, supplied)


def test_rejects_unexpected_scene_compositions():
    manifest = make_manifest()
    supplied = compositions()
    supplied["bonus"] = supplied.pop("ending")

    with pytest.raises(ValueError, match="Unknown scene compositions: bonus"):
        build_production_render_requests(manifest, supplied)


def test_composition_id_must_match_its_manifest_key():
    manifest = make_manifest()
    supplied = compositions()
    supplied["opening"] = ScenePreviewRequest(
        id="wrong_id", title="Wrong", width=320, height=180
    )

    with pytest.raises(ValueError, match="must match"):
        build_production_render_requests(manifest, supplied)


def test_render_frame_limit_is_validated_per_scene():
    manifest = make_manifest()

    with pytest.raises(ValueError, match="exceeding max_frames=2"):
        build_production_render_requests(
            manifest, compositions(), fps=24, max_frames_per_scene=2
        )


def test_exports_scene_segments_and_concatenates_one_production_mp4(
    tmp_path, monkeypatch
):
    import subprocess
    from pathlib import Path

    captured = {"segment_options": []}

    def fake_export(request, output_path, **kwargs):
        captured["segment_options"].append(kwargs)
        output = Path(output_path)
        output.write_bytes(b"segment-" + request.scene.id.encode())
        kwargs["progress_callback"](len(request.frame_times) + 1, len(request.frame_times) + 1)
        return {"path": output, "sha256": "segment", "size_bytes": output.stat().st_size}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            captured["cwd"] = kwargs["cwd"]
            concat_path = Path(kwargs["cwd"]) / command[command.index("-i") + 1]
            captured["concat"] = concat_path.read_text()
            Path(command[-1]).write_bytes(b"joined-production-video")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr(
        "storyrig.render.video.export_scene_video", fake_export
    )
    monkeypatch.setattr(subprocess, "Popen", FakeProcess)
    from storyrig.render.production import export_production_video

    progress = []
    output = tmp_path / "story.mp4"
    result = export_production_video(
        make_manifest(),
        compositions(),
        str(output),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        ffmpeg_path="ffmpeg-test",
        progress_callback=lambda completed, total: progress.append((completed, total)),
    )

    assert all(item["validate_output"] is False for item in captured["segment_options"])
    assert all(item["compute_hash"] is False for item in captured["segment_options"])
    assert result["scene_count"] == 2
    assert result["frame_count"] == sum(
        len(request.video_frame_times)
        for request in build_production_render_requests(make_manifest(), compositions())
    )
    assert result["duration_seconds"] == 10
    assert output.read_bytes() == b"joined-production-video"
    assert "file scene_0000.mp4" in captured["concat"]
    assert "file scene_0001.mp4" in captured["concat"]
    assert captured["concat"].splitlines() == [
        "ffconcat version 1.0",
        "file scene_0000.mp4",
        "file scene_0001.mp4",
    ]
    assert captured["command"][captured["command"].index("-c") + 1] == "copy"
    assert progress[-1][0] == progress[-1][1]


def test_production_export_requires_matching_scene_dimensions(tmp_path):
    from storyrig.render.production import export_production_video

    supplied = compositions()
    supplied["ending"] = ScenePreviewRequest(
        id="ending", title="Ending", width=640, height=360
    )

    with pytest.raises(ValueError, match="same width, height, and fps"):
        export_production_video(
            make_manifest(),
            supplied,
            str(tmp_path / "story.mp4"),
            cache_root=str(tmp_path / "cache"),
            asset_root=str(tmp_path / "assets"),
            ffmpeg_path="ffmpeg-test",
        )


def test_production_export_mixes_project_audio_once_after_scene_concatenation(
    tmp_path, monkeypatch
):
    import subprocess
    from pathlib import Path

    from storyrig.render.production import export_production_video
    from storyrig.render.scene_svg import AudioTrack

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    music = audio_root / "score.wav"
    music.write_bytes(b"audio")
    captured = {}

    def fake_export(request, output_path, **kwargs):
        output = Path(output_path)
        output.write_bytes(b"silent-segment")
        return {"path": output, "sha256": "segment", "size_bytes": output.stat().st_size}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            Path(command[-1]).write_bytes(b"joined-with-audio")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr("storyrig.render.video.export_scene_video", fake_export)
    monkeypatch.setattr(subprocess, "Popen", FakeProcess)
    output = tmp_path / "story-with-audio.mp4"
    result = export_production_video(
        make_manifest(),
        compositions(),
        str(output),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        audio_root=str(audio_root),
        audio_tracks=[AudioTrack(file="score.wav", start_seconds=1.25, volume=0.8)],
        ffmpeg_path="ffmpeg-test",
    )

    command = captured["command"]
    assert result["scene_count"] == 2
    assert command[command.index("-filter_complex") + 1] == (
        "[1:a]adelay=1250:all=1,volume=0.8000[a0];"
        "[a0]amix=inputs=1:duration=longest:dropout_transition=0:normalize=0[mixed];"
        "[mixed]alimiter=limit=0.95:level=disabled:latency=1[aout]"
    )
    assert command[command.index("-map") + 1] == "0:v:0"
    assert command[command.index("-map", command.index("-map") + 1) + 1] == "[aout]"
    assert command[command.index("-c:v") + 1] == "copy"
    assert command[command.index("-c:a") + 1] == "aac"
    assert command[command.index("-t") + 1] == "10.0"
    assert output.read_bytes() == b"joined-with-audio"


def test_production_export_does_not_restart_expired_deadline_for_quality_analysis(
    tmp_path, monkeypatch
):
    import subprocess
    import time
    from pathlib import Path

    from storyrig.render.production import export_production_video

    def fake_export(request, output_path, **kwargs):
        Path(output_path).write_bytes(b"segment")
        return {"path": Path(output_path), "sha256": "segment", "size_bytes": 7}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            Path(command[-1]).write_bytes(b"joined-video")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

    clock_values = iter([0.0, 0.0, 2.0])
    ffmpeg = tmp_path / "ffmpeg-test"
    ffmpeg.write_bytes(b"stub")
    monkeypatch.setattr("storyrig.render.video.export_scene_video", fake_export)
    monkeypatch.setattr(subprocess, "Popen", FakeProcess)
    monkeypatch.setattr(time, "monotonic", lambda: next(clock_values))
    monkeypatch.setattr(
        "storyrig.render.validation.validate_mp4_output",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        "storyrig.render.quality.analyze_mp4_quality",
        lambda *args, **kwargs: pytest.fail("quality analysis ran after the deadline"),
    )

    with pytest.raises(RuntimeError, match="exceeded 1 seconds"):
        export_production_video(
            make_manifest(),
            compositions(),
            str(tmp_path / "story.mp4"),
            cache_root=str(tmp_path / "cache"),
            asset_root=str(tmp_path / "assets"),
            ffmpeg_path=str(ffmpeg),
            timeout_seconds=1,
        )


def test_production_export_passes_remaining_fractional_deadline_after_validation(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_QUALITY_ANALYSIS", "1")
    import subprocess
    import time
    from pathlib import Path

    from storyrig.render.production import export_production_video

    def fake_export(request, output_path, **kwargs):
        Path(output_path).write_bytes(b"segment")
        return {"path": Path(output_path), "sha256": "segment", "size_bytes": 7}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            Path(command[-1]).write_bytes(b"joined-video")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

    ffmpeg = tmp_path / "ffmpeg-test"
    ffmpeg.write_bytes(b"stub")
    analysis_kwargs = {}
    validation_kwargs = {}
    monkeypatch.setattr("storyrig.render.video.export_scene_video", fake_export)
    monkeypatch.setattr(subprocess, "Popen", FakeProcess)

    def inspect_validation(*args, **kwargs):
        validation_kwargs.update(kwargs)
        time.sleep(0.15)

    monkeypatch.setattr(
        "storyrig.render.validation.validate_mp4_output",
        inspect_validation,
    )
    monkeypatch.setattr(
        "storyrig.render.quality.analyze_mp4_quality",
        lambda *args, **kwargs: analysis_kwargs.update(kwargs) or {},
    )

    export_production_video(
        make_manifest(),
        compositions(),
        str(tmp_path / "story.mp4"),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        ffmpeg_path=str(ffmpeg),
        timeout_seconds=3,
    )

    assert validation_kwargs["timeout_seconds"] > analysis_kwargs["timeout_seconds"]
    assert validation_kwargs["timeout_seconds"] - analysis_kwargs["timeout_seconds"] >= 0.1


def test_production_export_rejects_audio_path_escape_before_rendering(
    tmp_path, monkeypatch
):
    from storyrig.render.production import export_production_video
    from storyrig.render.scene_svg import AudioTrack

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    outside = tmp_path / "outside.wav"
    outside.write_bytes(b"audio")
    _create_symlink_or_skip(audio_root / "escape.wav", outside)

    with pytest.raises(ValueError, match="missing or outside STORYRIG_AUDIO_ROOT"):
        export_production_video(
            make_manifest(),
            compositions(),
            str(tmp_path / "story.mp4"),
            cache_root=str(tmp_path / "cache"),
            asset_root=str(tmp_path / "assets"),
            audio_root=str(audio_root),
            audio_tracks=[AudioTrack(file="escape.wav")],
            ffmpeg_path="ffmpeg-test",
        )


def test_production_export_sidechain_ducks_music_under_project_dialogue(
    tmp_path, monkeypatch
):
    import subprocess
    from pathlib import Path

    from storyrig.render.production import export_production_video
    from storyrig.render.scene_svg import AudioDucking, AudioTrack

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    (audio_root / "score.wav").write_bytes(b"music")
    (audio_root / "line.wav").write_bytes(b"dialogue")
    captured = {}

    def fake_export(request, output_path, **kwargs):
        output = Path(output_path)
        output.write_bytes(b"silent-segment")
        return {"path": output, "sha256": "segment", "size_bytes": output.stat().st_size}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            Path(command[-1]).write_bytes(b"joined-with-audio")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr("storyrig.render.video.export_scene_video", fake_export)
    monkeypatch.setattr(subprocess, "Popen", FakeProcess)
    export_production_video(
        make_manifest(),
        compositions(),
        str(tmp_path / "story.mp4"),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        audio_root=str(audio_root),
        audio_tracks=[
            AudioTrack(
                file="score.wav",
                role="music",
                ducking=AudioDucking(threshold=0.03, ratio=7, attack_ms=25, release_ms=400),
            ),
            AudioTrack(file="line.wav", role="dialogue", start_seconds=3.5),
        ],
        ffmpeg_path="ffmpeg-test",
    )
    graph = captured["command"][captured["command"].index("-filter_complex") + 1]
    assert "[2:a]adelay=3500:all=1,volume=1.0000[track1]" in graph
    assert "[track0][sidechain]sidechaincompress=threshold=0.0300:" in graph
    assert "ratio=7.00:attack=25.0:release=400.0[ducked0]" in graph



def test_real_ffmpeg_export_produces_playable_30_second_multiscene_mp4(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_RENDER_QUALITY_ANALYSIS", "1")
    import json
    import math
    import shutil
    import struct
    import subprocess
    import wave

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        pytest.skip("FFmpeg and ffprobe are required for the real encoder integration test.")

    from storyrig.render.production import export_production_video
    from storyrig.render.scene_svg import AudioTrack

    scene_specs = [
        ("opening", "Opening", "Establish the setting.", "#DCE8F2"),
        ("journey", "Journey", "Move the story forward.", "#E3EBD8"),
        ("ending", "Ending", "Resolve the sequence.", "#F2E8DC"),
    ]
    draft = StoryDraft(
        story_id="real_mp4_export",
        title="Real 30-second MP4 export",
        scenes=[
            DirectorSceneDraft(
                scene_id=scene_id,
                title=title,
                summary=summary,
                dramatic_purpose=summary,
                duration_seconds=10,
                character_ids=["hero"],
            )
            for scene_id, title, summary, _ in scene_specs
        ],
    )
    manifest = compile_production_manifest(
        approve_story_draft(draft, approved_by="test-editor", confirmation=True)
    )
    scene_requests = {
        scene_id: ScenePreviewRequest(
            id=scene_id,
            title=title,
            width=320,
            height=180,
            background_color=background,
        )
        for scene_id, title, _, background in scene_specs
    }

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    audio_path = audio_root / "score.wav"
    sample_rate = 48_000
    sample_count = sample_rate * 30
    with wave.open(str(audio_path), "wb") as audio_file:
        audio_file.setnchannels(1)
        audio_file.setsampwidth(2)
        audio_file.setframerate(sample_rate)
        samples = b"".join(
            struct.pack(
                "<h",
                int(1800 * math.sin(2 * math.pi * 440 * index / sample_rate)),
            )
            for index in range(sample_count)
        )
        audio_file.writeframes(samples)

    output = tmp_path / "assembled-story.mp4"
    result = export_production_video(
        manifest,
        scene_requests,
        str(output),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        audio_root=str(audio_root),
        audio_tracks=[AudioTrack(file="score.wav", role="music", volume=0.25)],
        ffmpeg_path=ffmpeg,
        fps=12,
        timeout_seconds=120,
    )

    probe = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,nb_frames,avg_frame_rate",
            "-of",
            "json",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    metadata = json.loads(probe.stdout)
    video_streams = [
        stream for stream in metadata["streams"] if stream["codec_type"] == "video"
    ]
    audio_streams = [
        stream for stream in metadata["streams"] if stream["codec_type"] == "audio"
    ]

    assert output.is_file() and output.stat().st_size > 0
    assert result["scene_count"] == 3
    assert result["frame_count"] == 360
    assert result["fps"] == 12
    assert result["duration_seconds"] == 30
    assert len(video_streams) == 1
    assert video_streams[0]["codec_name"] == "h264"
    assert (video_streams[0]["width"], video_streams[0]["height"]) == (320, 180)
    assert video_streams[0]["avg_frame_rate"] == "12/1"
    assert int(video_streams[0]["nb_frames"]) == result["frame_count"]
    assert len(audio_streams) == 1
    assert audio_streams[0]["codec_name"] == "aac"
    assert 29.9 <= float(metadata["format"]["duration"]) <= 30.1
    assert result["quality"]["clipping_detected"] is False
    assert result["quality"]["warnings"] == []



def test_dialogue_visemes_keep_global_timing_across_production_scene_windows():
    manifest = make_manifest()
    dialogue = DialogueTrack(
        id="dialogue",
        duration_seconds=10,
        cues=[
            DialogueCue(
                id="cross_scene_line",
                speaker_id="hero",
                text="A long hello",
                start_seconds=3.5,
                end_seconds=5.5,
            )
        ],
    )
    manifest = manifest.model_copy(
        update={
            "timeline": manifest.timeline.model_copy(
                update={
                    "clips": [
                        *manifest.timeline.clips,
                        *compile_dialogue_viseme_clips(
                            dialogue,
                            timeline_duration=manifest.duration_seconds,
                        ),
                    ]
                }
            )
        }
    )

    requests = build_production_render_requests(manifest, compositions(), fps=12)
    opening_clip = next(
        item for item in requests[0].timeline.clips
        if item.id == "viseme_cross_scene_line"
    )
    ending_clip = next(
        item for item in requests[1].timeline.clips
        if item.id == "viseme_cross_scene_line"
    )

    assert requests[0].timeline is manifest.timeline
    assert requests[1].timeline is manifest.timeline
    assert requests[0].timeline_offset_seconds == 0
    assert requests[1].timeline_offset_seconds == 4
    assert opening_clip.start_seconds == 3.5
    assert ending_clip.start_seconds == 3.5
    assert opening_clip.clip.duration_seconds == 2
    assert ending_clip.clip.duration_seconds == 2
    assert all(
        track.channel.startswith("actor.hero.face.")
        for track in opening_clip.clip.tracks
    )



def test_real_production_mp4_preserves_scene_cuts_on_exact_frame_boundaries(tmp_path):
    """Decode MP4 frames around each cut and verify the manifest scene order."""
    import math
    import shutil
    import subprocess

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("FFmpeg is required for the production scene-cut integration test.")

    from storyrig.render.production import export_production_video

    scene_specs = [
        ("first", "#D02030"),
        ("second", "#20B050"),
        ("third", "#2040D0"),
    ]
    draft = StoryDraft(
        story_id="scene_cut_frame_sync",
        title="Scene cut frame synchronization",
        scenes=[
            DirectorSceneDraft(
                scene_id=scene_id,
                title=scene_id.title(),
                summary="A distinct color marks this scene.",
                dramatic_purpose="Verify exact scene boundary timing.",
                duration_seconds=2,
                character_ids=["hero"],
            )
            for scene_id, _ in scene_specs
        ],
    )
    manifest = compile_production_manifest(
        approve_story_draft(draft, approved_by="test-editor", confirmation=True)
    )
    scene_requests = {
        scene_id: ScenePreviewRequest(
            id=scene_id,
            title=scene_id.title(),
            width=320,
            height=180,
            background_color=color,
        )
        for scene_id, color in scene_specs
    }
    output = tmp_path / "scene-cuts.mp4"
    result = export_production_video(
        manifest,
        scene_requests,
        str(output),
        cache_root=str(tmp_path / "cache"),
        asset_root=str(tmp_path / "assets"),
        ffmpeg_path=ffmpeg,
        fps=6,
        timeout_seconds=120,
    )

    # Each two-second scene contributes exactly 12 frames. Decode the final
    # frame before and first frame after each cut from the finished MP4.
    decoded = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(output),
            "-vf",
            "select='eq(n,11)+eq(n,12)+eq(n,23)+eq(n,24)',"
            "scale=1:1:flags=area,format=rgb24",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "pipe:1",
        ],
        check=True,
        capture_output=True,
    ).stdout
    assert len(decoded) == 4 * 3
    actual = [tuple(decoded[offset:offset + 3]) for offset in range(0, len(decoded), 3)]

    def expected_rgb(hex_color):
        return tuple(int(hex_color[index:index + 2], 16) for index in (1, 3, 5))

    expected = [
        expected_rgb(scene_specs[0][1]),
        expected_rgb(scene_specs[1][1]),
        expected_rgb(scene_specs[1][1]),
        expected_rgb(scene_specs[2][1]),
    ]
    for frame_index, (observed, wanted) in enumerate(zip(actual, expected, strict=True)):
        squared_distance = sum(
            (left - right) ** 2 for left, right in zip(observed, wanted, strict=True)
        )
        distance = math.sqrt(squared_distance)
        assert distance < 28, (
            f"Decoded MP4 frame at cut probe {frame_index} had RGB {observed}; "
            f"expected scene color {wanted}. Scene boundaries may be shifted or reordered."
        )

    assert result["frame_count"] == 36
    assert result["duration_seconds"] == 6



def test_production_render_workers_share_a_bounded_cpu_budget(monkeypatch):
    from storyrig.render.production import (
        _production_frame_workers,
        _production_scene_workers,
    )

    monkeypatch.setattr("storyrig.render.production.os.cpu_count", lambda: 16)
    monkeypatch.setenv("STORYRIG_SCENE_RENDER_WORKERS", "auto")
    monkeypatch.setenv("STORYRIG_FRAME_WORKERS", "auto")
    scene_workers = _production_scene_workers(5)
    assert scene_workers == 2
    assert _production_frame_workers(scene_workers) == 4

    monkeypatch.setenv("STORYRIG_SCENE_RENDER_WORKERS", "4")
    scene_workers = _production_scene_workers(5)
    assert scene_workers == 4
    assert _production_frame_workers(scene_workers) == 2

    monkeypatch.setenv("STORYRIG_FRAME_WORKERS", "8")
    assert _production_frame_workers(scene_workers) == 2



def test_production_scene_window_matches_studio_frames_at_global_story_times():
    """Production windows must preserve Studio camera and SVG output at story time."""
    from storyrig.animation.clips import AnimationTrack, MotionClip, MotionKeyframe
    from storyrig.animation.timeline import AnimationTimeline, TimelineClip
    from storyrig.core.models import CharacterDefinition, Vec2
    from storyrig.core.rig import build_default_rig
    from storyrig.render.scene_svg import (
        SceneFrameRequest,
        ScenePreviewCharacter,
        SceneRenderRequest,
        render_scene_frame,
        render_scene_sequence,
    )

    timeline = AnimationTimeline(
        id="global_camera_parity",
        duration_seconds=10,
        clips=[
            TimelineClip(
                id="camera_move",
                start_seconds=4,
                clip=MotionClip(
                    id="camera_move_clip",
                    duration_seconds=2,
                    tracks=[
                        AnimationTrack(
                            channel="camera.x",
                            keyframes=[
                                MotionKeyframe(time_seconds=0, value=0),
                                MotionKeyframe(time_seconds=2, value=240),
                            ],
                        )
                    ],
                ),
            )
        ],
    )
    definition = CharacterDefinition(id="hero", name="Hero")
    scene = ScenePreviewRequest(
        id="ending",
        title="Ending",
        width=800,
        height=450,
        characters=[
            ScenePreviewCharacter(
                definition=definition,
                rig=build_default_rig("hero"),
                position=Vec2(x=560, y=180),
            )
        ],
    )
    request = SceneRenderRequest(
        scene=scene,
        timeline=timeline,
        timeline_offset_seconds=4,
        render_duration_seconds=2,
        fps=2,
    )

    production = render_scene_sequence(request)
    previous_camera = None
    previous_time = -1.0
    assert len(production["frames"]) == 5
    for local_time, production_frame in zip(
        request.frame_times, production["frames"], strict=True
    ):
        story_time = request.timeline_offset_seconds + local_time
        studio_frame = render_scene_frame(
            SceneFrameRequest(
                scene=scene,
                timeline=timeline,
                time_seconds=story_time,
                previous_time_seconds=(
                    request.timeline_offset_seconds + previous_time
                    if previous_time >= 0 else -1
                ),
                previous_camera=previous_camera,
                camera_smoothing_seconds=0.35,
                camera_dead_zone=0.06,
            )
        )
        assert production_frame["camera_state"] == studio_frame["camera_state"]
        assert production_frame["svg"] == studio_frame["svg"]
        assert 'data-character-id="hero"' in production_frame["svg"]
        previous_camera = studio_frame["camera_state"]
        previous_time = local_time
