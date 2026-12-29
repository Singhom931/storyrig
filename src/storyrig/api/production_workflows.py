from __future__ import annotations

import json
import os
import re
import shutil
import struct
import tempfile
import time
import uuid
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import BoundedSemaphore

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset
from storyrig.core.director_provider import create_director_provider_from_env
from storyrig.core.image_provider import create_image_provider_from_env
from storyrig.core.production_workflows import (
    ProductionWorkflow,
    ProductionWorkflowNotFound,
    ProductionWorkflowStore,
)
from storyrig.core.speech_provider import configured_kokoro_voice_ids

router = APIRouter(
    prefix="/api/v1/director/projects/{story_id}/production-workflows",
    tags=["director", "production", "workflows"],
)
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="storyrig-production")
_capacity = BoundedSemaphore(4)


def _store() -> ProductionWorkflowStore:
    return ProductionWorkflowStore(
        os.environ.get("STORYRIG_PRODUCTION_WORKFLOW_DB", ".storyrig/production-workflows.sqlite3")
    )


def _assign_dialogue_voice_ids(
    speaker_ids: list[str],
    *,
    default_voice: str,
    available_voice_ids: list[str],
) -> dict[str, str]:
    """Assign stable, distinct installed English voices to generated speakers."""
    voice_ids = sorted(set(available_voice_ids))
    english_voice_ids = [
        voice_id for voice_id in voice_ids
        if voice_id[:1].lower() in {"a", "b"}
    ]
    if english_voice_ids:
        voice_ids = english_voice_ids
    if default_voice in voice_ids:
        voice_ids.remove(default_voice)
        voice_ids.insert(0, default_voice)
    if not voice_ids:
        return {speaker_id: default_voice for speaker_id in sorted(set(speaker_ids))}
    return {
        speaker_id: voice_ids[index % len(voice_ids)]
        for index, speaker_id in enumerate(sorted(set(speaker_ids)))
    }


def _resolve_dialogue_default_voice(available_voice_ids: list[str]) -> str:
    """Resolve language-style legacy defaults to an installed provider voice ID."""
    available = sorted(set(available_voice_ids))
    preferred = os.environ.get("STORYRIG_TTS_VOICE", "").strip()
    if preferred and preferred in available:
        return preferred
    if available:
        # Prefer a familiar US English voice when Kokoro is installed.
        for candidate in ("af_heart", "af_alloy", "af_sarah"):
            if candidate in available:
                return candidate
        english = [voice_id for voice_id in available if voice_id[:1].lower() in {"a", "b"}]
        return (english or available)[0]
    # Non-Kokoro providers may expose their own IDs; retain an explicit setting.
    return preferred or "en"


def _dialogue_scene_coverage(scenes, track) -> dict[str, object]:
    """Summarize scene dialogue coverage and cues outside every scene interval."""
    scene_details = []
    scene_offset = 0.0
    cues = list(track.cues if track is not None else [])
    assigned_cue_indexes = set()
    for scene in scenes:
        scene_end = scene_offset + float(scene.duration_seconds)
        cue_count = 0
        for cue_index, cue in enumerate(cues):
            if cue.start_seconds < scene_end and cue.end_seconds > scene_offset:
                cue_count += 1
                assigned_cue_indexes.add(cue_index)
        scene_details.append(
            {
                "scene_id": scene.scene_id,
                "cue_count": cue_count,
                "has_dialogue": cue_count > 0,
            }
        )
        scene_offset = scene_end
    covered = sum(item["has_dialogue"] for item in scene_details)
    scene_count = len(scene_details)
    unassigned_cue_ids = [
        str(getattr(cue, "id", None) or cue_index + 1)
        for cue_index, cue in enumerate(cues)
        if cue_index not in assigned_cue_indexes
    ]
    return {
        "scene_count": scene_count,
        "covered_scene_count": covered,
        "coverage_ratio": covered / scene_count if scene_count else 0.0,
        "silent_scene_ids": [
            item["scene_id"] for item in scene_details if not item["has_dialogue"]
        ],
        "scenes": scene_details,
        "unassigned_cue_count": len(unassigned_cue_ids),
        "unassigned_cue_ids": unassigned_cue_ids,
    }


def _retime_dialogue_track_to_audio(track, scenes):
    """Retime cues inside their original scenes and move later scenes as needed.

    Dialogue cues are stored on one project-wide timeline. Their original start
    positions identify the scene they belong to; extending a scene therefore
    shifts every later scene and its dialogue instead of moving speech across
    scene boundaries.
    """
    from math import ceil

    original_offsets = []
    offset = 0
    for scene in scenes:
        original_offsets.append(offset)
        offset += scene.duration_seconds
    original_total = offset

    grouped_cues = [[] for _ in scenes]
    for cue in track.cues:
        scene_index = max(
            index
            for index, scene_start in enumerate(original_offsets)
            if scene_start <= cue.start_seconds
        )
        grouped_cues[scene_index].append(cue)

    scene_durations = []
    local_cues = [[] for _ in scenes]
    audio_root = Path(
        os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
    ).resolve()
    for scene_index, scene in enumerate(scenes):
        cursor = 0.0
        scene_start = original_offsets[scene_index]
        for cue in sorted(
            grouped_cues[scene_index],
            key=lambda item: (item.start_seconds, item.end_seconds, item.id),
        ):
            duration = cue.audio_duration_seconds
            if cue.audio_file:
                audio_path = (audio_root / cue.audio_file).resolve()
                if audio_root not in audio_path.parents or not audio_path.is_file():
                    raise ValueError(
                        f"Dialogue audio file is missing or unsafe: {cue.id}"
                    )
                from storyrig.core.speech_provider import measure_wav_duration

                try:
                    # Re-measure the file: older streaming WAVs may have persisted
                    # an invalid 0xFFFFFFFF data-size sentinel as their duration.
                    duration = measure_wav_duration(audio_path.read_bytes())
                except (ValueError, OSError, wave.Error) as exc:
                    raise ValueError(
                        f"Dialogue audio file is invalid: {cue.id}"
                    ) from exc
            if duration is None:
                duration = cue.end_seconds - cue.start_seconds
            preferred_start = cue.start_seconds - scene_start
            local_start = max(preferred_start, cursor)
            local_end = local_start + duration
            local_cues[scene_index].append(
                (cue, round(local_start, 6), round(local_end, 6), duration)
            )
            cursor = local_end
        scene_durations.append(max(scene.duration_seconds, ceil(cursor)))

    # Preserve the original track end without adding its tail twice when
    # audio-driven dialogue has already extended the final scene into that tail.
    expanded_total = sum(scene_durations)
    if track.duration_seconds > original_total:
        minimum_final_scene_duration = (
            track.duration_seconds - sum(scene_durations[:-1])
        )
        scene_durations[-1] = max(
            scene_durations[-1], minimum_final_scene_duration
        )
        expanded_total = sum(scene_durations)
    if expanded_total > 3600:
        longest_cues = sorted(
            (
                (cue, duration)
                for entries in local_cues
                for cue, _, _, duration in entries
            ),
            key=lambda item: item[1],
            reverse=True,
        )[:5]
        cue_details = "; ".join(
            f"{cue.id}: {duration:.1f}s"
            + (f" ({cue.audio_file})" if cue.audio_file else "")
            for cue, duration in longest_cues
        )
        overflow = expanded_total - 3600
        raise ValueError(
            "Audio-driven dialogue timing would exceed the 3600-second project "
            f"limit: projected duration {expanded_total:.1f}s "
            f"({overflow:.1f}s over). Longest dialogue audio: {cue_details or 'none'}. "
            "Inspect or regenerate the listed audio files; speech is never truncated."
        )
    if any(duration > 900 for duration in scene_durations):
        raise ValueError(
            "Audio-driven timing would exceed the 900-second scene limit; "
            "split the affected scene."
        )

    expanded_scenes = [
        scene.model_copy(update={"duration_seconds": duration})
        for scene, duration in zip(scenes, scene_durations, strict=True)
    ]
    expanded_offsets = []
    offset = 0
    for duration in scene_durations:
        expanded_offsets.append(offset)
        offset += duration

    retimed_cues = []
    for scene_index, entries in enumerate(local_cues):
        for cue, local_start, local_end, duration in entries:
            retimed_cues.append(
                cue.model_copy(
                    update={
                        "start_seconds": round(
                            expanded_offsets[scene_index] + local_start, 6
                        ),
                        "end_seconds": round(
                            expanded_offsets[scene_index] + local_end, 6
                        ),
                        "audio_duration_seconds": duration,
                    }
                )
            )
    retimed_cues.sort(
        key=lambda item: (item.start_seconds, item.end_seconds, item.id)
    )
    retimed_track = track.model_copy(
        update={
            "cues": retimed_cues,
            "duration_seconds": max(float(offset), track.duration_seconds),
        }
    )
    return retimed_track, expanded_scenes


