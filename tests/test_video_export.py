import shutil
import subprocess
from pathlib import Path

import pytest

from storyrig.animation.timeline import AnimationTimeline
from storyrig.render.scene_svg import AudioTrack, ScenePreviewRequest, SceneRenderRequest
from storyrig.render.video import export_scene_video


def _create_symlink_or_skip(link, target):
    try:
        link.symlink_to(target)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip(
                "Windows symlink creation requires Developer Mode or elevated privileges."
            )
        raise


def make_request() -> SceneRenderRequest:
    return SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="video_scene", title="Video scene", width=321, height=181
        ),
        timeline=AnimationTimeline(id="video_timeline", duration_seconds=1),
        fps=2,
    )


def test_frame_render_workers_are_bounded_and_configurable(monkeypatch):
    from storyrig.render.video import _frame_render_workers

    monkeypatch.setenv("STORYRIG_FRAME_WORKERS", "auto")
    assert 1 <= _frame_render_workers(100) <= 8
    monkeypatch.setenv("STORYRIG_FRAME_WORKERS", "3")
    assert _frame_render_workers(2) == 2
    with pytest.raises(ValueError, match="1 and 16"):
        monkeypatch.setenv("STORYRIG_FRAME_WORKERS", "17")
        _frame_render_workers(100)


def test_nvenc_preset_defaults_to_balanced_quality_and_accepts_override(monkeypatch):
    from storyrig.render.video import _nvenc_preset

    monkeypatch.delenv("STORYRIG_NVENC_PRESET", raising=False)
    assert _nvenc_preset() == "p4"
    monkeypatch.setenv("STORYRIG_NVENC_PRESET", "p1")
    assert _nvenc_preset() == "p1"
    monkeypatch.setenv("STORYRIG_NVENC_PRESET", "fastest")
    with pytest.raises(ValueError, match="p1 through p7"):
        _nvenc_preset()


def test_nvenc_quality_is_bounded_and_defaults_to_high_quality(monkeypatch):
    from storyrig.render.video import _nvenc_quality

    monkeypatch.delenv("STORYRIG_NVENC_CQ", raising=False)
    assert _nvenc_quality() == 18
    monkeypatch.setenv("STORYRIG_NVENC_CQ", "21")
    assert _nvenc_quality() == 21
    monkeypatch.setenv("STORYRIG_NVENC_CQ", "52")
    with pytest.raises(ValueError, match="between 0 and 51"):
        _nvenc_quality()
    monkeypatch.setenv("STORYRIG_NVENC_CQ", "best")
    with pytest.raises(ValueError, match="between 0 and 51"):
        _nvenc_quality()


def test_video_export_encodes_png_sequence_with_bounded_h264_settings(
    tmp_path, monkeypatch
):
    captured = {}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            captured["kwargs"] = kwargs
            Path(command[-1]).write_bytes(b"fake-mp4")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr(
        "storyrig.render.video.subprocess.Popen", FakeProcess
    )
    output = tmp_path / "scene.mp4"
    result = export_scene_video(
        make_request(),
        output,
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path="ffmpeg-test",
    )

    command = captured["command"]
    assert result["frame_count"] == 2
    assert result["fps"] == 2
    assert result["size_bytes"] == len(b"fake-mp4")
    assert output.read_bytes() == b"fake-mp4"
    assert result["raster_workers"] >= 1
    assert result["raster_cache"]["hits"] + result["raster_cache"]["misses"] == 2
    assert 0 <= result["raster_cache"]["hit_rate"] <= 1
    assert result["stage_throughput_fps"]["scene_svg_generation"] > 0
    assert result["stage_throughput_fps"]["svg_rasterization_and_png_cache"] > 0
    assert result["stage_throughput_fps"]["ffmpeg_encode"] > 0
    assert command[command.index("-framerate") + 1] == "2"
    assert command[command.index("-c:v") + 1] == "libx264"
    assert command[command.index("-preset") + 1] == "medium"
    assert command[command.index("-crf") + 1] == "18"
    assert command[command.index("-pix_fmt") + 1] == "yuv420p"
    assert command[command.index("-frames:v") + 1] == "2"
    assert command[command.index("-fs") + 1] == str(512 * 1024 * 1024)
    assert "pad=ceil(iw/2)*2:ceil(ih/2)*2" in command
    assert captured["kwargs"]["text"] is True



