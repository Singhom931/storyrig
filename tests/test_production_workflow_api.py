from __future__ import annotations

import io
import time
import wave

from fastapi.testclient import TestClient
from PIL import Image

from storyrig.api.app import app
from storyrig.core.assets import AssetLicense, AssetProvenance, import_image_asset
from storyrig.core.dialogue import DialogueCue, DialogueSpeaker, DialogueTrack
from storyrig.core.director import (
    DirectorDialogueLine,
    DirectorSceneDraft,
    StoryBrief,
    StoryDraft,
)
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.visual_asset_selection import select_scene_background_asset
from storyrig.render.scene_svg import AudioTrack


def _create_pending_project(
    database, *, with_dialogue=False, scene_duration_seconds=6,
    story_id="workflow-forest",
):
    brief = StoryBrief(
        story_id=story_id,
        title="The Forest Gate",
        premise="Two travelers cross a forest and discover an ancient stone gate.",
        genre="fantasy",
        tone="hopeful",
        target_duration_seconds=max(5, scene_duration_seconds * 2),
        desired_scene_count=2,
        cast_ids=["hero", "guide"],
        location_ids=["forest", "castle"],
    )
    draft = StoryDraft(
        story_id=story_id,
        title="The Forest Gate",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Forest path",
                summary="The travelers enter a quiet forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=scene_duration_seconds,
                character_ids=["hero", "guide"],
                location_id="forest",
                dialogue=(
                    [
                        DirectorDialogueLine(
                            speaker_id="hero",
                            text="The old gate is finally here.",
                            start_seconds=0.5,
                            end_seconds=5.5,
                        )
                    ]
                    if with_dialogue
                    else []
                ),
            ),
            DirectorSceneDraft(
                scene_id="arrival",
                title="Castle gate",
                summary="The travelers reach an ancient stone gate.",
                dramatic_purpose="Reveal the destination.",
                duration_seconds=scene_duration_seconds,
                character_ids=["hero"],
                location_id="castle",
            ),
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")


def test_generated_dialogue_assigns_distinct_stable_kokoro_voices():
    from storyrig.api.production_workflows import _assign_dialogue_voice_ids

    assigned = _assign_dialogue_voice_ids(
        ["villain", "hero", "guide"],
        default_voice="am_santa",
        available_voice_ids=["af_sarah", "am_santa", "bf_emma", "ef_dora"],
    )
    assert assigned == {
        "guide": "am_santa",
        "hero": "af_sarah",
        "villain": "bf_emma",
    }


def test_dialogue_default_voice_resolves_legacy_language_to_installed_kokoro_id(monkeypatch):
    from storyrig.api.production_workflows import _resolve_dialogue_default_voice

    monkeypatch.delenv("STORYRIG_TTS_VOICE", raising=False)
    assert _resolve_dialogue_default_voice(["af_alloy", "af_heart", "am_adam"]) == "af_heart"
    monkeypatch.setenv("STORYRIG_TTS_VOICE", "en")
    assert _resolve_dialogue_default_voice(["af_alloy", "af_heart", "am_adam"]) == "af_heart"
    monkeypatch.setenv("STORYRIG_TTS_VOICE", "am_adam")
    assert _resolve_dialogue_default_voice(["af_heart", "am_adam"]) == "am_adam"


def test_production_workflow_prepares_scenes_and_waits_for_approval(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]

        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            assert current.status_code == 200
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    assert payload["progress"] == 8 / 10
    assert payload["stages"][0]["status"] == "completed"
    assert payload["stages"][1]["status"] == "completed"
    assert payload["stages"][2]["status"] == "completed"
    assert payload["stages"][2]["selected_count"] == 0
    requirements = payload["stages"][2]["asset_requirements"]
    assert requirements["opening"]["biome"] == "forest"
    assert requirements["arrival"]["biome"] == "urban"
    visual_briefs = payload["stages"][2]["visual_briefs"]
    assert visual_briefs["opening"]["visual_style"] == "2d_geometric_side_view"
    assert "character:" in visual_briefs["opening"]["continuity_anchors"][2]
    assert payload["stages"][3]["status"] == "completed"
    assert payload["stages"][3]["mood"] == "major"
    assert payload["stages"][4]["status"] == "completed"
    assert len(payload["stages"][4]["scenes"]) == 2
    assert all(
        1 <= len(scene["ambience_layers"]) <= 3
        for scene in payload["stages"][4]["scenes"]
    )
    assert payload["stages"][5]["status"] == "skipped"
    assert payload["stages"][6]["status"] == "skipped"
    assert payload["stages"][7]["status"] == "completed"
    assert payload["stages"][8]["status"] == "waiting"
    assert payload["stages"][9]["status"] == "blocked"
    assert payload["render_job_id"] is None

    from storyrig.api.routes import _production_audio_mix_store

    mix = _production_audio_mix_store().get("workflow-forest")
    assert len(mix["tracks"]) == 3
    assert mix["tracks"][0]["role"] == "music"
    assert sum(track["role"] == "effects" for track in mix["tracks"]) == 2
    assert mix["tracks"][0]["file"] == "soundtracks/workflow-forest-procedural.wav"
    assert mix["tracks"][0]["ducking"]["ratio"] == 8
    soundtrack_path = tmp_path / "audio" / mix["tracks"][0]["file"]
    with wave.open(str(soundtrack_path), "rb") as soundtrack:
        assert soundtrack.getnchannels() == 2
        assert soundtrack.getframerate() == 22_050
        assert soundtrack.getnframes() == 12 * 22_050


