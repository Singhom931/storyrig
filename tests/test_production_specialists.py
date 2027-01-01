from __future__ import annotations

import io
import json
import wave

from storyrig.core.character_library import CharacterLibraryStore
from storyrig.core.dialogue import DialogueTrack
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_orchestrator import AssetSourcingPolicies
from storyrig.core.models import CharacterDefinition
from storyrig.core.production_runtime import create_production_runtime_from_env
from storyrig.core.production_specialists import (
    SceneComposeInput,
    StoryGenerateInput,
    VideoRenderInput,
    create_core_specialist_registry,
)
from storyrig.core.production_tasks import ProductionTaskGraphStore, ProductionTaskSpec
from storyrig.core.props import PropDefinition
from storyrig.core.scene_compositions import SceneCompositionStore
from storyrig.core.scene_library import SceneTemplateDefinition
from storyrig.core.specialist_dispatcher import ProductionTaskDispatcher
from storyrig.core.world import WorldDefinition
from storyrig.core.world_store import WorldDefinitionStore
from storyrig.render.scene_svg import ScenePreviewRequest


def test_video_render_input_defaults_to_standard_quality() -> None:
    request = VideoRenderInput(story_id="quality-check")
    assert request.render_profile == "standard"


class FakeDirectorProvider:
    def __init__(self):
        self.brief_calls = 0
        self.draft_calls = 0
        self.dialogue_calls = 0
        self.voice_casting_calls = 0
        self.dialogue_result = None

    def generate_structured(self, *, user_prompt, schema_name="story_brief", **_kwargs):
        if schema_name.startswith("storyrig_") and schema_name.endswith("_asset"):
            fields = {
                line.split(":", 1)[0].strip(): line.split(":", 1)[1].strip()
                for line in user_prompt.splitlines()
                if ":" in line
            }
            stable_id = fields["stable id"]
            name = fields["name"]
            kind = schema_name.removeprefix("storyrig_").removesuffix("_asset")
            if kind == "character":
                return CharacterDefinition(
                    id=stable_id, name=name, hair_style="curly", clothing_style="coat"
                ).model_dump(mode="json")
            if kind == "scene":
                return SceneTemplateDefinition(
                    id=stable_id,
                    name=name,
                    scene=ScenePreviewRequest(id=stable_id, title=name),
                ).model_dump(mode="json")
            if kind in {"prop", "object"}:
                return PropDefinition(
                    id=stable_id, name=name, material="metal"
                ).model_dump(mode="json")
        if schema_name == "storyrig_world_definition":
            brief_json = user_prompt.split("Story brief:\n", 1)[1].split(
                "\n\nStory draft:", 1
            )[0]
            draft_json = user_prompt.split("Story draft:\n", 1)[1].split(
                "\n\nReturn", 1
            )[0]
            brief = json.loads(brief_json)
            draft = json.loads(draft_json)
            location_ids = brief["location_ids"]
            region_id = "story-region"
            return WorldDefinition(
                id=brief["story_id"],
                name=brief["title"],
                characters=[
                    CharacterDefinition(id=item, name=item.title())
                    for item in brief["cast_ids"]
                ],
                regions=[{
                    "id": region_id,
                    "name": "Story Region",
                    "location_ids": location_ids,
                }],
                locations=[{
                    "id": location_id,
                    "name": location_id.replace("_", " ").title(),
                    "region_id": region_id,
                } for location_id in location_ids],
                scenes=[{
                    "scene_id": scene["scene_id"],
                    "location_id": scene.get("location_id") or location_ids[0],
                    "environment_description": scene["summary"],
                } for scene in draft["scenes"]],
            ).model_dump(mode="json")
        if schema_name == "storyrig_voice_casting_plan":
            self.voice_casting_calls += 1
            return {
                "assignments": [{
                    "speaker_id": "fox",
                    "voice_id": "warm-en",
                    "speaking_rate": 0.98,
                }],
            }
        if schema_name == "storyrig_dialogue_track":
            self.dialogue_calls += 1
            return self.dialogue_result or {
                "id": "lantern-fox",
                "duration_seconds": 8,
                "speakers": [{"id": "fox", "name": "Fox"}],
                "cues": [{
                    "id": "fox-line-1",
                    "speaker_id": "fox",
                    "text": "The lanterns are still warm.",
                    "start_seconds": 1,
                    "end_seconds": 3,
                }],
            }
        self.brief_calls += 1
        story_id = next(
            line.split(":", 1)[1].strip()
            for line in user_prompt.splitlines()
            if line.startswith("story_id:")
        )
        return {
            "story_id": story_id,
            "title": "The Lantern Fox",
            "premise": "A fox follows a trail of lanterns through a winter forest.",
            "genre": "fantasy",
            "tone": "hopeful",
            "target_duration_seconds": 8,
            "desired_scene_count": 1,
            "cast_ids": ["fox"],
            "location_ids": ["forest"],
        }

    def generate(self, brief: StoryBrief, *, output_schema):
        self.draft_calls += 1
        return StoryDraft(
            story_id=brief.story_id,
            title=brief.title,
            scenes=[
                DirectorSceneDraft(
                    scene_id="opening",
                    title="The lantern path",
                    summary="A fox discovers lanterns in a snowy forest.",
                    dramatic_purpose="Introduce the fox and its goal.",
                    duration_seconds=8,
                    character_ids=["fox"],
                    location_id="forest",
                )
            ],
        )


