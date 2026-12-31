from __future__ import annotations

import importlib


def test_multi_scene_throughput_aggregates_per_scene_medians(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    benchmark = importlib.import_module("benchmark_gpu_raster_suite")

    result = benchmark.aggregate_throughput([0.5, 1.0], iterations=10)

    assert result == {
        "estimated_total_seconds": 15.0,
        "frames_per_second": 1.333,
    }


def test_multi_scene_throughput_rejects_empty_or_non_positive_samples(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    benchmark = importlib.import_module("benchmark_gpu_raster_suite")

    for samples in ([], [0.5, 0.0], [-0.1, 0.5]):
        try:
            benchmark.aggregate_throughput(samples, iterations=10)
        except ValueError as exc:
            assert "positive values" in str(exc)
        else:
            raise AssertionError("Invalid benchmark samples should be rejected")