def _make_wav(duration_seconds=1.25):
    output = io.BytesIO()
    with wave.open(output, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(16000)
        audio.writeframes(b"\x00\x00" * int(16000 * duration_seconds))
    return output.getvalue()


class _FakeSpeechProvider:
    def synthesize(self, request):
        assert request.voice_id == "en"
        assert request.text == "The old gate is finally here."
        return _make_wav()


def test_production_workflow_authors_and_synthesizes_draft_dialogue(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: _FakeSpeechProvider(),
    )
    _create_pending_project(database, with_dialogue=True)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    assert payload["stages"][5]["status"] == "completed"
    assert payload["stages"][5]["cue_count"] == 1
    assert payload["stages"][6]["status"] == "completed"
    assert payload["stages"][6]["synthesized_count"] == 1
    assert payload["stages"][7]["status"] == "completed"

    from storyrig.api.routes import _dialogue_store

    saved = _dialogue_store().get("workflow-forest")
    cue = saved["track"]["cues"][0]
    assert cue["text"] == "The old gate is finally here."
    speaker_voices = {
        speaker["id"]: speaker["voice_id"]
        for speaker in saved["track"]["speakers"]
    }
    assert cue["voice_id"] == speaker_voices[cue["speaker_id"]]
    assert cue["audio_file"].startswith("dialogue/")
    assert (audio_root / cue["audio_file"]).is_file()
    # Resolving the speaker preset during synthesis persists one additional revision.
    assert saved["version"] == 4



def test_production_workflow_preserves_existing_manual_dialogue_and_audio(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    _create_pending_project(database)

    audio_file = audio_root / "dialogue" / "manual.wav"
    audio_file.parent.mkdir(parents=True)
    audio_file.write_bytes(_make_wav())
    manual_track = DialogueTrack(
        id="editor-dialogue",
        duration_seconds=12,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="en")],
        cues=[
            DialogueCue(
                id="manual-line",
                speaker_id="hero",
                text="Keep this exact line.",
                start_seconds=1,
                end_seconds=5,
                voice_id="en",
                audio_file="dialogue/manual.wav",
            )
        ],
    )
    music_file = audio_root / "music" / "manual.wav"
    music_file.parent.mkdir(parents=True)
    music_file.write_bytes(_make_wav())
    from storyrig.api.routes import _dialogue_store, _production_audio_mix_store

    saved_music_before = _production_audio_mix_store().save(
        "workflow-forest",
        [AudioTrack(file="music/manual.wav", role="music", volume=0.2)],
        expected_version=0,
        actor="human-editor",
    )
    saved_before = _dialogue_store().save(
        "workflow-forest",
        manual_track,
        expected_version=0,
        actor="human-editor",
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    assert payload["stages"][3]["status"] == "skipped"
    assert payload["stages"][3]["preserved_tracks"] == ["music/manual.wav"]
    assert payload["stages"][4]["status"] == "completed"
    assert payload["stages"][5]["status"] == "skipped"
    assert "manually authored" in payload["stages"][5]["detail"]
    assert payload["stages"][6]["status"] == "skipped"
    assert payload["stages"][7]["status"] == "completed"
    saved_after = _dialogue_store().get("workflow-forest")
    saved_music_after = _production_audio_mix_store().get("workflow-forest")
    assert saved_music_after["tracks"][0] == saved_music_before["tracks"][0]
    assert sum(track["role"] == "effects" for track in saved_music_after["tracks"]) == 2
    assert (audio_root / "music" / "manual.wav").is_file()
    assert saved_after["version"] == saved_before["version"]
    assert saved_after["track"] == saved_before["track"]
    assert (audio_root / "dialogue" / "manual.wav").is_file()


def test_scene_background_selection_prefers_relevant_landscape_asset(tmp_path):
    image_path = tmp_path / "forest.png"
    Image.new("RGB", (640, 360), "green").save(image_path)
    asset = import_image_asset(
        image_path,
        tmp_path / "assets",
        asset_id="forest-background",
        name="Forest canopy background",
        tags=["landscape", "forest", "background"],
        provenance=AssetProvenance(source_kind="user_upload"),
        license=AssetLicense(license_name="User supplied"),
    )
    scene = DirectorSceneDraft(
        scene_id="forest-entry",
        title="Forest path",
        summary="The travelers enter a quiet woodland beneath tall trees.",
        dramatic_purpose="Introduce the journey.",
        duration_seconds=8,
        character_ids=["hero"],
        location_id="forest",
    )
    selected = select_scene_background_asset(scene, [asset])
    assert selected is not None
    assert selected.id == "forest-background"


def test_scene_background_selection_rejects_weak_or_portrait_matches(tmp_path):
    image_path = tmp_path / "portrait.png"
    Image.new("RGB", (240, 400), "blue").save(image_path)
    asset = import_image_asset(
        image_path,
        tmp_path / "assets",
        asset_id="hero-portrait",
        name="Hero portrait",
        tags=["character", "portrait"],
        provenance=AssetProvenance(source_kind="user_upload"),
        license=AssetLicense(license_name="User supplied"),
    )
    scene = DirectorSceneDraft(
        scene_id="forest-entry",
        title="Forest path",
        summary="The travelers enter a quiet woodland.",
        dramatic_purpose="Introduce the journey.",
        duration_seconds=8,
        character_ids=["hero"],
        location_id="forest",
    )
    assert select_scene_background_asset(scene, [asset]) is None


def test_production_workflow_applies_matching_asset_to_generated_scenes(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    image_path = tmp_path / "forest.png"
    Image.new("RGB", (640, 360), "green").save(image_path)
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)
    import_image_asset(
        image_path,
        asset_root,
        asset_id="forest-background",
        name="Forest canopy background",
        tags=["landscape", "forest", "background"],
        provenance=AssetProvenance(source_kind="user_upload"),
        license=AssetLicense(license_name="User supplied"),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    stage = next(item for item in payload["stages"] if item["id"] == "select_visual_assets")
    assert stage["selected_assets"] == {"opening": "forest-background"}
    from storyrig.api.routes import _scene_composition_store
    saved = _scene_composition_store().get("workflow-forest")
    opening = saved["scene_requests"]["opening"]
    image_shapes = [
        shape
        for layer in opening["environment_layers"]
        for shape in layer["shapes"]
        if shape["kind"] == "image"
    ]
    assert image_shapes[0]["asset_id"] == "forest-background"



def test_production_workflow_generates_only_opted_in_bounded_scene_backgrounds(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    asset_root = tmp_path / "assets"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(asset_root))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)
    generated = io.BytesIO()
    Image.new("RGB", (64, 36), "forestgreen").save(generated, format="PNG")
    calls = []

    class FakeImageProvider:
        def generate(self, prompt):
            calls.append(prompt)
            assert "2D geometric side-view" in prompt
            return generated.getvalue()

    monkeypatch.setattr(
        "storyrig.api.production_workflows.create_image_provider_from_env",
        lambda: FakeImageProvider(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows",
            json={
                "generate_missing_backgrounds": True,
                "max_generated_images": 1,
            },
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    stage = next(item for item in payload["stages"] if item["id"] == "select_visual_assets")
    assert stage["generated_count"] == 1
    assert len(stage["generated_assets"]) == 1
    assert stage["generation_budget"] == 1
    assert len(calls) == 1
    from storyrig.api.routes import _scene_composition_store

    compositions = _scene_composition_store().get("workflow-forest")["scene_requests"]
    image_scene_ids = [
        scene_id
        for scene_id, composition in compositions.items()
        if any(
            shape["kind"] == "image"
            for layer in composition["environment_layers"]
            for shape in layer["shapes"]
        )
    ]
    assert len(image_scene_ids) == 1
    asset_id = stage["generated_assets"][image_scene_ids[0]]
    assert (asset_root / asset_id / "original.png").is_file()



def test_production_workflow_generation_budget_caps_failed_provider_attempts(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)
    calls = []

    class FailingImageProvider:
        def generate(self, prompt):
            calls.append(prompt)
            raise RuntimeError("provider temporarily unavailable")

    monkeypatch.setattr(
        "storyrig.api.production_workflows.create_image_provider_from_env",
        lambda: FailingImageProvider(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows",
            json={
                "generate_missing_backgrounds": True,
                "max_generated_images": 1,
            },
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

    payload = current.json()
    assert payload["status"] == "awaiting_approval", payload
    stage = next(item for item in payload["stages"] if item["id"] == "select_visual_assets")
    assert stage["generation_budget"] == 1
    assert stage["generation_attempts"] == 1
    assert stage["generated_count"] == 0
    assert stage["generation_failures"] == {
        "opening": "provider temporarily unavailable"
    }
    assert len(calls) == 1



def test_production_workflow_can_opt_in_to_fill_only_missing_scene_dialogue(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    _create_pending_project(database, with_dialogue=True)
    provider_calls = []

    class FakeDirectorProvider:
        def generate(self, brief, *, output_schema):
            from storyrig.core.director import DirectorDialogueLine, StoryDraft

            provider_calls.append(brief.story_id)
            stored = DirectorDraftStore(database).get(brief.story_id)
            original = StoryDraft.model_validate(stored.draft)
            generated_scenes = [
                scene.model_copy(
                    update={
                        "dialogue": [
                            DirectorDialogueLine(
                                speaker_id=scene.character_ids[0],
                                text=f"AI line for {scene.scene_id}.",
                                start_seconds=0.5,
                                end_seconds=5.5,
                            )
                        ]
                    }
                )
                for scene in original.scenes
            ]
            return original.model_copy(update={"scenes": generated_scenes}).model_dump(
                mode="json"
            )

    class FakeSpeechProvider:
        def synthesize(self, request):
            return _make_wav()

    monkeypatch.setattr(
        "storyrig.api.production_workflows.create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: FakeSpeechProvider(),
    )

    from storyrig.api.production_workflows import (
        ProductionWorkflowRequest,
        _execute_prepare,
        read_production_workflow,
        submit_production_workflow,
    )

    # Run the worker synchronously here: the module-level executor is shared
    # across TestClient lifespans and can race with per-test database overrides.
    monkeypatch.setattr(
        "storyrig.api.production_workflows._schedule_prepare",
        lambda workflow_id: True,
    )
    submitted = submit_production_workflow(
        "workflow-forest",
        ProductionWorkflowRequest(generate_missing_dialogue=True),
    )
    workflow_id = submitted["id"]
    _execute_prepare(workflow_id)
    payload = read_production_workflow("workflow-forest", workflow_id)
    assert payload["status"] == "awaiting_approval", payload
    author_stage = next(
        item for item in payload["stages"] if item["id"] == "author_dialogue"
    )
    assert author_stage["status"] == "completed", author_stage
    assert author_stage["ai_generated_scene_ids"] == ["arrival"]
    assert author_stage["ai_generated_cue_count"] == 1
    assert len(provider_calls) == 1

    from storyrig.api.routes import _dialogue_store

    saved = _dialogue_store().get("workflow-forest")
    cues = saved["track"]["cues"]
    assert [cue["text"] for cue in cues] == [
        "The old gate is finally here.",
        "AI line for arrival.",
    ]
    assert cues[1]["start_seconds"] == 6.5
    assert cues[1]["end_seconds"] == 7.75
    # AI enrichment is saved as editable dialogue; the pending story draft is untouched.
    original = DirectorDraftStore(database).get("workflow-forest")
    assert original.draft["scenes"][1]["dialogue"] == []



def test_ai_dialogue_enrichment_revalidates_lines_against_original_scene(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database, with_dialogue=True)

    class InvalidTimingDirectorProvider:
        def generate(self, brief, *, output_schema):
            from storyrig.core.director import DirectorDialogueLine, StoryDraft

            original = StoryDraft.model_validate(
                DirectorDraftStore(database).get(brief.story_id).draft
            )
            generated_scenes = [
                scene.model_copy(
                    update={
                        "duration_seconds": 12,
                        "dialogue": [
                            DirectorDialogueLine(
                                speaker_id=scene.character_ids[0],
                                text="This line exceeds the original scene.",
                                start_seconds=7,
                                end_seconds=8,
                            )
                        ],
                    }
                )
                for scene in original.scenes
            ]
            return original.model_copy(update={"scenes": generated_scenes}).model_dump(
                mode="json"
            )

    class FakeSpeechProvider:
        def synthesize(self, request):
            return _make_wav()

    monkeypatch.setattr(
        "storyrig.api.production_workflows.create_director_provider_from_env",
        lambda: InvalidTimingDirectorProvider(),
    )
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: FakeSpeechProvider(),
    )

    from storyrig.api.production_workflows import (
        ProductionWorkflowRequest,
        _execute_prepare,
        read_production_workflow,
        submit_production_workflow,
    )

    # Keep this provider-contract test synchronous: TestClient startup recovery
    # shares a module-level executor with other tests and can race DB overrides.
    monkeypatch.setattr(
        "storyrig.api.production_workflows._schedule_prepare",
        lambda workflow_id: True,
    )
    submitted = submit_production_workflow(
        "workflow-forest",
        ProductionWorkflowRequest(generate_missing_dialogue=True),
    )
    workflow_id = submitted["id"]
    _execute_prepare(workflow_id)
    payload = read_production_workflow("workflow-forest", workflow_id)
    assert payload["status"] == "awaiting_approval", payload
    author_stage = next(
        item for item in payload["stages"] if item["id"] == "author_dialogue"
    )
    assert author_stage["ai_generated_scene_ids"] == []
    assert "exceeds its scene duration" in author_stage["generation_error"]
    from storyrig.api.routes import _dialogue_store

    cues = _dialogue_store().get("workflow-forest")["track"]["cues"]
    assert [cue["text"] for cue in cues] == ["The old gate is finally here."]


def test_production_workflow_exposes_server_sent_event_status_stream(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)

    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert submitted.status_code == 202
        workflow_id = submitted.json()["id"]
        response = client.get(
            f"/api/v1/director/projects/workflow-forest/production-workflows/"
            f"{workflow_id}/events?max_seconds=10"
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-cache"
    event_payloads = [
        line.removeprefix("data: ")
        for line in response.text.splitlines()
        if line.startswith("data: ")
    ]
    assert event_payloads
    snapshots = [__import__("json").loads(item) for item in event_payloads]
    assert snapshots[0]["id"] == workflow_id
    assert snapshots[-1]["status"] == "awaiting_approval"
    assert snapshots[-1]["completed_stages"] == 8


def test_production_workflow_event_stream_hides_other_story_workflows(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    from storyrig.core.production_workflows import ProductionWorkflowStore

    workflow = ProductionWorkflowStore(
        tmp_path / "workflows.sqlite3"
    ).create("workflow-forest")

    with TestClient(app) as client:
        response = client.get(
            f"/api/v1/director/projects/not-the-same-story/production-workflows/"
            f"{workflow.id}/events?max_seconds=1"
        )

    assert response.status_code == 404


def test_failed_production_workflow_retry_resets_preparation_and_keeps_render_blocked(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    workflow_database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(workflow_database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    _create_pending_project(database)

    from storyrig.core.production_workflows import ProductionWorkflowStore

    store = ProductionWorkflowStore(workflow_database)
    failed = store.create(
        "workflow-forest",
        generate_missing_dialogue=True,
        max_generated_images=2,
    )
    store.update(
        failed.id,
        status="failed",
        error="Speech provider unavailable.",
        stage_updates={
            "synthesize_dialogue": {
                "status": "failed",
                "error": "Speech provider unavailable.",
            }
        },
    )
    monkeypatch.setattr(
        "storyrig.api.production_workflows._schedule_prepare",
        lambda workflow_id: True,
    )

    # Exercise the retry route directly: TestClient startup recovery shares the
    # module-level background executor with other tests, which can race with
    # per-test database environment overrides on slower Python runtimes.
    from storyrig.api.production_workflows import retry_production_workflow

    assert store.get(failed.id).status == "failed"
    payload = retry_production_workflow("workflow-forest", failed.id)
    assert payload["status"] == "queued"
    assert payload["error"] is None
    stages = {stage["id"]: stage for stage in payload["stages"]}
    assert all(
        stage["status"] == "queued"
        for stage_id, stage in stages.items()
        if stage_id != "render_mp4"
    )
    assert stages["render_mp4"]["status"] == "blocked"
    assert stages["synthesize_dialogue"].get("error") is None
    assert stages["author_dialogue"]["generate_missing_dialogue"] is True
    assert stages["select_visual_assets"]["max_generated_images"] == 2


def test_production_workflow_enriches_silent_scenes_without_overwriting_existing_track(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv(
        "STORYRIG_PRODUCTION_WORKFLOW_DB", str(tmp_path / "workflows.sqlite3")
    )
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    _create_pending_project(database, story_id="workflow-enrichment-isolated")

    manual_audio = audio_root / "dialogue" / "manual.wav"
    manual_audio.parent.mkdir(parents=True)
    manual_audio.write_bytes(_make_wav())
    manual_track = DialogueTrack(
        id="editor-dialogue",
        duration_seconds=12,
        speakers=[DialogueSpeaker(id="hero", name="Hero", voice_id="manual-voice")],
        cues=[
            DialogueCue(
                id="manual-line",
                speaker_id="hero",
                text="Keep this exact line.",
                start_seconds=1,
                end_seconds=5,
                voice_id="en",
                audio_file="dialogue/manual.wav",
            )
        ],
    )
    from storyrig.api.routes import _dialogue_store

    before = _dialogue_store().save(
        "workflow-enrichment-isolated",
        manual_track,
        expected_version=0,
        actor="human-editor",
    )
    provider_calls = []

    class FakeDirectorProvider:
        def generate(self, brief, *, output_schema):
            from storyrig.core.director import DirectorDialogueLine, StoryDraft

            provider_calls.append(brief.story_id)
            original = StoryDraft.model_validate(
                DirectorDraftStore(database).get(brief.story_id).draft
            )
            generated_scenes = [
                scene.model_copy(
                    update={
                        "dialogue": [
                            DirectorDialogueLine(
                                speaker_id=scene.character_ids[0],
                                text=f"AI line for {scene.scene_id}.",
                                start_seconds=0.5,
                                end_seconds=2.5,
                            )
                        ]
                    }
                )
                for scene in original.scenes
            ]
            return original.model_copy(update={"scenes": generated_scenes}).model_dump(
                mode="json"
            )

    class FakeSpeechProvider:
        def synthesize(self, request):
            assert request.voice_id == "manual-voice"
            return _make_wav()

    monkeypatch.setattr(
        "storyrig.api.production_workflows.create_director_provider_from_env",
        lambda: FakeDirectorProvider(),
    )
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: FakeSpeechProvider(),
    )

    from storyrig.api.production_workflows import (
        ProductionWorkflowRequest,
        _execute_prepare,
        read_production_workflow,
        submit_production_workflow,
    )

    # Keep this provider-contract test synchronous: TestClient startup recovery
    # shares a module-level executor with other tests and can race DB overrides.
    monkeypatch.setattr(
        "storyrig.api.production_workflows._schedule_prepare",
        lambda workflow_id: True,
    )
    submitted = submit_production_workflow(
        "workflow-enrichment-isolated",
        ProductionWorkflowRequest(generate_missing_dialogue=True),
    )
    workflow_id = submitted["id"]
    _execute_prepare(workflow_id)
    payload = read_production_workflow("workflow-enrichment-isolated", workflow_id)
    assert payload["status"] == "awaiting_approval", payload
    author_stage = next(
        item for item in payload["stages"] if item["id"] == "author_dialogue"
    )
    assert author_stage["status"] == "completed"
    assert author_stage["ai_generated_scene_ids"] == ["arrival"]
    assert author_stage["ai_generated_cue_count"] == 1
    assert len(provider_calls) == 1

    saved = _dialogue_store().get("workflow-enrichment-isolated")
    cues = saved["track"]["cues"]
    manual = next(cue for cue in cues if cue["id"] == "manual-line")
    generated = next(cue for cue in cues if cue["id"] != "manual-line")
    assert manual["text"] == "Keep this exact line."
    assert manual["audio_file"] == "dialogue/manual.wav"
    assert generated["text"] == "AI line for arrival."
    assert generated["start_seconds"] == 6.5
    assert generated["end_seconds"] == 7.75
    assert generated["audio_file"].startswith("dialogue/")
    assert (audio_root / manual["audio_file"]).is_file()
    assert (audio_root / generated["audio_file"]).is_file()
    assert saved["version"] == before["version"] + 3



def test_approval_hands_prepared_workflow_to_production_mp4_render(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    workflow_database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(workflow_database))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-key")
    _create_pending_project(database)

    submitted = []

    def fake_submit(submission):
        submitted.append(submission)
        return {"id": "render-job-assembly"}

    monkeypatch.setattr(
        "storyrig.api.render_jobs.submit_production_render_job", fake_submit
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert response.status_code == 202
        workflow_id = response.json()["id"]

        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

        assert current.json()["status"] == "awaiting_approval", current.json()
        assert submitted == []

        approval = client.post(
            "/api/v1/director/projects/workflow-forest/approve",
            headers={"X-StoryRig-Approval-Key": "test-key"},
            json={
                "expected_version": 1,
                "approved_by": "test-editor",
                "confirmation": True,
            },
        )
        assert approval.status_code == 200, approval.text

    from storyrig.core.production_workflows import ProductionWorkflowStore

    workflow = ProductionWorkflowStore(workflow_database).get(workflow_id)
    stages = {stage["id"]: stage for stage in workflow.stages}
    assert workflow.status == "rendering"
    assert workflow.render_job_id == "render-job-assembly"
    assert stages["approval_gate"]["status"] == "completed"
    assert stages["render_mp4"]["status"] == "running"
    assert len(submitted) == 1
    assert submitted[0].story_id == "workflow-forest"


def test_production_render_handoff_rejects_unapproved_project(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    workflow_database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(workflow_database))
    _create_pending_project(database)

    from storyrig.api.production_workflows import _start_render
    from storyrig.core.production_workflows import ProductionWorkflowStore

    workflow = ProductionWorkflowStore(workflow_database).create("workflow-forest")
    ProductionWorkflowStore(workflow_database).update(
        workflow.id, status="awaiting_approval"
    )
    submitted = []
    monkeypatch.setattr(
        "storyrig.api.render_jobs.submit_production_render_job",
        lambda request: submitted.append(request),
    )

    import pytest

    with pytest.raises(ValueError, match="persisted project approval"):
        _start_render(workflow.id)
    assert submitted == []


def test_approved_production_workflow_completes_and_downloads_assembled_mp4(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    workflow_database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(workflow_database))
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "render-jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "render-output"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-key")
    _create_pending_project(database)

    def fake_export(manifest, scene_requests, output_path, **kwargs):
        from pathlib import Path

        from storyrig.render.production import build_production_render_requests

        requests = build_production_render_requests(
            manifest, scene_requests, fps=kwargs["fps"]
        )
        total = sum(len(request.video_frame_times) + 1 for request in requests) + 1
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"assembled-production-mp4")
        kwargs["progress_callback"](total, total)
        return {
            "path": path,
            "sha256": "assembled-production-hash",
            "size_bytes": path.stat().st_size,
            "scene_count": len(requests),
            "frame_count": sum(len(request.video_frame_times) for request in requests),
        }

    monkeypatch.setattr(
        "storyrig.api.render_jobs.export_production_video", fake_export
    )

    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert submitted.status_code == 202
        workflow_id = submitted.json()["id"]

        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

        assert current.json()["status"] == "awaiting_approval", current.json()
        assert current.json()["stages"][-1]["status"] == "blocked"

        approval = client.post(
            "/api/v1/director/projects/workflow-forest/approve",
            headers={"X-StoryRig-Approval-Key": "test-key"},
            json={
                "expected_version": 1,
                "approved_by": "test-editor",
                "confirmation": True,
            },
        )
        assert approval.status_code == 200, approval.text

        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"completed", "failed"}:
                break
            time.sleep(0.05)

        workflow = current.json()
        assert workflow["status"] == "completed", workflow
        assert workflow["render_job_id"]
        assert workflow["download_url"] == (
            f"/api/v1/render-jobs/{workflow['render_job_id']}/download"
        )
        assert workflow["stages"][-1]["status"] == "completed"

        download = client.get(workflow["download_url"])
        assert download.status_code == 200
        assert download.headers["content-type"] == "video/mp4"
        assert download.headers["etag"] == '"assembled-production-hash"'
        assert download.content == b"assembled-production-mp4"



def test_real_approved_workflow_renders_and_downloads_multiscene_mp4(
    tmp_path, monkeypatch
):
    import json
    import shutil
    import subprocess

    import pytest

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        pytest.skip("FFmpeg and ffprobe are required for the real workflow integration test.")

    database = tmp_path / "director.sqlite3"
    workflow_database = tmp_path / "workflows.sqlite3"
    audio_root = tmp_path / "audio"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(workflow_database))
    monkeypatch.setenv("STORYRIG_RENDER_JOB_DB", str(tmp_path / "render-jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_RENDER_OUTPUT_ROOT", str(tmp_path / "render-output"))
    monkeypatch.setenv("STORYRIG_RENDER_CACHE_ROOT", str(tmp_path / "render-cache"))
    monkeypatch.setenv("STORYRIG_ASSET_ROOT", str(tmp_path / "assets"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "test-key")
    monkeypatch.setenv("STORYRIG_RENDER_RETENTION_SECONDS", "0")
    monkeypatch.setenv("STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS", "0")
    _create_pending_project(database, scene_duration_seconds=2)

    with TestClient(app) as client:
        submitted = client.post(
            "/api/v1/director/projects/workflow-forest/production-workflows"
        )
        assert submitted.status_code == 202, submitted.text
        workflow_id = submitted.json()["id"]

        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            assert current.status_code == 200
            if current.json()["status"] in {"awaiting_approval", "failed"}:
                break
            time.sleep(0.05)

        prepared = current.json()
        assert prepared["status"] == "awaiting_approval", prepared
        assert prepared["stages"][-1]["status"] == "blocked"

        approval = client.post(
            "/api/v1/director/projects/workflow-forest/approve",
            headers={"X-StoryRig-Approval-Key": "test-key"},
            json={
                "expected_version": 1,
                "approved_by": "test-editor",
                "confirmation": True,
            },
        )
        assert approval.status_code == 200, approval.text

        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            current = client.get(
                f"/api/v1/director/projects/workflow-forest/production-workflows/{workflow_id}"
            )
            if current.json()["status"] in {"completed", "failed"}:
                break
            time.sleep(0.1)

        completed = current.json()
        assert completed["status"] == "completed", completed
        assert completed["render_job_id"]
        assert completed["download_url"]

        download = client.get(completed["download_url"])
        assert download.status_code == 200
        assert download.headers["content-type"] == "video/mp4"
        video_path = tmp_path / "real-approved-production.mp4"
        video_path.write_bytes(download.content)

    probe = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,nb_frames",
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

    assert video_path.stat().st_size > 0
    assert len(video_streams) == 1
    assert video_streams[0]["codec_name"] == "h264"
    assert (video_streams[0]["width"], video_streams[0]["height"]) == (1280, 720)
    assert int(video_streams[0]["nb_frames"]) == 96
    assert len(audio_streams) == 1
    assert audio_streams[0]["codec_name"] == "aac"
    assert 3.9 <= float(metadata["format"]["duration"]) <= 4.1

    def background_pixel(timestamp):
        decoded = subprocess.run(
            [
                ffmpeg,
                "-v",
                "error",
                "-ss",
                str(timestamp),
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ],
            check=True,
            capture_output=True,
        ).stdout
        assert len(decoded) >= 3
        return decoded[:3]

    assert background_pixel(0.1) != background_pixel(2.1)



def test_completed_production_workflow_exposes_final_mp4_quality_report(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from storyrig.api.production_workflows import _refresh
    from storyrig.core.production_workflows import ProductionWorkflowStore

    database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(database))
    store = ProductionWorkflowStore(database)
    workflow = store.create("quality-report-story")
    workflow = store.update(
        workflow.id,
        status="rendering",
        render_job_id="render-job-quality",
    )
    report = {
        "black_segments": [
            {"start_seconds": 1.0, "end_seconds": 2.0, "duration_seconds": 1.0}
        ],
        "silence_segments": [],
        "peak_level_dbfs": -0.2,
        "clipping_detected": False,
        "warnings": ["Detected 1 sustained black video segment(s)."],
    }

    class FakeRenderStore:
        def get(self, job_id):
            assert job_id == "render-job-quality"
            return SimpleNamespace(
                status="completed",
                result={"quality": report},
                error=None,
            )

    monkeypatch.setattr(
        "storyrig.api.render_jobs._store", lambda: FakeRenderStore()
    )

    refreshed = _refresh(workflow)
    render_stage = next(
        stage for stage in refreshed.stages if stage["id"] == "render_mp4"
    )

    assert refreshed.status == "completed"
    assert render_stage["status"] == "completed"
    assert render_stage["quality_status"] == "warnings"
    assert render_stage["quality_report"] == report


def test_completed_legacy_render_without_quality_report_remains_supported(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from storyrig.api.production_workflows import _refresh
    from storyrig.core.production_workflows import ProductionWorkflowStore

    database = tmp_path / "workflows.sqlite3"
    monkeypatch.setenv("STORYRIG_PRODUCTION_WORKFLOW_DB", str(database))
    store = ProductionWorkflowStore(database)
    workflow = store.create("legacy-render-story")
    workflow = store.update(
        workflow.id,
        status="rendering",
        render_job_id="render-job-legacy",
    )

    class FakeRenderStore:
        def get(self, job_id):
            return SimpleNamespace(status="completed", result=None, error=None)

    monkeypatch.setattr(
        "storyrig.api.render_jobs._store", lambda: FakeRenderStore()
    )

    refreshed = _refresh(workflow)
    render_stage = next(
        stage for stage in refreshed.stages if stage["id"] == "render_mp4"
    )

    assert refreshed.status == "completed"
    assert render_stage["detail"] == "MP4 is ready."
    assert "quality_report" not in render_stage