def test_builtin_story_and_scene_specialists_run_as_a_dependency_chain(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    task_store = ProductionTaskGraphStore(database)
    task_store.create_graph(
        "fox-workflow",
        [
            ProductionTaskSpec(
                "story",
                "story.generate",
                {
                    "prompt": "A fox follows lanterns through a winter forest.",
                    "story_id": "lantern-fox",
                },
            ),
            ProductionTaskSpec(
                "scenes",
                "scene.compose",
                {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    }
                },
                dependencies=("story",),
            ),
        ],
    )
    dispatcher = ProductionTaskDispatcher(task_store, registry)

    story_result = dispatcher.dispatch_ready("fox-workflow")[0]
    scene_result = dispatcher.dispatch_ready("fox-workflow")[0]

    assert story_result.status == "succeeded"
    assert story_result.output == {
        "story_id": "lantern-fox",
        "title": "The Lantern Fox",
        "scene_ids": ["opening"],
    }
    assert scene_result.status == "succeeded"
    assert scene_result.output == {
        "story_id": "lantern-fox",
        "scene_ids": ["opening"],
        "composition_version": 1,
        "asset_resolution": [
            {
                "kind": "character",
                "asset_id": "character:fox",
                "name": "Fox",
                "version": 1,
                "reused": False,
            },
            {
                "kind": "scene",
                "asset_id": "scene:opening",
                "name": "The lantern path",
                "version": 1,
                "reused": False,
            },
        ],
    }
    assert provider.brief_calls == 1
    assert provider.draft_calls == 1


def test_story_specialist_persists_director_planned_scene_ids(tmp_path):
    database = tmp_path / "director.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    capability = registry.get("story.generate")
    assert capability is not None

    result = capability.handler(
        StoryGenerateInput(
            prompt="A fox follows lanterns through a winter forest.",
            story_id="planned-fox",
            scene_ids=["arrival"],
        )
    )

    assert result["scene_ids"] == ["arrival"]
    saved = capability.handler(
        StoryGenerateInput(
            prompt="A different prompt should not replace the existing project.",
            story_id="planned-fox",
            scene_ids=["ignored"],
        )
    )
    assert saved["scene_ids"] == ["arrival"]


def test_story_specialist_rejects_duplicate_planned_scene_ids(tmp_path):
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=tmp_path / "director.sqlite3"
    )
    capability = registry.get("story.generate")
    assert capability is not None

    import pytest

    with pytest.raises(ValueError, match="unique stable identifiers"):
        capability.handler(
            StoryGenerateInput(
                prompt="A fox story",
                story_id="duplicate-scenes",
                scene_ids=["opening", "opening"],
            )
        )


