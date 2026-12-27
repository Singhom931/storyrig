from __future__ import annotations

from types import SimpleNamespace

import pytest

from storyrig.render.quality import analyze_mp4_quality


def _run(monkeypatch, stderr, returncode=0):
    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["kwargs"] = kwargs
        return SimpleNamespace(returncode=returncode, stderr=stderr, stdout="")

    monkeypatch.setattr("storyrig.render.quality.subprocess.run", fake_run)
    return captured


def test_reports_black_frames_silence_and_clipping(tmp_path, monkeypatch):
    captured = _run(
        monkeypatch,
        "[blackdetect] black_start:1 black_end:2 black_duration:1.0\n"
        "[silencedetect] silence_start:3.0\n"
        "[silencedetect] silence_end:4.0 | silence_duration:1.0\n"
        "Peak level dB: 0.000000\n",
    )
    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["black_segments"] == [
        {"start_seconds": 1.0, "end_seconds": 2.0, "duration_seconds": 1.0}
    ]
    assert result["silence_segments"] == [
        {"start_seconds": 3.0, "end_seconds": 4.0, "duration_seconds": 1.0}
    ]
    assert result["peak_level_dbfs"] == 0.0
    assert result["clipping_detected"] is True
    assert len(result["warnings"]) == 3
    assert "-vf" in captured["command"]
    assert "-af" in captured["command"]
    assert captured["kwargs"]["timeout"] == 300


def test_ignores_short_black_and_silence_and_safe_peak(tmp_path, monkeypatch):
    _run(
        monkeypatch,
        "black_start:1 black_end:1.2 black_duration:0.2\n"
        "silence_start:2 silence_end:2.2 | silence_duration:0.2\n"
        "Peak level dB: -1.250000\n",
    )
    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )
    assert result["black_segments"] == []
    assert result["silence_segments"] == []
    assert result["clipping_detected"] is False
    assert result["warnings"] == []


def test_reports_sustained_trailing_silence_from_media_duration(tmp_path, monkeypatch):
    _run(
        monkeypatch,
        "Input #0, mov, from 'story.mp4':\n"
        "  Duration: 00:00:05.00, start: 0.000000, bitrate: 100 kb/s\n"
        "silence_start:3.5\n",
    )

    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["silence_segments"] == [
        {"start_seconds": 3.5, "end_seconds": 5.0, "duration_seconds": 1.5}
    ]
    assert result["warnings"] == [
        "Audio peak level could not be measured.",
        "Detected 1 sustained silent audio segment(s).",
    ]


def test_reports_sustained_trailing_black_from_media_duration(tmp_path, monkeypatch):
    _run(
        monkeypatch,
        "Input #0, mov, from 'story.mp4':\n"
        "  Duration: 00:00:05.00, start: 0.000000, bitrate: 100 kb/s\n"
        "black_start:3.5\n",
    )

    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=False,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["black_segments"] == [
        {"start_seconds": 3.5, "end_seconds": 5.0, "duration_seconds": 1.5}
    ]
    assert result["warnings"] == ["Detected 1 sustained black video segment(s)."]


def test_offsets_trailing_silence_end_by_input_start_time(tmp_path, monkeypatch):
    _run(
        monkeypatch,
        "Input #0, mov, from 'story.mp4':\n"
        "  Duration: 00:00:05.00, start: 10.000000, bitrate: 100 kb/s\n"
        "silence_start:13.5\n",
    )

    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["silence_segments"] == [
        {"start_seconds": 13.5, "end_seconds": 15.0, "duration_seconds": 1.5}
    ]


def test_skips_audio_filters_when_audio_is_not_expected(tmp_path, monkeypatch):
    captured = _run(monkeypatch, "black_start:0 black_end:1 black_duration:1")
    result = analyze_mp4_quality(
        tmp_path / "silent.mp4",
        expect_audio=False,
        ffmpeg_path="ffmpeg-test",
    )
    assert "-af" not in captured["command"]
    assert result["silence_segments"] == []
    assert result["peak_level_dbfs"] is None


def test_warns_when_expected_audio_peak_measurement_is_missing(tmp_path, monkeypatch):
    _run(monkeypatch, "Input #0, mov, from 'story.mp4':\n  Duration: 00:00:05.00")

    result = analyze_mp4_quality(
        tmp_path / "story.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["peak_level_dbfs"] is None
    assert result["warnings"] == ["Audio peak level could not be measured."]


def test_does_not_warn_for_measured_silent_audio(tmp_path, monkeypatch):
    _run(monkeypatch, "Peak level dB: -inf\n")

    result = analyze_mp4_quality(
        tmp_path / "silent.mp4",
        expect_audio=True,
        ffmpeg_path="ffmpeg-test",
    )

    assert result["peak_level_dbfs"] is None
    assert result["warnings"] == []


def test_decode_failure_is_fatal(tmp_path, monkeypatch):
    _run(monkeypatch, "Invalid data found when processing input", returncode=1)
    with pytest.raises(RuntimeError, match="Invalid data found"):
        analyze_mp4_quality(
            tmp_path / "broken.mp4",
            expect_audio=False,
            ffmpeg_path="ffmpeg-test",
        )


def test_requires_ffmpeg(tmp_path, monkeypatch):
    monkeypatch.setattr("storyrig.render.quality.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="FFmpeg is required"):
        analyze_mp4_quality(tmp_path / "story.mp4", expect_audio=False)


@pytest.mark.parametrize(
    ("threshold", "value"),
    [
        ("black_min_duration", -0.1),
        ("black_min_duration", float("nan")),
        ("silence_min_duration", -0.1),
        ("silence_min_duration", float("inf")),
        ("clipping_threshold_db", float("nan")),
        ("clipping_threshold_db", float("inf")),
        ("clipping_threshold_db", float("-inf")),
    ],
)
def test_rejects_invalid_quality_thresholds(tmp_path, threshold, value):
    with pytest.raises(ValueError, match=threshold):
        analyze_mp4_quality(
            tmp_path / "story.mp4",
            expect_audio=True,
            ffmpeg_path="ffmpeg-test",
            **{threshold: value},
        )


@pytest.mark.parametrize("timeout_seconds", [0, -1, float("nan"), float("inf")])
def test_rejects_invalid_quality_analysis_timeout(tmp_path, timeout_seconds):
    with pytest.raises(ValueError, match="timeout_seconds"):
        analyze_mp4_quality(
            tmp_path / "story.mp4",
            expect_audio=True,
            ffmpeg_path="ffmpeg-test",
            timeout_seconds=timeout_seconds,
        )