def _inspect_wav_quality(path: Path) -> dict[str, object]:
    """Return bounded PCM signal metrics and non-blocking warnings for a WAV file."""
    try:
        with wave.open(str(path), "rb") as audio:
            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            frame_rate = audio.getframerate()
            frame_count = audio.getnframes()
            if sample_width not in {1, 2, 3, 4} or frame_rate <= 0 or channels <= 0:
                raise wave.Error("Unsupported PCM sample format.")
            scale = float(1 << (sample_width * 8 - 1))
            clipping_level = min(0.999, (scale - 1) / scale)
            sample_count = 0
            square_total = 0.0
            channel_sums = [0.0] * channels
            channel_sample_counts = [0] * channels
            peak = 0.0
            clipped = 0
            inspection_frames = min(frame_count, frame_rate * 60, 1_000_000)
            if frame_count > inspection_frames:
                first_frames = inspection_frames // 2
                last_frames = inspection_frames - first_frames
                ranges = [(0, first_frames), (frame_count - last_frames, last_frames)]
            else:
                ranges = [(0, inspection_frames)]
            frames_inspected = 0
            truncated_data = False
            silent_window = False
            for start_frame, range_frames in ranges:
                audio.setpos(start_frame)
                remaining_frames = range_frames
                window_square_total = 0.0
                window_sample_count = 0
                while remaining_frames > 0:
                    chunk = audio.readframes(min(4096, remaining_frames))
                    frames_read = len(chunk) // (sample_width * channels)
                    if frames_read <= 0:
                        truncated_data = True
                        break
                    remaining_frames -= frames_read
                    frames_inspected += frames_read
                    for offset in range(0, len(chunk), sample_width):
                        raw = chunk[offset : offset + sample_width]
                        if len(raw) != sample_width:
                            continue
                        sample = (
                            int(raw[0]) - 128
                            if sample_width == 1
                            else int.from_bytes(raw, "little", signed=True)
                        )
                        normalized_sample = sample / scale
                        level = abs(normalized_sample)
                        channel_index = (offset // sample_width) % channels
                        channel_sums[channel_index] += normalized_sample
                        channel_sample_counts[channel_index] += 1
                        peak = max(peak, level)
                        square = normalized_sample**2
                        square_total += square
                        window_square_total += square
                        clipped += level >= clipping_level
                        sample_count += 1
                        window_sample_count += 1
                window_rms = (
                    (window_square_total / window_sample_count) ** 0.5
                    if window_sample_count
                    else 0.0
                )
                if window_sample_count and window_rms < 0.001:
                    silent_window = True
    except (OSError, EOFError, struct.error, wave.Error) as exc:
        return {
            "file": path.name,
            "status": "unavailable",
            "warnings": [f"WAV signal inspection unavailable: {exc}"],
        }

    rms = (square_total / sample_count) ** 0.5 if sample_count else 0.0
    clipped_ratio = clipped / sample_count if sample_count else 0.0
    dc_offset = max(
        (
            abs(total / count)
            for total, count in zip(
                channel_sums, channel_sample_counts, strict=True
            )
            if count
        ),
        default=0.0,
    )
    warnings = []
    if truncated_data:
        warnings.append("WAV data ended before its declared frame count.")
    if not sample_count or rms < 0.001 or silent_window:
        warnings.append("Audio is silent or near-silent.")
    if clipped_ratio >= 0.001:
        warnings.append("Audio contains a potentially clipped signal.")
    if dc_offset >= 0.05:
        warnings.append("Audio contains a significant DC offset.")
    return {
        "file": path.name,
        "status": "inspected",
        "duration_seconds": round(frame_count / frame_rate, 3),
        "inspected_duration_seconds": round(frames_inspected / frame_rate, 3),
        "inspection_complete": (
            not truncated_data and frame_count <= min(frame_rate * 60, 1_000_000)
        ),
        "truncated_data": truncated_data,
        "channels": channels,
        "sample_rate_hz": frame_rate,
        "peak": round(peak, 6),
        "rms": round(rms, 6),
        "dc_offset": round(dc_offset, 6),
        "clipped_sample_ratio": round(clipped_ratio, 6),
        "warnings": warnings,
    }

def _audio_quality_status(
    metrics: list[dict[str, object]],
    warnings: list[str],
) -> str:
    """Avoid reporting a pass when any WAV file was not fully inspected."""
    if warnings:
        return "warnings"
    if not metrics:
        return "not_applicable"
    if any(
        metric.get("status") != "inspected"
        or not metric.get("inspection_complete", False)
        for metric in metrics
    ):
        return "partial"
    return "passed"


def _serialize(workflow: ProductionWorkflow) -> dict[str, object]:
    completed = sum(stage.get("status") in {"completed", "skipped"} for stage in workflow.stages)
    total = len(workflow.stages)
    return {
        "id": workflow.id,
        "story_id": workflow.story_id,
        "status": workflow.status,
        "stages": workflow.stages,
        "completed_stages": completed,
        "total_stages": total,
        "progress": completed / total if total else 0,
        "render_job_id": workflow.render_job_id,
        "download_url": (
            f"/api/v1/render-jobs/{workflow.render_job_id}/download"
            if workflow.status == "completed" and workflow.render_job_id
            else None
        ),
        "error": workflow.error,
        "created_at": workflow.created_at,
        "updated_at": workflow.updated_at,
    }


def _execute_prepare(workflow_id: str) -> None:
    store = _store()
    failure_stage = "validate"
    try:
        if not store.claim_for_prepare(workflow_id):
            return
        workflow = store.get(workflow_id)
        store.update(
            workflow_id,
            stage_updates={"validate": {"status": "running"}},
        )
        from storyrig.api.routes import (
            _charai_character_library_store,
            _director_store,
            _merge_saved_charai_cast,
            _scene_composition_store,
            _validate_scene_assets,
        )
        from storyrig.core.asset_registry import list_image_assets
        from storyrig.core.director import (
            DirectorSceneDraft,
            StoryBrief,
            StoryDraft,
            generate_story_draft,
            validate_story_draft,
        )
        from storyrig.core.scene_composer import compose_story_scenes
        from storyrig.core.scene_visual_briefs import build_scene_visual_brief
        from storyrig.core.visual_asset_selection import (
            infer_scene_asset_requirements,
            select_scene_background_asset,
        )
        from storyrig.render.scene_svg import (
            AudioDucking,
            AudioTrack,
            EnvironmentLayer,
            EnvironmentShape,
            ScenePreviewRequest,
        )

        project = _director_store().get(workflow.story_id)
        if project.status != "pending_approval":
            raise ValueError("Production preparation requires a pending-approval project.")
        brief = StoryBrief.model_validate(project.brief)
        draft = StoryDraft.model_validate(project.draft)
        errors = validate_story_draft(brief, draft)
        if errors:
            raise ValueError("Story validation failed: " + " ".join(errors))
        failure_stage = "compose_scenes"
        store.update(
            workflow_id,
            stage_updates={"validate": {"status": "completed", "detail": "Story draft validated."},
                           "compose_scenes": {"status": "running"}},
        )

        composition_store = _scene_composition_store()
        current = composition_store.get(workflow.story_id)
        expected_version = current["version"]
        existing = current["scene_requests"]
        generated = compose_story_scenes(
            draft,
            charai_store=_charai_character_library_store(),
            selected_charai_ids=set(brief.cast_profiles),
        )
        scene_ids = [scene.scene_id for scene in draft.scenes]
        merged = {
            scene_id: (
                _merge_saved_charai_cast(
                    ScenePreviewRequest.model_validate(existing[scene_id]),
                    generated[scene_id],
                )
                if scene_id in existing else generated[scene_id]
            )
            for scene_id in scene_ids
        }
        failure_stage = "select_visual_assets"
        store.update(
            workflow_id,
            stage_updates={
                "compose_scenes": {
                    "status": "completed",
                    "generated_scene_ids": [key for key in scene_ids if key not in existing],
                    "preserved_scene_ids": [key for key in scene_ids if key in existing],
                },
                "select_visual_assets": {"status": "running"},
            },
        )
        asset_root = os.environ.get("STORYRIG_ASSET_ROOT", ".storyrig/assets")
        available_assets = list_image_assets(asset_root)
        selected_assets: dict[str, str] = {}
        generated_assets: dict[str, str] = {}
        generation_failures: dict[str, str] = {}
        asset_requirements: dict[str, dict[str, object]] = {}
        visual_briefs: dict[str, dict[str, object]] = {}
        selection_stage = next(
            stage for stage in workflow.stages if stage["id"] == "select_visual_assets"
        )
        generation_enabled = bool(selection_stage.get("generate_missing_backgrounds", False))
        generation_budget = int(selection_stage.get("max_generated_images", 3))
        image_provider = None
        provider_attempted = False
        generation_attempts = 0
        for scene in draft.scenes:
            visual_briefs[scene.scene_id] = build_scene_visual_brief(scene).model_dump(mode="json")
            if scene.scene_id in existing:
                continue
            requirements = infer_scene_asset_requirements(scene)
            asset_requirements[scene.scene_id] = requirements.model_dump(mode="json")
            asset = select_scene_background_asset(scene, available_assets)
            if (
                asset is None
                and generation_enabled
                and generation_attempts < generation_budget
            ):
                generation_attempts += 1
                try:
                    if not provider_attempted:
                        provider_attempted = True
                        image_provider = create_image_provider_from_env()
                    if image_provider is None:
                        raise RuntimeError("Image generation provider is unavailable.")
                    visual_brief = build_scene_visual_brief(scene)
                    image_bytes = image_provider.generate(visual_brief.prompt)
                    root = Path(asset_root)
                    root.mkdir(parents=True, exist_ok=True)
                    temporary_path = None
                    try:
                        with tempfile.NamedTemporaryFile(
                            dir=root, prefix=".workflow-generated-", suffix=".png", delete=False
                        ) as temporary:
                            temporary_path = Path(temporary.name)
                            temporary.write(image_bytes)
                        asset = import_image_asset(
                            temporary_path,
                            root,
                            asset_id=uuid.uuid4().hex,
                            name=f"{scene.title[:120]} background",
                            tags=[
                                "ai-generated",
                                "background",
                                "landscape",
                                f"scene-{scene.scene_id}",
                                requirements.biome,
                                requirements.time_of_day,
                                requirements.weather,
                                "2d-geometric-side-view",
                            ],
                            provenance=AssetProvenance(
                                source_kind="ai_generated",
                                creator="StoryRig image provider",
                                notes=(
                                    f"Generated for story {workflow.story_id}, "
                                    f"scene {scene.scene_id}; "
                                    "review provider terms before distribution."
                                ),
                            ),
                            license=AssetLicense(
                                license_name="Provider terms apply",
                                usage_notes=(
                                    "Confirm the image provider's terms and usage rights "
                                    "before distribution."
                                ),
                            ),
                        )
                    finally:
                        if temporary_path is not None:
                            temporary_path.unlink(missing_ok=True)
                    generated_assets[scene.scene_id] = asset.id
                    available_assets.append(asset)
                except (RuntimeError, ValueError, OSError) as exc:
                    generation_failures[scene.scene_id] = str(exc)[:500]
                    asset = None
            if asset is None:
                continue
            composition = merged[scene.scene_id]
            image_shape = EnvironmentShape(
                kind="image", x=0, y=0, width=composition.width,
                height=composition.height, asset_id=asset.id,
            )
            layers = list(composition.environment_layers)
            if layers:
                first_layer = layers[0]
                layers[0] = first_layer.model_copy(
                    update={"shapes": [image_shape, *first_layer.shapes]}
                )
            else:
                layers.append(
                    EnvironmentLayer(
                        id="selected-background",
                        z_index=-100,
                        parallax_factor=0.5,
                        shapes=[image_shape],
                    )
                )
            merged[scene.scene_id] = composition.model_copy(
                update={"environment_layers": layers}
            )
            selected_assets[scene.scene_id] = asset.id
        try:
            for scene in merged.values():
                _validate_scene_assets(scene)
            if set(existing) != set(scene_ids):
                composition_store.save(
                    workflow.story_id,
                    {key: value.model_dump(mode="json") for key, value in merged.items()},
                    expected_version=expected_version,
                    actor="production-orchestrator",
                )
        except Exception:
            # Generated files are not useful library entries unless the scene
            # composition transaction successfully references them.
            for asset_id in generated_assets.values():
                shutil.rmtree(Path(asset_root) / asset_id, ignore_errors=True)
            raise
        store.update(
            workflow_id,
            stage_updates={
                "select_visual_assets": {
                    "status": "completed",
                    "asset_requirements": asset_requirements,
                    "visual_briefs": visual_briefs,
                    "selected_assets": selected_assets,
                    "selected_count": len(selected_assets),
                    "generated_assets": generated_assets,
                    "generated_count": len(generated_assets),
                    "generation_attempts": generation_attempts,
                    "generation_failures": generation_failures,
                    "generation_budget": generation_budget if generation_enabled else 0,
                    "detail": (
                        f"Selected {len(selected_assets)} backgrounds, including "
                        f"{len(generated_assets)} AI-generated assets."
                        if selected_assets
                        else (
                            "No sufficiently relevant landscape assets were found; "
                            "kept vector scenery."
                        )
                    ),
                }
            },
        )
        from storyrig.api.routes import (
            DialogueBatchSynthesisRequest,
            _dialogue_store,
            _production_audio_mix_store,
            _synthesize_director_dialogue_batch_impl,
        )
        from storyrig.core.dialogue import (
            DialogueCue,
            DialogueSpeaker,
            DialogueTrack,
        )
        from storyrig.core.soundtrack import generate_story_soundtrack

        failure_stage = "generate_soundtrack"
        store.update(
            workflow_id,
            stage_updates={"generate_soundtrack": {"status": "running"}},
        )
        audio_mix_store = _production_audio_mix_store()
        mix_record = audio_mix_store.get(workflow.story_id)
        mix_tracks = [
            AudioTrack.model_validate(item) for item in mix_record["tracks"]
        ]
        existing_music = [item for item in mix_tracks if item.role == "music"]
        if existing_music:
            store.update(
                workflow_id,
                stage_updates={
                    "generate_soundtrack": {
                        "status": "skipped",
                        "preserved_tracks": [item.file for item in existing_music],
                        "detail": "Preserved the existing soundtrack track(s).",
                    }
                },
            )
        else:
            soundtrack_duration = sum(scene.duration_seconds for scene in draft.scenes)
            audio_root = Path(
                os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
            ).resolve()
            safe_story_id = re.sub(r"[^a-zA-Z0-9_-]", "-", workflow.story_id)[:64]
            soundtrack_file = f"soundtracks/{safe_story_id}-procedural.wav"
            soundtrack_path = audio_root / soundtrack_file
            soundtrack_path.parent.mkdir(parents=True, exist_ok=True)
            soundtrack_path = soundtrack_path.resolve()
            if audio_root not in soundtrack_path.parents:
                raise ValueError("Generated soundtrack path escapes STORYRIG_AUDIO_ROOT.")
            score = generate_story_soundtrack(
                title=draft.title,
                tone=brief.tone,
                scenes=list(draft.scenes),
                duration_seconds=soundtrack_duration,
                output_path=soundtrack_path,
            )
            generated_track = AudioTrack(
                file=soundtrack_file,
                start_seconds=0,
                volume=0.34,
                role="music",
                ducking=AudioDucking(
                    threshold=0.04,
                    ratio=8,
                    attack_ms=20,
                    release_ms=300,
                ),
            )
            saved_mix = audio_mix_store.save(
                workflow.story_id,
                [*mix_tracks, generated_track],
                expected_version=mix_record["version"],
                actor="production-orchestrator",
            )
            store.update(
                workflow_id,
                stage_updates={
                    "generate_soundtrack": {
                        "status": "completed",
                        "file": soundtrack_file,
                        "duration_seconds": score["duration_seconds"],
                        "mood": score["mood"],
                        "key": score["key"],
                        "tempo_bpm": score["tempo_bpm"],
                        "sections": score["sections"],
                        "mix_version": saved_mix["version"],
                        "detail": (
                            f"Generated an original {score['mood']} score in "
                            f"{score['key']} at {score['tempo_bpm']} BPM."
                        ),
                    }
                },
            )

        from storyrig.core.sound_effects import generate_scene_sound_effects

        failure_stage = "generate_sound_effects"
        store.update(
            workflow_id,
            stage_updates={"generate_sound_effects": {"status": "running"}},
        )
        latest_mix = audio_mix_store.get(workflow.story_id)
        latest_tracks = [
            AudioTrack.model_validate(item) for item in latest_mix["tracks"]
        ]
        generated_effect_tracks = []
        effect_metadata = []
        skipped_effect_scenes = []
        audio_root = Path(
            os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")
        ).resolve()
        safe_story_id = re.sub(r"[^a-zA-Z0-9_-]", "-", workflow.story_id)[:64]
        scene_offset = 0.0
        for scene in draft.scenes:
            effects_file = f"sound-effects/{safe_story_id}-{scene.scene_id}.wav"
            if any(item.file == effects_file for item in latest_tracks):
                scene_offset += scene.duration_seconds
                continue
            if len(latest_tracks) + len(generated_effect_tracks) >= 16:
                skipped_effect_scenes.append(scene.scene_id)
                scene_offset += scene.duration_seconds
                continue
            effects_path = (audio_root / effects_file).resolve()
            effects_path.parent.mkdir(parents=True, exist_ok=True)
            if audio_root not in effects_path.parents:
                raise ValueError("Generated sound-effects path escapes STORYRIG_AUDIO_ROOT.")
            composition = merged[scene.scene_id]
            prop_definitions = {
                prop_id: definition
                for character in composition.characters
                for prop_id, definition in character.prop_definitions.items()
            }
            prop_definitions.update({
                prop.definition.id: prop.definition
                for prop in composition.loose_props
            })
            effects = generate_scene_sound_effects(
                scene=scene,
                duration_seconds=scene.duration_seconds,
                output_path=effects_path,
                prop_definitions=prop_definitions,
                scene_width=composition.width,
                scene_height=composition.height,
            )
            generated_effect_tracks.append(
                AudioTrack(
                    file=effects_file,
                    start_seconds=scene_offset,
                    volume=0.72,
                    role="effects",
                )
            )
            effect_metadata.append({
                "scene_id": scene.scene_id,
                "file": effects_file,
                "start_seconds": scene_offset,
                "ambience": effects["ambience"],
                "ambience_source": effects["ambience_source"],
                "ambience_layers": effects["ambience_layers"],
                "cues": effects["cues"],
            })
            scene_offset += scene.duration_seconds

        if generated_effect_tracks:
            saved_effect_mix = audio_mix_store.save(
                workflow.story_id,
                [*latest_tracks, *generated_effect_tracks],
                expected_version=latest_mix["version"],
                actor="production-orchestrator",
            )
            mix_version = saved_effect_mix["version"]
        else:
            mix_version = latest_mix["version"]
        store.update(
            workflow_id,
            stage_updates={
                "generate_sound_effects": {
                    "status": "completed" if effect_metadata else "skipped",
                    "scenes": effect_metadata,
                    "skipped_scenes": skipped_effect_scenes,
                    "mix_version": mix_version,
                    "detail": (
                        f"Generated ambience and action effects for {len(effect_metadata)} scenes."
                        if effect_metadata else (
                            "Existing scene sound-effect tracks were preserved."
                            if not skipped_effect_scenes
                            else "No audio-mix slots remained for generated sound effects."
                        )
                    ),
                }
            },
        )

        dialogue_store = _dialogue_store()
        dialogue_record = dialogue_store.get(workflow.story_id)
        track = (
            DialogueTrack.model_validate(dialogue_record["track"])
            if dialogue_record["track"] is not None
            else None
        )
        dialogue_stage_options = next(
            stage for stage in workflow.stages if stage["id"] == "author_dialogue"
        )
        generate_missing_dialogue = bool(
            dialogue_stage_options.get("generate_missing_dialogue", False)
        )
        dialogue_scenes = list(draft.scenes)
        ai_generated_scene_ids: list[str] = []
        ai_generated_cue_count = 0
        dialogue_generation_error = None

        failure_stage = "author_dialogue"
        store.update(
            workflow_id,
            stage_updates={
                "author_dialogue": {"status": "running"},
            },
        )

        if track is None:
            missing_dialogue_scenes = [
                scene for scene in draft.scenes if not scene.dialogue
            ]
            if generate_missing_dialogue and missing_dialogue_scenes:
                try:
                    provider = create_director_provider_from_env()
                    if provider is None:
                        raise RuntimeError(
                            "Story director provider is not configured; set "
                            "STORYRIG_LLM_MODEL or complete guided AI setup."
                        )
                    generated_draft = generate_story_draft(brief, provider)
                    generated_scenes = {
                        scene.scene_id: scene for scene in generated_draft.scenes
                    }
                    for scene_index, scene in enumerate(dialogue_scenes):
                        generated_scene = generated_scenes.get(scene.scene_id)
                        if (
                            not scene.dialogue
                            and generated_scene is not None
                            and generated_scene.dialogue
                        ):
                            validated_scene = DirectorSceneDraft.model_validate(
                                {
                                    **scene.model_dump(mode="python"),
                                    "dialogue": [
                                        line.model_dump(mode="python")
                                        for line in generated_scene.dialogue
                                    ],
                                }
                            )
                            dialogue_scenes[scene_index] = validated_scene
                            ai_generated_scene_ids.append(scene.scene_id)
                            ai_generated_cue_count += len(validated_scene.dialogue)
                except Exception as exc:
                    # Keep the authored draft usable when an optional AI provider
                    # is unavailable; report the failure instead of blocking prep.
                    dialogue_generation_error = (
                        f"{type(exc).__name__}: {exc}"
                    )[:500]

            scene_lines = [
                (scene_index, line_index, scene, line)
                for scene_index, scene in enumerate(dialogue_scenes)
                for line_index, line in enumerate(scene.dialogue)
            ]
            if scene_lines:
                duration = sum(scene.duration_seconds for scene in draft.scenes)
                if duration > 3600:
                    raise ValueError(
                        "Automatically authored dialogue cannot exceed 3600 seconds."
                    )
                speaker_ids = sorted({line.speaker_id for _, _, _, line in scene_lines})
                configured_provider = (
                    os.environ.get("STORYRIG_TTS_PROVIDER", "auto").strip().lower()
                )
                use_kokoro = configured_provider in {"kokoro", "kokoro-onnx"} or (
                    configured_provider == "auto"
                    and (
                        os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
                        or os.environ.get("STORYRIG_KOKORO_VOICES", "").strip()
                    )
                )
                available_voice_ids = (
                    configured_kokoro_voice_ids() if use_kokoro else []
                )
                default_voice = _resolve_dialogue_default_voice(available_voice_ids)
                speaker_voice_ids = _assign_dialogue_voice_ids(
                    speaker_ids,
                    default_voice=default_voice,
                    available_voice_ids=available_voice_ids,
                )
                speakers = [
                    DialogueSpeaker(
                        id=speaker_id,
                        name=speaker_id,
                        voice_id=speaker_voice_ids[speaker_id],
                    )
                    for speaker_id in speaker_ids
                ]
                cues = []
                scene_offset = 0.0
                for scene_index, scene in enumerate(dialogue_scenes):
                    for line_index, line in enumerate(scene.dialogue):
                        cues.append(
                            DialogueCue(
                                id=f"line-{scene_index + 1}-{line_index + 1}",
                                speaker_id=line.speaker_id,
                                text=line.text,
                                start_seconds=scene_offset + line.start_seconds,
                                end_seconds=scene_offset + line.end_seconds,
                                # Voice selection belongs to the speaker preset; keep
                                # cue-level overrides empty unless an editor adds one.
                            )
                        )
                    scene_offset += scene.duration_seconds
                generated_track = DialogueTrack(
                    id=("dialogue-" + workflow.story_id)[:64],
                    duration_seconds=duration,
                    speakers=speakers,
                    cues=cues,
                )
                saved = dialogue_store.save(
                    workflow.story_id,
                    generated_track,
                    expected_version=dialogue_record["version"],
                    actor="production-orchestrator",
                )
                dialogue_record = saved
                track = DialogueTrack.model_validate(saved["track"])
                author_detail = f"Prepared {len(cues)} dialogue cues from the story draft."
                if ai_generated_cue_count:
                    author_detail += (
                        f" AI filled {ai_generated_cue_count} lines across "
                        f"{len(ai_generated_scene_ids)} previously silent scenes."
                    )
                if dialogue_generation_error:
                    author_detail += " AI dialogue generation failed; authored lines were retained."
                store.update(
                    workflow_id,
                    stage_updates={
                        "author_dialogue": {
                            "status": "completed",
                            "cue_count": len(cues),
                            "speaker_voice_assignments": speaker_voice_ids,
                            "ai_generation_enabled": generate_missing_dialogue,
                            "ai_generated_scene_ids": ai_generated_scene_ids,
                            "ai_generated_cue_count": ai_generated_cue_count,
                            "generation_error": dialogue_generation_error,
                            "detail": author_detail,
                        }
                    },
                )
            else:
                detail = "The story draft contains no spoken lines."
                if dialogue_generation_error:
                    detail += f" AI dialogue generation unavailable: {dialogue_generation_error}"
                store.update(
                    workflow_id,
                    stage_updates={
                        "author_dialogue": {
                            "status": "skipped",
                            "ai_generation_enabled": generate_missing_dialogue,
                            "ai_generated_scene_ids": ai_generated_scene_ids,
                            "ai_generated_cue_count": ai_generated_cue_count,
                            "generation_error": dialogue_generation_error,
                            "detail": detail,
                        }
                    },
                )
        else:
            configured_provider = os.environ.get("STORYRIG_TTS_PROVIDER", "auto").strip().lower()
            use_kokoro = configured_provider in {"kokoro", "kokoro-onnx"} or (
                configured_provider == "auto"
                and bool(os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
                         or os.environ.get("STORYRIG_KOKORO_VOICES", "").strip())
            )
            available_voice_ids = configured_kokoro_voice_ids() if use_kokoro else []
            default_voice = _resolve_dialogue_default_voice(available_voice_ids)
            scene_offsets: list[tuple[float, float]] = []
            scene_cursor = 0.0
            for scene in draft.scenes:
                scene_end = scene_cursor + scene.duration_seconds
                scene_offsets.append((scene_cursor, scene_end))
                scene_cursor = scene_end

            existing_cue_ids = {cue.id for cue in track.cues}
            existing_speaker_ids = {speaker.id for speaker in track.speakers}
            missing_dialogue_scenes = [
                (index, scene)
                for index, scene in enumerate(draft.scenes)
                if not scene.dialogue
                and not any(
                    cue.start_seconds < scene_offsets[index][1]
                    and cue.end_seconds > scene_offsets[index][0]
                    for cue in track.cues
                )
            ]
            if generate_missing_dialogue and missing_dialogue_scenes:
                try:
                    provider = create_director_provider_from_env()
                    if provider is None:
                        raise RuntimeError(
                            "Story director provider is not configured; set "
                            "STORYRIG_LLM_MODEL or complete guided AI setup."
                        )
                    generated_draft = generate_story_draft(brief, provider)
                    generated_scenes = {
                        scene.scene_id: scene for scene in generated_draft.scenes
                    }
                    appended_cues = []
                    appended_speakers = []
                    for scene_index, scene in missing_dialogue_scenes:
                        generated_scene = generated_scenes.get(scene.scene_id)
                        if generated_scene is None or not generated_scene.dialogue:
                            continue
                        validated_scene = DirectorSceneDraft.model_validate(
                            {
                                **scene.model_dump(mode="python"),
                                "dialogue": [
                                    line.model_dump(mode="python")
                                    for line in generated_scene.dialogue
                                ],
                            }
                        )
                        scene_start, _ = scene_offsets[scene_index]
                        for line_index, line in enumerate(validated_scene.dialogue):
                            speaker_id = line.speaker_id
                            if speaker_id not in existing_speaker_ids:
                                appended_speakers.append(
                                    DialogueSpeaker(
                                        id=speaker_id,
                                        name=speaker_id,
                                        voice_id=default_voice,
                                    )
                                )
                                existing_speaker_ids.add(speaker_id)
                            cue_id = f"ai-line-{scene_index + 1}-{line_index + 1}"[:64]
                            suffix = 2
                            while cue_id in existing_cue_ids:
                                cue_id = (
                                    f"ai-line-{scene_index + 1}-{line_index + 1}-{suffix}"
                                )[:64]
                                suffix += 1
                            existing_cue_ids.add(cue_id)
                            speaker = next(
                                (item for item in track.speakers if item.id == speaker_id),
                                None,
                            )
                            if speaker is None:
                                speaker = next(
                                    (
                                        item for item in appended_speakers
                                        if item.id == speaker_id
                                    ),
                                    None,
                                )
                            appended_cues.append(
                                DialogueCue(
                                    id=cue_id,
                                    speaker_id=speaker_id,
                                    text=line.text,
                                    start_seconds=scene_start + line.start_seconds,
                                    end_seconds=scene_start + line.end_seconds,
                                    voice_id=(
                                        speaker.voice_id if speaker and speaker.voice_id
                                        else default_voice
                                    ),
                                )
                            )
                        if validated_scene.dialogue:
                            ai_generated_scene_ids.append(scene.scene_id)
                            ai_generated_cue_count += len(validated_scene.dialogue)

                    if appended_cues:
                        enriched_track = track.model_copy(
                            update={
                                "duration_seconds": max(
                                    track.duration_seconds, scene_cursor
                                ),
                                "speakers": [*track.speakers, *appended_speakers],
                                "cues": sorted(
                                    [*track.cues, *appended_cues],
                                    key=lambda cue: (
                                        cue.start_seconds, cue.end_seconds, cue.id
                                    ),
                                ),
                            }
                        )
                        saved = dialogue_store.save(
                            workflow.story_id,
                            enriched_track,
                            expected_version=dialogue_record["version"],
                            actor="production-orchestrator",
                        )
                        dialogue_record = saved
                        track = DialogueTrack.model_validate(saved["track"])
                except Exception as exc:
                    # Optional AI enrichment must never replace or block manual cues.
                    dialogue_generation_error = (
                        f"{type(exc).__name__}: {exc}"
                    )[:500]

            detail = (
                f"Preserved {len(track.cues) - ai_generated_cue_count} existing manually authored "
                "dialogue cues."
            )
            if ai_generated_cue_count:
                detail += (
                    f" AI filled {ai_generated_cue_count} lines across "
                    f"{len(ai_generated_scene_ids)} previously silent scenes."
                )
            elif generate_missing_dialogue and missing_dialogue_scenes:
                detail += " No new dialogue was added."
            if dialogue_generation_error:
                detail += " AI dialogue generation failed; existing dialogue was retained."
            store.update(
                workflow_id,
                stage_updates={
                    "author_dialogue": {
                        "status": "completed" if ai_generated_cue_count else "skipped",
                        "cue_count": len(track.cues),
                        "ai_generation_enabled": generate_missing_dialogue,
                        "ai_generated_scene_ids": ai_generated_scene_ids,
                        "ai_generated_cue_count": ai_generated_cue_count,
                        "generation_error": dialogue_generation_error,
                        "detail": detail,
                    }
                },
            )

        failure_stage = "synthesize_dialogue"
        store.update(
            workflow_id,
            stage_updates={"synthesize_dialogue": {"status": "running"}},
        )
        synthesized_count = 0
        if track is not None and track.cues:
            # Resolve saved legacy language aliases (for example "en") against
            # the live provider catalog before attempting synthesis. Preserve valid
            # editorial voice choices.
            configured_provider = os.environ.get("STORYRIG_TTS_PROVIDER", "auto").strip().lower()
            use_kokoro = configured_provider in {"kokoro", "kokoro-onnx"} or (
                configured_provider == "auto"
                and bool(os.environ.get("STORYRIG_KOKORO_MODEL", "").strip()
                         or os.environ.get("STORYRIG_KOKORO_VOICES", "").strip())
            )
            installed_voice_ids = set(configured_kokoro_voice_ids()) if use_kokoro else set()
            default_voice = _resolve_dialogue_default_voice(sorted(installed_voice_ids))
            speaker_voices = {
                speaker.id: (
                    speaker.voice_id
                    if speaker.voice_id and (
                        not installed_voice_ids or speaker.voice_id in installed_voice_ids
                    )
                    else default_voice
                )
                for speaker in track.speakers
            }
            updated_speakers = [
                speaker.model_copy(update={"voice_id": speaker_voices[speaker.id]})
                for speaker in track.speakers
            ]
            updated_cues = [
                cue.model_copy(
                    update={
                        "voice_id": (
                            cue.voice_id if cue.voice_id and (
                                not installed_voice_ids or cue.voice_id in installed_voice_ids
                            ) else speaker_voices.get(cue.speaker_id, default_voice)
                        )
                    }
                )
                for cue in track.cues
            ]
            if updated_speakers != track.speakers or updated_cues != track.cues:
                saved = dialogue_store.save(
                    workflow.story_id,
                    track.model_copy(update={"speakers": updated_speakers, "cues": updated_cues}),
                    expected_version=dialogue_record["version"],
                    actor="production-orchestrator",
                )
                dialogue_record = saved
                track = DialogueTrack.model_validate(saved["track"])

            pending_cues = [cue.id for cue in track.cues if not cue.audio_file]
            version = dialogue_record["version"]
            for offset in range(0, len(pending_cues), 25):
                cue_ids = pending_cues[offset : offset + 25]
                result = _synthesize_director_dialogue_batch_impl(
                    workflow.story_id,
                    DialogueBatchSynthesisRequest(
                        expected_version=version,
                        cue_ids=cue_ids,
                        synthesized_by="production-orchestrator",
                    ),
                    allow_timing_overflow=True,
                )
                version = int(result["version"])
                synthesized_count += int(result["synthesized_count"])
                if result["failed_count"] or result["skipped_count"]:
                    raise ValueError(
                        "Dialogue synthesis did not complete for every cue: "
                        + str(result["results"])
                    )
                track = DialogueTrack.model_validate(result["track"])
                dialogue_record = {
                    "track": result["track"],
                    "version": version,
                    "updated_at": dialogue_store.get(workflow.story_id)["updated_at"],
                }

            has_measured_dialogue = track is not None and any(
                cue.audio_duration_seconds is not None for cue in track.cues
            )
            should_retime_dialogue = synthesized_count > 0 or has_measured_dialogue
            if track is not None and track.cues and should_retime_dialogue:
                audio_timed_track, audio_timed_scenes = (
                    _retime_dialogue_track_to_audio(track, draft.scenes)
                )
                if audio_timed_track != track:
                    saved = dialogue_store.save(
                        workflow.story_id,
                        audio_timed_track,
                        expected_version=dialogue_record["version"],
                        actor="production-audio-retimer",
                    )
                    dialogue_record = saved
                    track = DialogueTrack.model_validate(saved["track"])

                if audio_timed_scenes != draft.scenes:
                    expanded_draft = draft.model_copy(
                        update={"scenes": audio_timed_scenes}
                    )
                    updated_project = _director_store().update(
                        workflow.story_id,
                        brief,
                        expanded_draft,
                        expected_version=project.version,
                        actor="production-audio-retimer",
                    )
                    project = updated_project
                    draft = StoryDraft.model_validate(updated_project.draft)

            store.update(
                workflow_id,
                stage_updates={
                    "synthesize_dialogue": {
                        "status": "completed" if synthesized_count else "skipped",
                        "synthesized_count": synthesized_count,
                        "detail": (
                            f"Synthesized {synthesized_count} dialogue cues."
                            if synthesized_count
                            else "All dialogue cues already had audio; no synthesis was needed."
                        ),
                    }
                },
            )
        else:
            store.update(
                workflow_id,
                stage_updates={
                    "synthesize_dialogue": {
                        "status": "skipped",
                        "detail": "No dialogue cues require speech synthesis.",
                    }
                },
            )

        # Persist scene-level dialogue coverage after synthesis/retiming so
        # the editor can spot silent scenes before approving production.
        dialogue_coverage = _dialogue_scene_coverage(draft.scenes, track)
        store.update(
            workflow_id,
            stage_updates={
                "author_dialogue": {"scene_coverage": dialogue_coverage}
            },
        )

        failure_stage = "check_audio"
        store.update(
            workflow_id,
            stage_updates={"check_audio": {"status": "running"}},
        )
        audio_root = Path(os.environ.get("STORYRIG_AUDIO_ROOT", ".storyrig/audio")).resolve()
        missing_audio: list[str] = []
        dialogue_record = dialogue_store.get(workflow.story_id)
        if dialogue_record["track"] is not None:
            track = DialogueTrack.model_validate(dialogue_record["track"])
            for cue in track.cues:
                if cue.audio_file:
                    audio_path = (audio_root / cue.audio_file).resolve()
                    if audio_root not in audio_path.parents or not audio_path.is_file():
                        missing_audio.append(cue.id)
                elif track.cues:
                    missing_audio.append(cue.id)
        mix = _production_audio_mix_store().get(workflow.story_id)
        for audio_track in mix["tracks"]:
            candidate = (audio_root / audio_track["file"]).resolve()
            if audio_root not in candidate.parents or not candidate.is_file():
                missing_audio.append(audio_track["file"])
        if missing_audio:
            raise ValueError("Missing audio files: " + ", ".join(sorted(set(missing_audio))))

        # Signal inspection is deliberately advisory: unusual levels should be
        # visible to the editor, but must not silently rewrite audio or block review.
        audio_candidates: dict[str, Path] = {}
        if dialogue_record["track"] is not None:
            for cue in track.cues:
                if cue.audio_file and cue.audio_file.lower().endswith(".wav"):
                    audio_candidates[cue.audio_file] = (audio_root / cue.audio_file).resolve()
        for audio_track in mix["tracks"]:
            audio_file = audio_track["file"]
            if audio_file.lower().endswith(".wav"):
                audio_candidates[audio_file] = (audio_root / audio_file).resolve()
        quality_metrics = [
            _inspect_wav_quality(path) for _, path in sorted(audio_candidates.items())
        ]
        quality_warnings = [
            f"{metric['file']}: {warning}"
            for metric in quality_metrics
            for warning in metric.get("warnings", [])
        ]
        incomplete_count = sum(
            metric.get("status") != "inspected"
            or not metric.get("inspection_complete", False)
            for metric in quality_metrics
        )
        audio_detail = (
            "Dialogue audio and soundtrack references validated."
            if dialogue_record["track"] is not None or mix["tracks"]
            else "No dialogue or soundtrack authored; rendering will use silent audio."
        )
        if quality_warnings:
            audio_detail += f" {len(quality_warnings)} audio quality warning(s) need review."
        elif incomplete_count:
            audio_detail += (
                f" Signal inspection was partial for {incomplete_count} WAV file(s); "
                "one or more files exceeded inspection limits."
            )
        elif quality_metrics:
            audio_detail += f" Signal inspection passed for {len(quality_metrics)} WAV file(s)."
        else:
            audio_detail += " No WAV files were available for signal-level inspection."
        store.update(
            workflow_id,
            status="awaiting_approval",
            stage_updates={
                "check_audio": {
                    "status": "completed",
                    "detail": audio_detail,
                    "quality_status": _audio_quality_status(
                        quality_metrics, quality_warnings
                    ),
                    "quality_metrics": quality_metrics,
                    "quality_warnings": quality_warnings,
                },
                "approval_gate": {
                    "status": "waiting",
                    "detail": "Review the project in Studio and approve it to start MP4 rendering.",
                },
            },
        )
    except Exception as exc:
        try:
            store.update(
                workflow_id,
                status="failed",
                error=f"{type(exc).__name__}: {exc}",
                stage_updates={failure_stage: {"status": "failed", "error": str(exc)}},
            )
        except Exception:
            pass


def _schedule_prepare(workflow_id: str) -> bool:
    if not _capacity.acquire(blocking=False):
        return False

    def run() -> None:
        try:
            _execute_prepare(workflow_id)
        finally:
            _capacity.release()
            _schedule_next_queued()

    try:
        _executor.submit(run)
    except RuntimeError:
        _capacity.release()
        return False
    return True


def _start_render(workflow_id: str) -> None:
    store = _store()
    workflow = store.get(workflow_id)
    if workflow.status not in {"awaiting_approval", "failed"}:
        return

    # Keep the approval boundary authoritative even if this helper is invoked
    # outside the normal Studio approval callback or during recovery.
    from storyrig.api.routes import _director_store

    project = _director_store().get(workflow.story_id)
    if project.status != "approved":
        raise ValueError("Production rendering requires persisted project approval.")

    from storyrig.api.render_jobs import (
        ProductionRenderJobSubmission,
        submit_production_render_job,
    )

    result = submit_production_render_job(
        ProductionRenderJobSubmission(story_id=workflow.story_id)
    )
    store.update(
        workflow_id,
        status="rendering",
        render_job_id=str(result["id"]),
        error=None,
        stage_updates={
            "approval_gate": {"status": "completed", "detail": "Human approval verified."},
            "render_mp4": {"status": "running", "render_job_id": result["id"]},
        },
    )


def notify_project_approved(story_id: str) -> None:
    """Resume prepared workflows only after the persisted project is approved."""
    for workflow in _store().list_recent(story_id, limit=100):
        if workflow.status == "awaiting_approval":
            try:
                _start_render(workflow.id)
            except Exception as exc:
                _store().update(
                    workflow.id,
                    status="failed",
                    error=f"{type(exc).__name__}: {exc}",
                    stage_updates={"render_mp4": {"status": "failed", "error": str(exc)}},
                )


def _schedule_next_queued() -> None:
    for pending in _store().list_by_status("queued"):
        if not _schedule_prepare(pending.id):
            break


def recover_and_schedule_production_workflows() -> None:
    store = _store()
    store.recover_interrupted()
    for workflow in store.list_by_status("queued"):
        if not _schedule_prepare(workflow.id):
            break
    # If approval happened just before a process restart, do not strand the job.
    from storyrig.api.routes import _director_store

    for workflow in store.list_by_status("awaiting_approval"):
        try:
            if _director_store().get(workflow.story_id).status == "approved":
                try:
                    _start_render(workflow.id)
                except Exception as exc:
                    store.update(
                        workflow.id,
                        status="failed",
                        error=f"{type(exc).__name__}: {exc}",
                        stage_updates={"render_mp4": {"status": "failed", "error": str(exc)}},
                    )
        except Exception:
            continue


def _refresh(workflow: ProductionWorkflow) -> ProductionWorkflow:
    if workflow.status != "rendering" or not workflow.render_job_id:
        return workflow
    from storyrig.api.render_jobs import _store as render_store

    render = render_store().get(workflow.render_job_id)
    if render.status == "completed":
        render_stage: dict[str, object] = {
            "status": "completed",
            "detail": "MP4 is ready.",
        }
        quality_report = (render.result or {}).get("quality")
        if isinstance(quality_report, dict):
            render_stage["quality_report"] = quality_report
            render_stage["quality_status"] = (
                "warnings" if quality_report.get("warnings") else "passed"
            )
        return _store().update(
            workflow.id,
            status="completed",
            stage_updates={"render_mp4": render_stage},
        )
    if render.status in {"failed", "cancelled"}:
        return _store().update(
            workflow.id,
            status="failed",
            error=render.error or f"Render job {render.status}.",
            stage_updates={"render_mp4": {"status": render.status, "error": render.error}},
        )
    return workflow


class ProductionWorkflowRequest(BaseModel):
    """Explicit opt-ins for bounded AI scene backgrounds and missing dialogue."""

    generate_missing_backgrounds: bool = False
    max_generated_images: int = Field(default=3, ge=1, le=10)
    generate_missing_dialogue: bool = False


@router.post("", status_code=202)
def submit_production_workflow(
    story_id: str,
    request: ProductionWorkflowRequest | None = None,
) -> dict[str, object]:
    request = request or ProductionWorkflowRequest()
    from storyrig.api.routes import _director_store
    from storyrig.core.director_store import DirectorDraftNotFound

    try:
        project = _director_store().get(story_id)
    except DirectorDraftNotFound as exc:
        raise HTTPException(status_code=404, detail="Director project not found.") from exc
    if project.status != "pending_approval":
        raise HTTPException(
            status_code=409,
            detail="Prepare production before approving the project.",
        )
    workflow = _store().create(
        story_id,
        generate_missing_backgrounds=request.generate_missing_backgrounds,
        max_generated_images=request.max_generated_images,
        generate_missing_dialogue=request.generate_missing_dialogue,
    )
    _schedule_prepare(workflow.id)
    return _serialize(workflow)


@router.get("")
def list_production_workflows(story_id: str, limit: int = 10) -> dict[str, object]:
    try:
        workflows = _store().list_recent(story_id, limit=limit)
        return {"workflows": [_serialize(_refresh(item)) for item in workflows]}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{workflow_id}/events")
def stream_production_workflow_events(
    story_id: str,
    workflow_id: str,
    max_seconds: int = Query(default=300, ge=1, le=300),
) -> StreamingResponse:
    """Stream workflow snapshots as Server-Sent Events until the job is terminal."""
    try:
        workflow = _store().get(workflow_id)
    except ProductionWorkflowNotFound as exc:
        raise HTTPException(status_code=404, detail="Production workflow not found.") from exc
    if workflow.story_id != story_id:
        raise HTTPException(status_code=404, detail="Production workflow not found.")

    def events():
        deadline = time.monotonic() + max_seconds
        last_updated_at = None
        last_heartbeat = time.monotonic()
        while True:
            current = _refresh(_store().get(workflow_id))
            now = time.monotonic()
            if current.updated_at != last_updated_at:
                payload = json.dumps(_serialize(current), ensure_ascii=False)
                yield (
                    f"event: workflow\nid: {current.updated_at}\n"
                    f"data: {payload}\n\n"
                )
                last_updated_at = current.updated_at
                last_heartbeat = now
            elif now - last_heartbeat >= 10:
                yield ": keep-alive\n\n"
                last_heartbeat = now
            if current.status in {"awaiting_approval", "completed", "failed"}:
                break
            remaining = deadline - now
            if remaining <= 0:
                break
            time.sleep(min(0.5, remaining))

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.get("/{workflow_id}")
def read_production_workflow(story_id: str, workflow_id: str) -> dict[str, object]:
    try:
        workflow = _store().get(workflow_id)
    except ProductionWorkflowNotFound as exc:
        raise HTTPException(status_code=404, detail="Production workflow not found.") from exc
    if workflow.story_id != story_id:
        raise HTTPException(status_code=404, detail="Production workflow not found.")
    return _serialize(_refresh(workflow))


@router.post("/{workflow_id}/retry")
def retry_production_workflow(story_id: str, workflow_id: str) -> dict[str, object]:
    try:
        workflow = _store().get(workflow_id)
    except ProductionWorkflowNotFound as exc:
        raise HTTPException(status_code=404, detail="Production workflow not found.") from exc
    if workflow.story_id != story_id:
        raise HTTPException(status_code=404, detail="Production workflow not found.")
    if workflow.status != "failed":
        raise HTTPException(status_code=409, detail="Only failed workflows can be retried.")
    from storyrig.api.routes import _director_store

    project = _director_store().get(story_id)
    if project.status == "approved":
        try:
            _start_render(workflow_id)
        except Exception as exc:
            failed = _store().update(
                workflow_id,
                status="failed",
                error=f"{type(exc).__name__}: {exc}",
                stage_updates={"render_mp4": {"status": "failed", "error": str(exc)}},
            )
            raise HTTPException(status_code=503, detail=failed.error) from exc
        return _serialize(_store().get(workflow_id))
    updates = {
        stage["id"]: {
            "status": "blocked" if stage["id"] == "render_mp4" else "queued",
            "error": None,
        }
        for stage in workflow.stages
    }
    workflow = _store().update(
        workflow_id,
        status="queued",
        error=None,
        stage_updates=updates,
    )
    if not _schedule_prepare(workflow_id):
        raise HTTPException(status_code=503, detail="Production worker capacity is full.")
    return _serialize(workflow)