def test_builtin_specialists_are_idempotent_after_side_effect_before_task_ack(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    assert story_capability is not None
    request = story_capability.input_model.model_validate(
        {
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        }
    )

    first = story_capability.handler(request)
    second = story_capability.handler(request)

    assert first == second
    assert provider.brief_calls == 1
    assert provider.draft_calls == 1

    scene_capability = registry.get("scene.compose")
    assert scene_capability is not None
    scene_request = scene_capability.input_model.model_validate(
        {"story_id": "lantern-fox"}
    )
    first_scene = scene_capability.handler(scene_request)
    second_scene = scene_capability.handler(scene_request)

    assert first_scene["story_id"] == second_scene["story_id"] == "lantern-fox"
    assert first_scene["scene_ids"] == second_scene["scene_ids"] == ["opening"]
    assert first_scene["composition_version"] == second_scene["composition_version"] == 1
    assert [item["asset_id"] for item in first_scene["asset_resolution"]] == [
        item["asset_id"] for item in second_scene["asset_resolution"]
    ]
    assert all(not item["reused"] for item in first_scene["asset_resolution"])
    assert all(item["reused"] for item in second_scene["asset_resolution"])


def test_runtime_factory_exposes_registered_contracts_to_model_planner(
    tmp_path, monkeypatch
):
    from storyrig.core import production_runtime

    provider = FakeDirectorProvider()
    monkeypatch.setattr(
        production_runtime,
        "create_director_provider_from_env",
        lambda: provider,
    )

    runtime = create_production_runtime_from_env(
        database_path=tmp_path / "runtime.sqlite3"
    )

    assert runtime.specialists.kinds() == (
        "asset.resolve",
        "dialogue.generate",
        "dialogue.synthesize",
        "revision.camera.apply",
        "revision.dialogue.apply",
        "revision.prop.apply",
        "revision.prop.interaction.apply",
        "revision.prop.map.apply",
        "revision.scene.environment.apply",
        "scene.compose",
        "story.generate",
        "video.render",
        "voice.assign",
        "world.build",
    )
    assert set(runtime.planner.specialist_contracts) == {
        "asset.resolve",
        "dialogue.generate",
        "dialogue.synthesize",
        "scene.compose",
        "voice.assign",
        "story.generate",
        "video.render",
        "world.build",
    }
    assert "story_id" in runtime.planner.specialist_contracts["scene.compose"]["input"][
        "properties"
    ]



def test_asset_resolver_specialist_reuses_saved_character_without_generation(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    CharacterLibraryStore(database).save(
        CharacterDefinition(id="fox", name="Fox", hair_style="curly")
    )
    capability = registry.get("asset.resolve")
    assert capability is not None
    request = capability.input_model.model_validate(
        {
            "kind": "character",
            "policy": "saved_only",
            "name": "Fox",
            "stable_id": "fox",
        }
    )

    result = capability.handler(request)

    assert result["asset_id"] == "character:fox"
    assert result["reused"] is True
    assert result["version"] == 1
    assert provider.brief_calls == 0



def test_dialogue_specialist_generates_and_persists_track_idempotently(tmp_path):
    from storyrig.core.dialogue_store import DialogueTrackStore

    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    dialogue_capability = registry.get("dialogue.generate")
    assert story_capability is not None
    assert dialogue_capability is not None

    story_capability.handler(
        story_capability.input_model.model_validate({
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    request = dialogue_capability.input_model.model_validate(
        {"story_id": "lantern-fox"}
    )

    first = dialogue_capability.handler(request)
    second = dialogue_capability.handler(request)
    saved = DialogueTrackStore(database).get("lantern-fox")

    assert first == second
    assert first == {
        "story_id": "lantern-fox",
        "dialogue_version": 1,
        "cue_count": 1,
        "speaker_count": 1,
    }
    assert saved["version"] == 1
    assert DialogueTrack.model_validate(saved["track"]).cues[0].text == (
        "The lanterns are still warm."
    )
    assert provider.dialogue_calls == 1


def test_dialogue_specialist_rejects_speakers_outside_story_cast(tmp_path):
    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    provider.dialogue_result = {
        "id": "lantern-fox",
        "duration_seconds": 8,
        "speakers": [{"id": "stranger", "name": "Stranger"}],
        "cues": [{
            "id": "stranger-line",
            "speaker_id": "stranger",
            "text": "Who goes there?",
            "start_seconds": 1,
            "end_seconds": 3,
        }],
    }
    registry = create_core_specialist_registry(provider, database_path=database)
    story_capability = registry.get("story.generate")
    dialogue_capability = registry.get("dialogue.generate")
    assert story_capability is not None
    assert dialogue_capability is not None
    story_capability.handler(
        story_capability.input_model.model_validate({
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        })
    )

    import pytest

    with pytest.raises(ValueError, match="not in the story cast"):
        dialogue_capability.handler(
            dialogue_capability.input_model.model_validate(
                {"story_id": "lantern-fox"}
            )
        )


class FakeSpeechProvider:
    def synthesize(self, request):
        assert request.voice_id in {"warm-en", "bright-en"}
        output = io.BytesIO()
        with wave.open(output, "wb") as audio_file:
            audio_file.setnchannels(1)
            audio_file.setsampwidth(2)
            audio_file.setframerate(8000)
            audio_file.writeframes(bytes(2) * 4000)
        return output.getvalue()

    def list_voices(self):
        return [
            {
                "id": "warm-en",
                "name": "Warm English",
                "language": "en",
                "age_gender": "unknown",
                "priority": 1,
            },
            {
                "id": "bright-en",
                "name": "Bright English",
                "language": "en",
                "age_gender": "unknown",
                "priority": 2,
            },
        ]


def test_voice_casting_uses_available_catalog_and_persists_assignments(tmp_path):
    from storyrig.core.dialogue_store import DialogueTrackStore

    database = tmp_path / "director.sqlite3"
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(
        provider,
        database_path=database,
        speech_provider=FakeSpeechProvider(),
    )
    story = registry.get("story.generate")
    dialogue = registry.get("dialogue.generate")
    voice = registry.get("voice.assign")
    assert story is not None and dialogue is not None and voice is not None
    story.handler(story.input_model.model_validate({
        "prompt": "A fox follows lanterns through a winter forest.",
        "story_id": "lantern-fox",
    }))
    dialogue.handler(dialogue.input_model.model_validate({"story_id": "lantern-fox"}))

    first = voice.handler(voice.input_model.model_validate({"story_id": "lantern-fox"}))
    second = voice.handler(voice.input_model.model_validate({"story_id": "lantern-fox"}))
    saved = DialogueTrackStore(database).get("lantern-fox")
    track = DialogueTrack.model_validate(saved["track"])

    assert first == {
        "story_id": "lantern-fox",
        "dialogue_version": 2,
        "assigned_speakers": 1,
        "available_voices": 2,
    }
    assert second == {
        "story_id": "lantern-fox",
        "dialogue_version": 2,
        "assigned_speakers": 1,
        "available_voices": 2,
    }
    assert track.speakers[0].voice_id == "warm-en"
    assert track.cues[0].voice_id == "warm-en"
    assert track.cues[0].speaking_rate == 0.98
    assert provider.voice_casting_calls == 1



def test_director_runs_prompt_to_render_dependency_chain_with_generated_audio(
    tmp_path, monkeypatch
):
    import json
    import shutil
    import subprocess
    import time
    from pathlib import Path

    import pytest

    from storyrig.core.director_orchestrator import DirectorOrchestrator
    from storyrig.core.render_jobs import RenderJobStore

    ffprobe = shutil.which("ffprobe")
    if not ffprobe or not shutil.which("ffmpeg"):
        pytest.skip("FFmpeg and ffprobe are required for the real prompt-to-render test.")

    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "render-jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "render-output"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    monkeypatch.setenv("STORYRIG_RENDER_RETENTION_SECONDS", "3600")

    class MultiSceneDirectorProvider(FakeDirectorProvider):
        def generate(self, brief, *, output_schema):
            self.draft_calls += 1
            return StoryDraft(
                story_id=brief.story_id,
                title="The Lantern Fox",
                scenes=[
                    DirectorSceneDraft(
                        scene_id="opening",
                        title="The lantern path",
                        summary="A fox discovers a lantern in a snowy forest.",
                        dramatic_purpose="Introduce the fox and its goal.",
                        duration_seconds=4,
                        character_ids=["fox"],
                        location_id="forest",
                    ),
                    DirectorSceneDraft(
                        scene_id="closing",
                        title="The warm clearing",
                        summary="The fox carries the lantern into a sheltered clearing.",
                        dramatic_purpose="Resolve the fox's journey.",
                        duration_seconds=4,
                        character_ids=["fox"],
                        location_id="forest",
                    ),
                ],
            )

    provider = MultiSceneDirectorProvider()
    provider.dialogue_result = {
        "id": "prompt-to-render-fox",
        "duration_seconds": 8,
        "speakers": [{"id": "fox", "name": "Fox"}],
        "cues": [{
            "id": "fox-line-1",
            "speaker_id": "fox",
            "text": "The lanterns are still warm.",
            "start_seconds": 1,
            "end_seconds": 3,
        }],
    }
    registry = create_core_specialist_registry(
        provider,
        database_path=database,
        speech_provider=FakeSpeechProvider(),
    )
    task_store = ProductionTaskGraphStore(database)
    prompt = "A fox discovers a lantern in a snowy forest."
    plan = {
        "title": "The Lantern Fox",
        "source_prompt": prompt,
        "asset_policies": {
            "scenes": "mixed",
            "characters": "mixed",
            "props": "mixed",
            "objects": "mixed",
        },
        "tasks": [
            {
                "id": "story",
                "kind": "story.generate",
                "input": {
                    "prompt": prompt,
                    "story_id": "prompt-to-render-fox",
                    "scene_ids": ["opening", "closing"],
                },
            },
            {
                "id": "world",
                "kind": "world.build",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    },
                },
                "dependencies": ["story"],
            },
            {
                "id": "opening-template",
                "kind": "asset.resolve",
                "input": {
                    "kind": "scene",
                    "name": "The lantern path",
                    "stable_id": "opening",
                },
                "dependencies": ["world"],
            },
            {
                "id": "closing-template",
                "kind": "asset.resolve",
                "input": {
                    "kind": "scene",
                    "name": "The warm clearing",
                    "stable_id": "closing",
                },
                "dependencies": ["world"],
            },
            {
                "id": "compose",
                "kind": "scene.compose",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    },
                },
                "dependencies": ["story", "world", "opening-template", "closing-template"],
            },
            {
                "id": "dialogue",
                "kind": "dialogue.generate",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "story", "path": "story_id"}
                    },
                },
                "dependencies": ["story"],
            },
            {
                "id": "voices",
                "kind": "voice.assign",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "dialogue", "path": "story_id"}
                    },
                },
                "dependencies": ["dialogue"],
            },
            {
                "id": "speech",
                "kind": "dialogue.synthesize",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "voices", "path": "story_id"}
                    },
                },
                "dependencies": ["voices"],
            },
            {
                "id": "render",
                "kind": "video.render",
                "input": {
                    "story_id": {
                        "$task_output": {"task_id": "compose", "path": "story_id"}
                    },
                    "render_profile": "draft",
                },
                "dependencies": ["compose", "speech"],
            },
        ],
    }
    director = DirectorOrchestrator(
        planner=lambda _prompt: plan,
        task_store=task_store,
        dispatcher=ProductionTaskDispatcher(task_store, registry),
    )

    submitted = director.submit_prompt(prompt, workflow_id="prompt-to-render")
    results = director.run_until_quiescent(submitted.workflow_id)

    assert len(results) == 9
    assert all(result.status == "succeeded" for result in results)
    assert director.progress(submitted.workflow_id).completed_ratio == 1.0

    from storyrig.core.dialogue_store import DialogueTrackStore

    dialogue = DialogueTrackStore(database).get("prompt-to-render-fox")
    track = DialogueTrack.model_validate(dialogue["track"])
    assert len(track.cues) == 1
    assert track.cues[0].voice_id == "warm-en"
    assert track.cues[0].audio_file
    assert (tmp_path / "audio" / track.cues[0].audio_file).is_file()

    composition = SceneCompositionStore(database).get("prompt-to-render-fox")
    assert set(composition["scene_requests"]) == {"opening", "closing"}
    assert all(
        any(
            item["definition"]["id"] == "fox"
            for item in composition["scene_requests"][scene_id]["characters"]
        )
        for scene_id in ("opening", "closing")
    )
    render_task = task_store.get(submitted.workflow_id, "render")
    assert render_task.output["story_id"] == "prompt-to-render-fox"
    assert render_task.output["status"] == "queued"
    render_job_id = render_task.output["render_job_id"]

    render_store = RenderJobStore(tmp_path / "render-jobs.sqlite3")
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        render_job = render_store.get(render_job_id)
        if render_job.status in {"completed", "failed", "cancelled"}:
            break
        time.sleep(0.1)
    else:
        pytest.fail("Real MP4 render did not finish within 90 seconds.")

    assert render_job.status == "completed", render_job.error
    assert render_job.result_path
    video_path = tmp_path / "autonomous-prompt-to-render.mp4"
    video_path.write_bytes(Path(render_job.result_path).read_bytes())
    assert video_path.stat().st_size > 0
    probe = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height",
            "-of",
            "json",
            str(video_path),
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
    assert len(video_streams) == 1
    assert video_streams[0]["codec_name"] == "h264"
    assert video_streams[0]["width"] > 0
    assert video_streams[0]["height"] > 0
    assert len(audio_streams) == 1
    assert audio_streams[0]["codec_name"] == "aac"
    assert 7.5 <= float(metadata["format"]["duration"]) <= 8.5