def test_video_export_automatically_falls_back_when_nvenc_fails(tmp_path, monkeypatch):
    commands = []

    class FakeProcess:
        def __init__(self, command, **kwargs):
            commands.append(command)
            self.returncode = 1 if len(commands) == 1 else 0
            if self.returncode == 0:
                Path(command[-1]).write_bytes(b"fake-mp4")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setenv("STORYRIG_VIDEO_ENCODER", "auto")
    monkeypatch.setattr(
        "storyrig.render.video._ffmpeg_encoders",
        lambda _: " V..... h264_nvenc NVIDIA NVENC H.264 encoder",
    )
    monkeypatch.setattr("storyrig.render.video.subprocess.Popen", FakeProcess)
    output = tmp_path / "nvenc-fallback.mp4"

    result = export_scene_video(
        make_request(),
        output,
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path="ffmpeg-test",
    )

    assert result["path"] == output.resolve()
    assert commands[0][commands[0].index("-c:v") + 1] == "h264_nvenc"
    assert commands[0][commands[0].index("-preset") + 1] == "p4"
    assert commands[0][commands[0].index("-cq") + 1] == "18"
    assert commands[1][commands[1].index("-c:v") + 1] == "libx264"
    assert commands[1][commands[1].index("-preset") + 1] == "medium"
    assert commands[1][commands[1].index("-crf") + 1] == "18"




