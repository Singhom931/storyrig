from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from storyrig.render.validation import validate_mp4_output


def _probe_payload(
    *,
    codec="h264",
    width=320,
    height=180,
    frames=48,
    duration=2.0,
    audio=True,
):
    streams = [
        {
            "codec_type": "video",
            "codec_name": codec,
            "width": width,
            "height": height,
            "nb_frames": str(frames),
        }
    ]
    if audio:
        streams.append({"codec_type": "audio", "codec_name": "aac"})
    return json.dumps({"format": {"duration": str(duration)}, "streams": streams})


def _run_probe(monkeypatch, stdout, returncode=0, stderr=""):
    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["kwargs"] = kwargs
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    monkeypatch.setattr("storyrig.render.validation.subprocess.run", fake_run)
    return captured


def test_validates_mp4_streams_dimensions_frames_duration_and_audio(tmp_path, monkeypatch):
    captured = _run_probe(monkeypatch, _probe_payload())
    result = validate_mp4_output(
        tmp_path / "story.mp4",
        width=320,
        height=180,
        fps=24,
        frame_count=48,
        duration_seconds=2,
        expect_audio=True,
        ffprobe_path="ffprobe-test",
    )

    assert result == {
        "duration_seconds": 2.0,
        "frame_count": 48,
        "width": 320,
        "height": 180,
        "audio_stream_count": 1,
    }
    assert "-count_frames" not in captured["command"]
    assert captured["kwargs"]["timeout"] == 120


def test_passes_configured_timeout_to_ffprobe(tmp_path, monkeypatch):
    captured = _run_probe(monkeypatch, _probe_payload())
    validate_mp4_output(
        tmp_path / "story.mp4",
        width=320,
        height=180,
        fps=24,
        frame_count=48,
        duration_seconds=2,
        expect_audio=True,
        ffprobe_path="ffprobe-test",
        timeout_seconds=0.25,
    )
    assert captured["kwargs"]["timeout"] == 0.25


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("width", 0, "width and height"),
        ("height", -1, "width and height"),
        ("fps", 0, "fps"),
        ("frame_count", 0, "frame_count"),
        ("duration_seconds", 0, "duration_seconds"),
        ("duration_seconds", float("nan"), "duration_seconds"),
        ("duration_seconds", float("inf"), "duration_seconds"),
    ],
)
def test_rejects_invalid_expected_render_metadata(tmp_path, monkeypatch, field, value, message):
    def unexpected_probe(*_args, **_kwargs):
        pytest.fail("FFprobe must not run for invalid expected metadata")

    monkeypatch.setattr("storyrig.render.validation.subprocess.run", unexpected_probe)
    arguments = {
        "width": 320,
        "height": 180,
        "fps": 24,
        "frame_count": 48,
        "duration_seconds": 2,
        "expect_audio": True,
        "ffprobe_path": "ffprobe-test",
    }
    arguments[field] = value

    with pytest.raises(ValueError, match=message):
        validate_mp4_output(tmp_path / "story.mp4", **arguments)


def test_rejects_non_positive_ffprobe_timeout(tmp_path):
    with pytest.raises(ValueError, match="timeout_seconds"):
        validate_mp4_output(
            tmp_path / "story.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=True,
            ffprobe_path="ffprobe-test",
            timeout_seconds=0,
        )


@pytest.mark.parametrize("timeout_seconds", [float("nan"), float("inf")])
def test_rejects_non_finite_ffprobe_timeout(tmp_path, timeout_seconds):
    with pytest.raises(ValueError, match="timeout_seconds"):
        validate_mp4_output(
            tmp_path / "story.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=True,
            ffprobe_path="ffprobe-test",
            timeout_seconds=timeout_seconds,
        )


def test_accepts_even_padding_for_odd_requested_dimensions(tmp_path, monkeypatch):
    _run_probe(
        monkeypatch,
        _probe_payload(width=322, height=182, frames=2, duration=1, audio=False),
    )
    result = validate_mp4_output(
        tmp_path / "odd-size.mp4",
        width=321,
        height=181,
        fps=2,
        frame_count=2,
        duration_seconds=1,
        expect_audio=False,
        ffprobe_path="ffprobe-test",
    )
    assert (result["width"], result["height"]) == (322, 182)


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (_probe_payload(codec="mpeg4"), "codec is not H.264"),
        (_probe_payload(width=640), "dimensions do not match"),
        (_probe_payload(frames=47), "frame count mismatch"),
        (_probe_payload(duration=3), "duration mismatch"),
        (_probe_payload(audio=False), "missing its expected audio"),
        (_probe_payload(audio=True), "unexpectedly contains an audio"),
    ],
)
def test_rejects_mismatched_or_missing_mp4_content(
    tmp_path, monkeypatch, payload, message
):
    _run_probe(monkeypatch, payload)
    expect_audio = "unexpectedly" not in message
    with pytest.raises(RuntimeError, match=message):
        validate_mp4_output(
            tmp_path / "invalid.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=expect_audio,
            ffprobe_path="ffprobe-test",
        )


@pytest.mark.parametrize("duration", ["NaN", "Infinity", "-Infinity"])
def test_rejects_non_finite_probed_duration(tmp_path, monkeypatch, duration):
    payload = _probe_payload().replace('"duration": "2.0"', f'"duration": "{duration}"')
    _run_probe(monkeypatch, payload)

    with pytest.raises(RuntimeError, match="non-finite or non-positive MP4 duration"):
        validate_mp4_output(
            tmp_path / "invalid.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=True,
            ffprobe_path="ffprobe-test",
        )


def test_rejects_ffprobe_failure(tmp_path, monkeypatch):
    _run_probe(monkeypatch, "", returncode=1, stderr="moov atom not found")
    with pytest.raises(RuntimeError, match="moov atom not found"):
        validate_mp4_output(
            tmp_path / "corrupt.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=False,
            ffprobe_path="ffprobe-test",
        )


def test_rejects_unavailable_ffprobe(tmp_path, monkeypatch):
    monkeypatch.setattr("storyrig.render.validation.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="FFprobe is required"):
        validate_mp4_output(
            tmp_path / "story.mp4",
            width=320,
            height=180,
            fps=24,
            frame_count=48,
            duration_seconds=2,
            expect_audio=False,
        )



def test_uses_full_frame_count_fallback_only_when_mp4_omits_nb_frames(
    tmp_path, monkeypatch
):
    commands = []
    cheap_payload = json.loads(_probe_payload())
    cheap_payload["streams"][0].pop("nb_frames")
    counted_payload = json.loads(_probe_payload())
    counted_payload["streams"][0].pop("nb_frames")
    counted_payload["streams"][0]["nb_read_frames"] = "48"

    def fake_run(command, **kwargs):
        commands.append(command)
        payload = counted_payload if "-count_frames" in command else cheap_payload
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps(payload),
            stderr="",
        )

    monkeypatch.setattr("storyrig.render.validation.subprocess.run", fake_run)
    result = validate_mp4_output(
        tmp_path / "story.mp4",
        width=320,
        height=180,
        fps=24,
        frame_count=48,
        duration_seconds=2,
        expect_audio=True,
        ffprobe_path="ffprobe-test",
    )
    assert result["frame_count"] == 48
    assert len(commands) == 2
    assert "-count_frames" not in commands[0]
    assert "-count_frames" in commands[1]