def test_video_render_specialist_submits_a_render_job(tmp_path):
    submissions = []

    def submit(story_id, render_profile):
        submissions.append((story_id, render_profile))
        return {"id": "render-job-123", "status": "queued"}

    registry = create_core_specialist_registry(
        FakeDirectorProvider(),
        database_path=tmp_path / "director.sqlite3",
        render_submitter=submit,
    )
    capability = registry.get("video.render")
    assert capability is not None

    result = capability.handler(
        capability.input_model.model_validate({
            "story_id": "winter-fox",
            "render_profile": "standard",
        })
    )

    assert submissions == [("winter-fox", "standard")]
    assert result == {
        "story_id": "winter-fox",
        "render_job_id": "render-job-123",
        "status": "queued",
    }


def test_dialogue_synthesis_specialist_generates_and_persists_audio_idempotently(
    tmp_path, monkeypatch
):
    from storyrig.core.dialogue_store import DialogueTrackStore

    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    provider = FakeDirectorProvider()
    speech = FakeSpeechProvider()
    registry = create_core_specialist_registry(
        provider,
        database_path=database,
        speech_provider=speech,
    )
    story = registry.get("story.generate")
    dialogue = registry.get("dialogue.generate")
    voice = registry.get("voice.assign")
    synthesis = registry.get("dialogue.synthesize")
    assert story is not None and dialogue is not None
    assert voice is not None and synthesis is not None

    story.handler(story.input_model.model_validate({
        "prompt": "A fox follows lanterns through a winter forest.",
        "story_id": "lantern-fox",
    }))
    dialogue.handler(dialogue.input_model.model_validate({"story_id": "lantern-fox"}))
    voice.handler(voice.input_model.model_validate({"story_id": "lantern-fox"}))

    request = synthesis.input_model.model_validate({"story_id": "lantern-fox"})
    first = synthesis.handler(request)
    second = synthesis.handler(request)
    saved = DialogueTrackStore(database).get("lantern-fox")
    track = DialogueTrack.model_validate(saved["track"])
    cue = track.cues[0]

    assert first == {
        "story_id": "lantern-fox",
        "dialogue_version": 3,
        "synthesized_cues": 1,
        "total_cues": 1,
    }
    assert second == {
        "story_id": "lantern-fox",
        "dialogue_version": 3,
        "synthesized_cues": 0,
        "total_cues": 1,
    }
    assert cue.audio_file is not None
    assert (audio_root / cue.audio_file).is_file()
    assert cue.audio_duration_seconds == 0.5
    assert saved["version"] == 3


