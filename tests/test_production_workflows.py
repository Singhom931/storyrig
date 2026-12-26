from __future__ import annotations

import pytest

from storyrig.core.production_workflows import ProductionWorkflowStore


def test_production_workflow_store_persists_stage_progress(tmp_path):
    database = tmp_path / "production-workflows.sqlite3"
    store = ProductionWorkflowStore(database)

    created = store.create("forest-gate")
    assert created.status == "queued"
    assert [stage["id"] for stage in created.stages] == [
        "validate",
        "compose_scenes",
        "select_visual_assets",
        "generate_soundtrack",
        "generate_sound_effects",
        "author_dialogue",
        "synthesize_dialogue",
        "check_audio",
        "approval_gate",
        "render_mp4",
    ]

    updated = store.update(
        created.id,
        status="awaiting_approval",
        stage_updates={
            "validate": {"status": "completed"},
            "compose_scenes": {"status": "completed"},
            "check_audio": {"status": "completed"},
            "approval_gate": {"status": "waiting"},
        },
    )
    reopened = ProductionWorkflowStore(database).get(created.id)

    assert updated.status == "awaiting_approval"
    assert reopened.status == "awaiting_approval"
    assert reopened.stages[0]["status"] == "completed"
    assert reopened.stages[5]["status"] == "queued"
    assert reopened.stages[7]["status"] == "completed"
    assert reopened.stages[8]["status"] == "waiting"


def test_production_workflow_store_recovers_interrupted_preparation(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "workflows.sqlite3")
    workflow = store.create("forest-gate")
    store.update(workflow.id, status="preparing")

    assert store.recover_interrupted() == 1
    recovered = store.get(workflow.id)
    assert recovered.status == "queued"
    assert recovered.error == "Worker restarted during preparation."


def test_production_workflow_store_keeps_approval_waiting_jobs_on_recovery(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "workflows.sqlite3")
    workflow = store.create("forest-gate")
    store.update(workflow.id, status="awaiting_approval")

    assert store.recover_interrupted() == 0
    assert store.get(workflow.id).status == "awaiting_approval"



def test_production_workflow_store_persists_ai_generation_opt_in_and_budget(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "production-workflows.sqlite3")
    workflow = store.create(
        "forest-gate",
        generate_missing_backgrounds=True,
        max_generated_images=4,
    )
    stage = next(item for item in workflow.stages if item["id"] == "select_visual_assets")
    assert stage["generate_missing_backgrounds"] is True
    assert stage["max_generated_images"] == 4


def test_production_workflow_store_rejects_unbounded_image_budget(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "production-workflows.sqlite3")
    with pytest.raises(ValueError, match="between 1 and 10"):
        store.create("forest-gate", generate_missing_backgrounds=True, max_generated_images=11)



def test_production_workflow_store_persists_ai_dialogue_opt_in(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "production-workflows.sqlite3")
    workflow = store.create(
        "forest-gate",
        generate_missing_dialogue=True,
    )
    stage = next(item for item in workflow.stages if item["id"] == "author_dialogue")
    assert stage["generate_missing_dialogue"] is True

def test_production_workflow_store_claims_only_one_preparation_per_story(tmp_path):
    database = tmp_path / "workflows.sqlite3"
    first_store = ProductionWorkflowStore(database)
    second_store = ProductionWorkflowStore(database)
    first = first_store.create("forest-gate")
    second = first_store.create("forest-gate")
    independent = first_store.create("city-gate")

    assert first_store.claim_for_prepare(first.id) is True
    assert second_store.claim_for_prepare(first.id) is False
    assert second_store.claim_for_prepare(second.id) is False
    assert second_store.claim_for_prepare(independent.id) is True

    first_store.update(first.id, status="awaiting_approval")
    assert second_store.claim_for_prepare(second.id) is True


def test_production_workflow_store_claim_rejects_missing_workflow(tmp_path):
    store = ProductionWorkflowStore(tmp_path / "workflows.sqlite3")
    with pytest.raises(ValueError, match="was not found"):
        store.claim_for_prepare("missing-workflow")


def test_wav_quality_inspection_reports_silence_and_clipping(tmp_path):
    import struct
    import wave

    from storyrig.api.production_workflows import _inspect_wav_quality

    silent = tmp_path / "silent.wav"
    with wave.open(str(silent), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<8h", *([0] * 8)))

    clipped = tmp_path / "clipped.wav"
    with wave.open(str(clipped), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<8h", 32767, -32768, 100, -100, 0, 0, 0, 0))

    silent_result = _inspect_wav_quality(silent)
    clipped_result = _inspect_wav_quality(clipped)

    assert "Audio is silent or near-silent." in silent_result["warnings"]
    assert any("clipped" in warning for warning in clipped_result["warnings"])
    assert clipped_result["sample_rate_hz"] == 8000
    assert clipped_result["duration_seconds"] == 0.001


def test_wav_quality_inspection_reports_significant_dc_offset(tmp_path):
    import struct
    import wave

    from storyrig.api.production_workflows import _inspect_wav_quality

    offset = tmp_path / "offset.wav"
    with wave.open(str(offset), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<8h", *([4096] * 8)))

    centered = tmp_path / "centered.wav"
    with wave.open(str(centered), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<8h", *([4096, -4096] * 4)))

    offset_result = _inspect_wav_quality(offset)
    centered_result = _inspect_wav_quality(centered)

    assert offset_result["dc_offset"] == pytest.approx(0.125, abs=0.001)
    assert "Audio contains a significant DC offset." in offset_result["warnings"]
    assert centered_result["dc_offset"] == 0
    assert "Audio contains a significant DC offset." not in centered_result["warnings"]



def test_wav_quality_inspection_warns_when_data_is_shorter_than_declared(tmp_path):
    import struct
    import wave

    from storyrig.api.production_workflows import _inspect_wav_quality

    truncated = tmp_path / "truncated.wav"
    with wave.open(str(truncated), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<4h", 1000, -1000, 500, -500))

    contents = bytearray(truncated.read_bytes())
    data_chunk = contents.index(b"data")
    declared_data_size = struct.unpack_from("<I", contents, data_chunk + 4)[0]
    struct.pack_into("<I", contents, data_chunk + 4, declared_data_size + 8)
    truncated.write_bytes(contents)

    result = _inspect_wav_quality(truncated)

    assert result["status"] == "inspected"
    assert result["truncated_data"] is True
    assert result["inspection_complete"] is False
    assert "WAV data ended before its declared frame count." in result["warnings"]


@pytest.mark.parametrize("truncate_at", [4, 30])
def test_wav_quality_inspection_treats_malformed_headers_as_unavailable(
    tmp_path, truncate_at
):
    import struct
    import wave

    from storyrig.api.production_workflows import _inspect_wav_quality

    malformed = tmp_path / f"malformed-{truncate_at}.wav"
    with wave.open(str(malformed), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(struct.pack("<4h", 1000, -1000, 500, -500))

    malformed.write_bytes(malformed.read_bytes()[:truncate_at])

    result = _inspect_wav_quality(malformed)

    assert result["status"] == "unavailable"
    assert result["file"] == malformed.name
    assert result["warnings"]
    assert result["warnings"][0].startswith("WAV signal inspection unavailable:")