def test_video_export_reports_missing_ffmpeg(tmp_path, monkeypatch):
    monkeypatch.setattr("storyrig.render.video.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="FFmpeg is not installed"):
        export_scene_video(
            make_request(),
            tmp_path / "scene.mp4",
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
        )


def test_video_export_enforces_output_byte_budget(tmp_path, monkeypatch):
    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            Path(command[-1]).write_bytes(b"larger-than-budget")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr(
        "storyrig.render.video.subprocess.Popen", FakeProcess
    )
    output = tmp_path / "scene.mp4"
    with pytest.raises(ValueError, match="exceeds"):
        export_scene_video(
            make_request(),
            output,
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            ffmpeg_path="ffmpeg-test",
            max_bytes=2,
        )
    assert not output.exists()


def test_video_export_translates_ffmpeg_timeout(tmp_path, monkeypatch):
    clock = iter([0.0, 0.0, 1.2])

    class SlowProcess:
        returncode = None

        def __init__(self, command, **kwargs):
            self.command = command

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    monkeypatch.setattr("storyrig.render.video.subprocess.Popen", SlowProcess)
    monkeypatch.setattr("storyrig.render.video.time.monotonic", lambda: next(clock))
    monkeypatch.setattr("storyrig.render.video.time.sleep", lambda _: None)
    with pytest.raises(RuntimeError, match="exceeded 1 seconds"):
        export_scene_video(
            make_request(),
            tmp_path / "scene.mp4",
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            ffmpeg_path="ffmpeg-test",
            timeout_seconds=1,
        )



def test_video_export_api_returns_mp4_download(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from storyrig.api.app import app

    def fake_export(request, output_path, **kwargs):
        path = Path(output_path)
        path.write_bytes(b"fake-mp4")
        return {
            "path": path,
            "sha256": "abc123",
            "size_bytes": path.stat().st_size,
            "frame_count": 3,
        }

    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setattr("storyrig.api.routes.export_scene_video", fake_export)
    response = TestClient(app).post(
        "/api/v1/scenes/render.mp4", json=make_request().model_dump(mode="json")
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "video/mp4"
    assert response.headers["etag"] == '"abc123"'
    assert response.headers["x-storyrig-frame-count"] == "3"
    assert response.content == b"fake-mp4"



def test_video_export_stops_when_cancelled_before_frame_rendering(tmp_path):
    from storyrig.render.cancellation import RenderCancelledError

    output = tmp_path / "cancelled.mp4"
    with pytest.raises(RenderCancelledError, match="cancellation requested"):
        export_scene_video(
            make_request(),
            output,
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            ffmpeg_path="ffmpeg-test",
            cancel_check=lambda: True,
        )
    assert not output.exists()


def test_video_export_terminates_ffmpeg_when_cancelled(tmp_path, monkeypatch):
    from storyrig.render.cancellation import RenderCancelledError

    checks = 0

    def cancel_after_frames():
        nonlocal checks
        checks += 1
        return checks >= 7

    class RunningProcess:
        returncode = None
        terminated = False

        def __init__(self, command, **kwargs):
            self.command = command

        def poll(self):
            return self.returncode

        def terminate(self):
            self.terminated = True
            self.returncode = -15

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

    process = RunningProcess
    monkeypatch.setattr("storyrig.render.video.subprocess.Popen", process)
    output = tmp_path / "cancelled-encode.mp4"
    with pytest.raises(RenderCancelledError, match="cancellation requested"):
        export_scene_video(
            make_request(),
            output,
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            ffmpeg_path="ffmpeg-test",
            cancel_check=cancel_after_frames,
        )
    assert not output.exists()



def test_video_export_with_real_ffmpeg_when_available(tmp_path):
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("FFmpeg is not installed on this test runner.")

    encoders = subprocess.run(
        [ffmpeg, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if "libx264" not in encoders:
        pytest.skip("The available FFmpeg build does not include libx264.")

    output = tmp_path / "real-scene.mp4"
    result = export_scene_video(
        make_request(),
        output,
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path=ffmpeg,
        max_bytes=10_000_000,
        timeout_seconds=30,
    )

    assert output.is_file()
    assert output.stat().st_size > 0
    assert output.read_bytes()[4:8] == b"ftyp"
    assert result["path"] == output.resolve()
    assert result["frame_count"] == 2
    assert result["size_bytes"] == output.stat().st_size
    assert len(str(result["sha256"])) == 64


def test_video_export_mixes_audio_tracks_with_delay_and_volume(tmp_path, monkeypatch):
    captured = {}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            Path(command[-1]).write_bytes(b"fake-mp4")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    (audio_root / "music.mp3").write_bytes(b"audio")
    request = make_request().model_copy(
        update={
            "audio_tracks": [
                AudioTrack(file="music.mp3", start_seconds=0.5, volume=0.75)
            ]
        }
    )
    monkeypatch.setattr("storyrig.render.video.subprocess.Popen", FakeProcess)

    export_scene_video(
        request,
        tmp_path / "with-audio.mp4",
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        audio_root=audio_root,
        ffmpeg_path="ffmpeg-test",
    )

    command = captured["command"]
    assert command[command.index("-filter_complex") + 1] == (
        "[1:a]adelay=500:all=1,volume=0.7500[a0];"
        "[a0]amix=inputs=1:duration=longest:dropout_transition=0:normalize=0[mixed];"
        "[mixed]alimiter=limit=0.95:level=disabled:latency=1[aout]"
    )
    assert command[command.index("-map") + 1] == "0:v:0"
    assert command[command.index("-map", command.index("-map") + 1) + 1] == "[aout]"
    assert command[command.index("-c:a") + 1] == "aac"
    assert "-an" not in command


def test_video_export_rejects_audio_path_escape(tmp_path):
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    outside = tmp_path / "outside.mp3"
    outside.write_bytes(b"audio")
    _create_symlink_or_skip(audio_root / "escape.mp3", outside)
    request = make_request().model_copy(
        update={"audio_tracks": [AudioTrack(file="escape.mp3")]}
    )

    with pytest.raises(ValueError, match="missing or outside STORYRIG_AUDIO_ROOT"):
        export_scene_video(
            request,
            tmp_path / "unsafe.mp4",
            cache_root=tmp_path / "cache",
            asset_root=tmp_path / "assets",
            audio_root=audio_root,
            ffmpeg_path="ffmpeg-test",
        )


def test_audio_track_rejects_traversal_and_unsupported_extensions():
    with pytest.raises(ValueError, match="safe relative path"):
        AudioTrack(file="../outside.mp3")
    with pytest.raises(ValueError, match="supported audio extension"):
        AudioTrack(file="music.exe")


def test_video_export_sidechain_ducks_music_under_dialogue(tmp_path, monkeypatch):
    from storyrig.render.scene_svg import AudioDucking

    captured = {}

    class FakeProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            captured["command"] = command
            Path(command[-1]).write_bytes(b"fake-mp4")

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode

        def kill(self):
            self.returncode = -9

        def terminate(self):
            self.returncode = -15

    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    (audio_root / "music.wav").write_bytes(b"music")
    (audio_root / "line.wav").write_bytes(b"dialogue")
    request = make_request().model_copy(
        update={
            "audio_tracks": [
                AudioTrack(
                    file="music.wav",
                    role="music",
                    volume=0.7,
                    ducking=AudioDucking(
                        threshold=0.04, ratio=10, attack_ms=15, release_ms=300
                    ),
                ),
                AudioTrack(file="line.wav", role="dialogue", start_seconds=0.25),
            ]
        }
    )
    monkeypatch.setattr("storyrig.render.video.subprocess.Popen", FakeProcess)

    export_scene_video(
        request,
        tmp_path / "ducked.mp4",
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        audio_root=audio_root,
        ffmpeg_path="ffmpeg-test",
    )

    graph = captured["command"][captured["command"].index("-filter_complex") + 1]
    assert "[2:a]adelay=250:all=1,volume=1.0000[track1]" in graph
    assert (
        "[key1]amix=inputs=1:duration=longest:dropout_transition=0:normalize=0[sidechain]"
    ) in graph
    assert (
        "[track0][sidechain]sidechaincompress=threshold=0.0400:"
        "ratio=10.00:attack=15.0:release=300.0[ducked0]"
    ) in graph
    assert "[dialogue1][ducked0]amix=inputs=2:" in graph
    assert "duration=longest:dropout_transition=0:normalize=0[mixed]" in graph
    assert "[mixed]alimiter=limit=0.95:level=disabled:latency=1[aout]" in graph


def test_audio_ducking_is_only_allowed_on_music_tracks():
    from pydantic import ValidationError

    from storyrig.render.scene_svg import AudioDucking

    with pytest.raises(ValidationError, match="only valid for music"):
        AudioTrack(file="line.wav", role="dialogue", ducking=AudioDucking())
    with pytest.raises(ValidationError):
        AudioDucking(threshold=0)
    with pytest.raises(ValidationError):
        AudioDucking(ratio=21)


def test_audio_filter_graph_splits_dialogue_sidechain_for_multiple_music_tracks():
    from storyrig.render.audio_mix import build_audio_filter_graph
    from storyrig.render.scene_svg import AudioDucking

    graph = build_audio_filter_graph(
        [
            AudioTrack(file="music-a.wav", role="music", ducking=AudioDucking()),
            AudioTrack(file="music-b.wav", role="music", ducking=AudioDucking(ratio=4)),
            AudioTrack(file="line.wav", role="dialogue"),
        ]
    )
    assert "[sidechain]asplit=2[sidechain0][sidechain1]" in graph
    assert "[track0][sidechain0]sidechaincompress=" in graph
    assert "[track1][sidechain1]sidechaincompress=" in graph


def test_audio_track_volume_automation_is_bounded_and_ordered():
    from pydantic import ValidationError

    from storyrig.render.scene_svg import AudioVolumeKeyframe

    track = AudioTrack(
        file="music.wav",
        volume=0.8,
        volume_automation=[
            AudioVolumeKeyframe(time_seconds=0, value=0.2),
            AudioVolumeKeyframe(time_seconds=4, value=1.0),
            AudioVolumeKeyframe(time_seconds=8, value=0.4),
        ],
    )
    assert [frame.time_seconds for frame in track.volume_automation] == [0, 4, 8]
    with pytest.raises(ValidationError):
        AudioVolumeKeyframe(time_seconds=-1, value=1)
    with pytest.raises(ValidationError):
        AudioVolumeKeyframe(time_seconds=1, value=2.1)
    with pytest.raises(ValidationError, match="strictly increasing"):
        AudioTrack(
            file="music.wav",
            volume_automation=[
                AudioVolumeKeyframe(time_seconds=2, value=0.5),
                AudioVolumeKeyframe(time_seconds=2, value=1.0),
            ],
        )
    with pytest.raises(ValidationError):
        AudioTrack(
            file="music.wav",
            volume_automation=[
                AudioVolumeKeyframe(time_seconds=index, value=1)
                for index in range(65)
            ],
        )


def test_audio_filter_graph_applies_linear_volume_automation():
    from storyrig.render.audio_mix import build_audio_filter_graph
    from storyrig.render.scene_svg import AudioVolumeKeyframe

    graph = build_audio_filter_graph(
        [
            AudioTrack(
                file="music.wav",
                volume=0.75,
                volume_automation=[
                    AudioVolumeKeyframe(time_seconds=0, value=0.25),
                    AudioVolumeKeyframe(time_seconds=2, value=1.0),
                    AudioVolumeKeyframe(time_seconds=5, value=0.5),
                ],
            )
        ]
    )
    assert "volume='0.7500*(if(" in graph
    assert "0.2500+(0.7500)*(t-0.0000)/2.0000" in graph
    assert "if(lt(t\\,5.0000)" in graph
    assert ":eval=frame[a0]" in graph


def test_audio_filter_graph_keeps_static_volume_compatibility():
    from storyrig.render.audio_mix import build_audio_filter_graph

    graph = build_audio_filter_graph([AudioTrack(file="music.wav", volume=0.75)])
    assert graph == (
        "[1:a]adelay=0:all=1,volume=0.7500[a0];"
        "[a0]amix=inputs=1:duration=longest:dropout_transition=0:normalize=0[mixed];"
        "[mixed]alimiter=limit=0.95:level=disabled:latency=1[aout]"
    )



def test_video_frame_times_exclude_the_scene_end_boundary():
    request = make_request()
    assert request.frame_times == [0.0, 0.5, 1.0]
    assert request.video_frame_times == [0.0, 0.5]

    fractional = request.model_copy(
        update={
            "timeline": AnimationTimeline(id="fractional", duration_seconds=1.1)
        }
    )
    assert fractional.frame_times == [0.0, 0.5, 1.0, 1.1]
    assert fractional.video_frame_times == [0.0, 0.5, 1.0]



def test_real_mp4_keeps_nested_charai_actor_visible(tmp_path, monkeypatch):
    """Exercise SVG -> production PNG -> H.264 -> decoded MP4 pixels."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("FFmpeg is not installed on this test runner.")

    encoders = subprocess.run(
        [ffmpeg, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if "libx264" not in encoders:
        pytest.skip("The available FFmpeg build does not include libx264.")

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "cpu")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="321" height="181" '
        'viewBox="0 0 321 181">'
        '<rect width="321" height="181" fill="#ffffff"/>'
        '<g data-camera-framing="true" transform="translate(0 0) scale(1)">'
        '<ns0:svg xmlns:ns0="http://www.w3.org/2000/svg" '
        'data-charai-layer="true" x="130" y="20" width="60" height="120" '
        'viewBox="0 0 60 120" preserveAspectRatio="xMidYMid meet">'
        '<ns0:rect x="10" y="10" width="40" height="100" fill="#ff0000"/>'
        '</ns0:svg></g></svg>'
    )
    frames = [
        {"index": index, "time_seconds": index / 2, "svg": svg}
        for index in range(2)
    ]
    monkeypatch.setattr(
        "storyrig.render.video.render_scene_sequence",
        lambda request: {
            "duration_seconds": 1.0,
            "frames": frames,
        },
    )

    output = tmp_path / "nested-charai.mp4"
    export_scene_video(
        make_request(),
        output,
        cache_root=tmp_path / "cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path=ffmpeg,
        max_bytes=10_000_000,
        timeout_seconds=30,
    )

    decoded = tmp_path / "decoded.png"
    subprocess.run(
        [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(output), "-frames:v", "1", str(decoded),
        ],
        capture_output=True,
        check=True,
    )
    from PIL import Image

    with Image.open(decoded) as image:
        red, green, blue = image.convert("RGB").getpixel((160, 70))
        assert red > 180
        assert green < 80
        assert blue < 80



def test_real_charai_skin_survives_production_mp4_export(tmp_path, monkeypatch):
    """Exercise the bundled CharAI engine through the full production MP4 path."""
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the CharAI renderer integration test.")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("FFmpeg is required for the production video integration test.")

    encoders = subprocess.run(
        [ffmpeg, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if "libx264" not in encoders:
        pytest.skip("The available FFmpeg build does not include libx264.")

    from PIL import Image

    from storyrig.render.charai_renderer import CharAIRenderCharacter

    monkeypatch.setenv("STORYRIG_RASTER_BACKEND", "cpu")
    request = SceneRenderRequest(
        scene=ScenePreviewRequest(
            id="real_charai_mp4",
            title="Real CharAI MP4 export",
            width=1280,
            height=720,
            camera_mode="manual",
            camera_x=640,
            camera_y=360,
            camera_zoom=1,
            charai_characters=[
                CharAIRenderCharacter(
                    id="mp4_kai",
                    form="skin",
                    base_character="kai",
                    x=640,
                )
            ],
        ),
        timeline=AnimationTimeline(id="real_charai_mp4_timeline", duration_seconds=1),
        fps=2,
    )
    output = tmp_path / "real-charai.mp4"
    export_scene_video(
        request,
        output,
        cache_root=tmp_path / "real-charai-cache",
        asset_root=tmp_path / "assets",
        ffmpeg_path=ffmpeg,
        max_bytes=20_000_000,
        timeout_seconds=90,
    )

    decoded = tmp_path / "real-charai-decoded.png"
    subprocess.run(
        [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(output), "-frames:v", "1", str(decoded),
        ],
        capture_output=True,
        check=True,
    )
    with Image.open(decoded) as image:
        image = image.convert("RGB")
        background = (220, 232, 242)
        visible_pixels = sum(
            1
            for y in range(150, 680)
            for x in range(350, 930)
            if image.getpixel((x, y)) != background
        )
        assert visible_pixels > 500, (
            "The bundled CharAI skin disappeared before or during production "
            "MP4 encoding."
        )