def test_voice_casting_rejects_voice_ids_not_in_provider_inventory(tmp_path):
    from storyrig.core.dialogue_store import DialogueTrackStore

    class InvalidVoicePlanner(FakeDirectorProvider):
        def generate_structured(self, *, schema_name="story_brief", **kwargs):
            if schema_name == "storyrig_voice_casting_plan":
                return {
                    "assignments": [{
                        "speaker_id": "fox",
                        "voice_id": "made-up-voice",
                        "speaking_rate": 1.0,
                    }],
                }
            return super().generate_structured(schema_name=schema_name, **kwargs)

    database = tmp_path / "director.sqlite3"
    provider = InvalidVoicePlanner()
    registry = create_core_specialist_registry(
        provider,
        database_path=database,
        speech_provider=FakeSpeechProvider(),
    )
    story = registry.get("story.generate")
    dialogue = registry.get("dialogue.generate")
    voice = registry.get("voice.assign")
    assert story is not None and dialogue is not None and voice is not None
    story.handler(story.input_model.model_validate({
        "prompt": "A fox follows lanterns through a winter forest.",
        "story_id": "lantern-fox",
    }))
    dialogue.handler(dialogue.input_model.model_validate({"story_id": "lantern-fox"}))

    import pytest

    with pytest.raises(ValueError, match="unavailable voice IDs"):
        voice.handler(voice.input_model.model_validate({"story_id": "lantern-fox"}))
    assert DialogueTrackStore(database).get("lantern-fox")["version"] == 1




def test_scene_specialist_places_resolved_prop_asset_in_scene(tmp_path):
    database = tmp_path / "director.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    story = registry.get("story.generate")
    compose = registry.get("scene.compose")
    assert story is not None and compose is not None

    story_request = StoryGenerateInput(
        prompt="A fox follows lanterns through a winter forest.",
        story_id="lantern-fox",
    )
    story.handler(story_request)
    # First persist the scene without resolved assets. The later Director asset
    # tasks must enrich this saved composition without replacing its layout.
    initial = compose.handler(SceneComposeInput(story_id="lantern-fox"))
    assert initial["composition_version"] == 1
    composition_store = SceneCompositionStore(database)
    saved_initial = composition_store.get("lantern-fox")
    customized_scenes = saved_initial["scene_requests"]
    customized_scenes["opening"]["camera_x"] = 123
    composition_store.save(
        "lantern-fox",
        customized_scenes,
        expected_version=saved_initial["version"],
        actor="test",
    )

    props = [
        PropDefinition(
            id=f"lantern-{index}",
            name=f"Lantern {index}",
            width=30,
            height=48,
            color="#E9B44C",
            material="metal",
        )
        for index in range(6)
    ]
    compose_request = SceneComposeInput(
        story_id="lantern-fox",
        resolved_assets=[
            {
                "kind": "prop",
                "asset_id": f"prop:{prop.id}",
                "name": prop.name,
                "version": 1,
                "reused": True,
                "payload": prop.model_dump(mode="json"),
                "scene_id": "opening",
            }
            for prop in props
        ],
    )

    output = compose.handler(compose_request)
    saved = SceneCompositionStore(database).get("lantern-fox")
    scene = saved["scene_requests"]["opening"]
    loose_props = scene["loose_props"]
    assert output["composition_version"] == 3
    assert scene["camera_x"] == 123
    assert len(output["asset_resolution"]) == 8
    assert [item["definition"]["id"] for item in loose_props] == [
        f"lantern-{index}" for index in range(6)
    ]
    assert loose_props[0]["position"]["x"] == 180
    assert loose_props[4]["position"]["x"] == 1060
    assert loose_props[5]["position"]["x"] == 180
    assert loose_props[5]["position"]["y"] == loose_props[0]["position"]["y"] - 70
    assert loose_props[0]["definition"]["color"] == "#E9B44C"

def test_scene_composition_generates_and_persists_new_character_and_scene_assets(
    tmp_path,
):
    from storyrig.core.scene_library import (
        SceneTemplateDefinition,
        SceneTemplateLibraryStore,
    )
    from storyrig.render.scene_svg import ScenePreviewRequest

    class GeneratingAssetProvider(FakeDirectorProvider):
        def generate_structured(
            self, *, user_prompt, schema_name="story_brief", **kwargs
        ):
            if schema_name == "storyrig_character_asset":
                assert "stable id: fox" in user_prompt
                return CharacterDefinition(
                    id="fox",
                    name="Fox",
                    hair_style="curly",
                    clothing_style="coat",
                ).model_dump(mode="json")
            if schema_name == "storyrig_scene_asset":
                assert "stable id: opening" in user_prompt
                return SceneTemplateDefinition(
                    id="opening",
                    name="The Lantern Forest",
                    scene=ScenePreviewRequest(
                        id="opening",
                        title="The reusable lantern forest",
                        background_color="#123456",
                        ground_color="#654321",
                    ),
                ).model_dump(mode="json")
            return super().generate_structured(
                user_prompt=user_prompt, schema_name=schema_name, **kwargs
            )

    database = tmp_path / "director.sqlite3"
    provider = GeneratingAssetProvider()
    registry = create_core_specialist_registry(provider, database_path=database)
    story = registry.get("story.generate")
    compose = registry.get("scene.compose")
    assert story is not None and compose is not None

    story.handler(
        StoryGenerateInput(
            prompt="A fox follows lanterns through a winter forest.",
            story_id="generated-fox",
        )
    )
    result = compose.handler(
        SceneComposeInput(
            story_id="generated-fox",
            asset_policies=AssetSourcingPolicies(
                characters="generate_new",
                scenes="generate_new",
            ),
        )
    )

    saved_character = CharacterLibraryStore(database).get("fox")
    saved_template = SceneTemplateLibraryStore(database).get("opening")
    saved_scene = SceneCompositionStore(database).get("generated-fox")
    composition = saved_scene["scene_requests"]["opening"]
    character = composition["characters"][0]["definition"]

    assert saved_character is not None
    assert saved_character.definition.hair_style == "curly"
    assert saved_character.definition.clothing_style == "coat"
    assert character["id"] == "fox"
    assert character["hair_style"] == "curly"
    assert saved_template is not None
    assert saved_template.definition.scene.background_color == "#123456"
    assert composition["background_color"] == "#123456"
    assert composition["ground_color"] == "#654321"
    assert result["asset_resolution"] == [
        {
            "kind": "character",
            "asset_id": "character:fox",
            "name": "Fox",
            "version": 1,
            "reused": False,
        },
        {
            "kind": "scene",
            "asset_id": "scene:opening",
            "name": "The Lantern Forest",
            "version": 1,
            "reused": False,
        },
    ]



def test_world_builder_specialist_creates_valid_canonical_world(tmp_path):
    provider = FakeDirectorProvider()
    registry = create_core_specialist_registry(
        provider, database_path=tmp_path / "world.sqlite3"
    )
    story = registry.get("story.generate")
    world_builder = registry.get("world.build")
    assert story is not None
    assert world_builder is not None

    story.handler(
        story.input_model.model_validate({
            "prompt": "A fox follows lanterns through a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    result = world_builder.handler(
        world_builder.input_model.model_validate({"story_id": "lantern-fox"})
    )

    world = WorldDefinition.model_validate(result["world_definition"])
    assert result["scene_count"] == 1
    assert result["interactable_count"] == 0
    assert world.id == "lantern-fox"
    assert world.scenes[0].scene_id == "opening"
    assert world.scenes[0].environment_description
    stored_world = WorldDefinitionStore(tmp_path / "world.sqlite3").get("lantern-fox")
    assert stored_world["version"] == 1
    assert stored_world["world_definition"] == result["world_definition"]



def test_world_object_placements_position_resolved_story_props(tmp_path):
    database = tmp_path / "world-placement.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    story = registry.get("story.generate")
    compose = registry.get("scene.compose")
    assert story is not None
    assert compose is not None
    story.handler(
        story.input_model.model_validate({
            "prompt": "A fox finds a lantern in a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    world = WorldDefinition(
        id="lantern-fox",
        name="The Lantern Fox",
        characters=[CharacterDefinition(id="fox", name="Fox")],
        regions=[{
            "id": "winterwood",
            "name": "Winterwood",
            "location_ids": ["forest"],
        }],
        locations=[{
            "id": "forest",
            "name": "Winter Forest",
            "region_id": "winterwood",
        }],
        interactables=[{
            "id": "lantern",
            "name": "Lantern",
            "kind": "custom",
            "location_id": "forest",
        }],
        scenes=[{
            "scene_id": "opening",
            "location_id": "forest",
            "required_interactable_ids": ["lantern"],
        }],
        object_placements=[{
            "id": "lantern-at-stall",
            "interactable_id": "lantern",
            "scene_id": "opening",
            "x": 472,
            "y": 518,
            "z_index": 11,
            "purpose": "Within reach of the fox.",
        }],
    )
    lantern = PropDefinition(
        id="generated-lantern-asset",
        name="Lantern",
        width=44,
        height=64,
        color="#E8B84A",
        material="metal",
    )

    import pytest

    with pytest.raises(ValueError, match="has no resolved prop asset"):
        compose.handler(
            compose.input_model.model_validate({
                "story_id": "lantern-fox",
                "world_definition": world.model_dump(mode="json"),
            })
        )

    resolved_assets = [{
        "kind": "prop",
        "asset_id": "prop:generated-lantern-asset",
        "name": "Lantern",
        "version": 1,
        "reused": False,
        "payload": lantern.model_dump(mode="json"),
        "scene_id": "opening",
    }]
    compose.handler(
        compose.input_model.model_validate({
            "story_id": "lantern-fox",
            "resolved_assets": resolved_assets,
        })
    )
    result = compose.handler(
        compose.input_model.model_validate({
            "story_id": "lantern-fox",
            "world_definition": world.model_dump(mode="json"),
            "resolved_assets": resolved_assets,
        })
    )
    saved = SceneCompositionStore(database).get("lantern-fox")
    placed = saved["scene_requests"]["opening"]["loose_props"][0]

    assert result["scene_ids"] == ["opening"]
    assert placed["position"] == {"x": 472.0, "y": 518.0}
    assert placed["z_index"] == 11




def test_world_placement_requires_a_resolved_prop_even_when_not_marked_required(tmp_path):
    import pytest

    database = tmp_path / "world-placement-missing-prop.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    story = registry.get("story.generate")
    compose = registry.get("scene.compose")
    assert story is not None
    assert compose is not None
    story.handler(
        story.input_model.model_validate({
            "prompt": "A fox passes a lantern in a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    world = WorldDefinition(
        id="lantern-fox",
        name="The Lantern Fox",
        characters=[CharacterDefinition(id="fox", name="Fox")],
        regions=[{
            "id": "winterwood",
            "name": "Winterwood",
            "location_ids": ["forest"],
        }],
        locations=[{
            "id": "forest",
            "name": "Winter Forest",
            "region_id": "winterwood",
        }],
        interactables=[{
            "id": "lantern",
            "name": "Lantern",
            "kind": "custom",
            "location_id": "forest",
        }],
        scenes=[{
            "scene_id": "opening",
            "location_id": "forest",
        }],
        object_placements=[{
            "id": "lantern-at-path",
            "interactable_id": "lantern",
            "scene_id": "opening",
            "x": 472,
            "y": 518,
            "z_index": 11,
            "purpose": "Visible beside the path.",
        }],
    )

    with pytest.raises(ValueError, match="has no resolved prop asset"):
        compose.handler(
            compose.input_model.model_validate({
                "story_id": "lantern-fox",
                "world_definition": world.model_dump(mode="json"),
            })
        )


def test_prop_asset_resolution_reuses_world_interactable_id(tmp_path):
    database = tmp_path / "world-asset-id.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    story = registry.get("story.generate")
    asset = registry.get("asset.resolve")
    assert story is not None
    assert asset is not None
    story.handler(
        story.input_model.model_validate({
            "prompt": "A fox finds a lantern in a winter forest.",
            "story_id": "lantern-fox",
        })
    )
    world = WorldDefinition(
        id="lantern-fox",
        name="The Lantern Fox",
        characters=[CharacterDefinition(id="fox", name="Fox")],
        regions=[{
            "id": "winterwood",
            "name": "Winterwood",
            "location_ids": ["forest"],
        }],
        locations=[{
            "id": "forest",
            "name": "Winter Forest",
            "region_id": "winterwood",
        }],
        interactables=[{
            "id": "lantern",
            "name": "Lantern",
            "kind": "custom",
            "location_id": "forest",
        }],
        scenes=[{
            "scene_id": "opening",
            "location_id": "forest",
        }],
    )

    result = asset.handler(
        asset.input_model.model_validate({
            "kind": "prop",
            "policy": "generate_new",
            "name": "Lantern",
            "stable_id": "planner-generated-id",
            "scene_id": "opening",
            "world_definition": world.model_dump(mode="json"),
        })
    )

    assert result["asset_id"] == "prop:lantern"
    assert result["payload"]["id"] == "lantern"


def test_prop_interaction_revision_replaces_only_target_timeline(tmp_path):
    from storyrig.animation.prop_interactions import (
        PropInteractionEvent,
        PropInteractionTimeline,
    )
    from storyrig.render.scene_svg import ScenePreviewProp

    database = tmp_path / "director.sqlite3"
    registry = create_core_specialist_registry(
        FakeDirectorProvider(), database_path=database
    )
    story = registry.get("story.generate")
    compose = registry.get("scene.compose")
    interaction = registry.get("revision.prop.interaction.apply")
    assert story is not None and compose is not None and interaction is not None

    story.handler(story.input_model.model_validate({
        "prompt": "A fox follows lanterns through a winter forest.",
        "story_id": "lantern-fox",
    }))
    compose.handler(compose.input_model.model_validate({"story_id": "lantern-fox"}))
    store = SceneCompositionStore(database)
    saved = store.get("lantern-fox")
    scene = ScenePreviewRequest.model_validate(saved["scene_requests"]["opening"])
    scene = scene.model_copy(update={
        "loose_props": [
            *scene.loose_props,
            ScenePreviewProp(
                definition=PropDefinition(
                    id="lantern-prop", name="Lantern", width=30, height=48
                )
            ),
        ]
    })
    requests = dict(saved["scene_requests"])
    requests["opening"] = scene.model_dump(mode="json")
    saved = store.save(
        "lantern-fox", requests, expected_version=saved["version"], actor="test"
    )

    timeline = PropInteractionTimeline(
        id="lantern-handoff",
        prop_id="lantern-prop",
        duration_seconds=8,
        events=[
            PropInteractionEvent(
                id="pickup-lantern", time_seconds=1, action="pickup",
                actor_id="fox", socket_id="right_hand",
            )
        ],
    )
    result = interaction.handler(interaction.input_model.model_validate({
        "story_id": "lantern-fox",
        "expected_project_version": 1,
        "expected_scene_composition_version": saved["version"],
        "edits": [{
            "scene_id": "opening",
            "prop_id": "lantern-prop",
            "timeline": timeline.model_dump(mode="json"),
        }],
    }))

    persisted = ScenePreviewRequest.model_validate(
        store.get("lantern-fox")["scene_requests"]["opening"]
    )
    assert result["updated_interactions"] == ["opening:lantern-prop"]
    assert persisted.prop_interactions == [timeline]
    assert [prop.definition.id for prop in persisted.loose_props] == ["lantern-prop"]
