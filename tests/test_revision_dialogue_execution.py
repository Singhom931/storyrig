import io
import wave
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from storyrig.api import revisions as revisions_api
from storyrig.api.revisions import (
    DirectorRevisionPlan,
    RevisionApprovalRequest,
    execute_approved_project_revision,
)
from storyrig.core.dialogue import DialogueCue, DialogueSpeaker, DialogueTrack
from storyrig.core.dialogue_store import DialogueTrackStore
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_orchestrator import DirectorOrchestrator
from storyrig.core.director_store import DirectorDraftStore
from storyrig.core.production_specialists import create_core_specialist_registry
from storyrig.core.production_tasks import ProductionTaskGraphStore
from storyrig.core.revision_store import RevisionPlanStore
from storyrig.core.specialist_dispatcher import ProductionTaskDispatcher


class UnusedProvider:
    def generate_structured(self, **_kwargs):
        raise AssertionError("Dialogue revision execution must not call the LLM.")


class FakeSpeechProvider:
    def __init__(self):
        self.requests = []

    def synthesize(self, request):
        self.requests.append(request)
        output = io.BytesIO()
        with wave.open(output, "wb") as audio_file:
            audio_file.setnchannels(1)
            audio_file.setsampwidth(2)
            audio_file.setframerate(8000)
            audio_file.writeframes(bytes(2) * 4000)
        return output.getvalue()


def test_approved_dialogue_revision_updates_only_targeted_cue_and_invalidates_audio(
    tmp_path, monkeypatch
):
    database = tmp_path / "dialogue-revision.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    brief = StoryBrief(
        story_id="dialogue-project",
        title="The Lantern Path",
        premise="A courier follows lanterns through a winter forest.",
        genre="fantasy",
        tone="hopeful",
        cast_ids=["courier"],
        location_ids=["forest"],
    )
    draft = StoryDraft(
        story_id="dialogue-project",
        title="The Lantern Path",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="The forest entrance",
                summary="A courier enters a lantern-lit forest.",
                dramatic_purpose="Introduce the journey.",
                duration_seconds=8,
                character_ids=["courier"],
                location_id="forest",
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft)
    original_track = DialogueTrack(
        id="dialogue-project",
        duration_seconds=8,
        speakers=[DialogueSpeaker(id="courier", name="Courier", voice_id="voice-a")],
        cues=[
            DialogueCue(
                id="line_1",
                speaker_id="courier",
                text="The forest is quiet.",
                start_seconds=0.5,
                end_seconds=2.0,
                voice_id="voice-a",
                audio_file="dialogue/line_1.wav",
                audio_duration_seconds=1.2,
            ),
            DialogueCue(
                id="line_2",
                speaker_id="courier",
                text="I can see the lanterns.",
                start_seconds=3.0,
                end_seconds=5.0,
                voice_id="voice-a",
                audio_file="dialogue/line_2.wav",
                audio_duration_seconds=1.5,
            ),
        ],
    )
    dialogue_store = DialogueTrackStore(database)
    dialogue_store.save(
        "dialogue-project", original_track, expected_version=0, actor="test"
    )
    snapshot = revisions_api._project_snapshot("dialogue-project")
    versions = {
        "project": snapshot["project"]["version"],
        "scene_compositions": snapshot["scene_compositions"]["version"],
        "animation_timeline": snapshot["animation_timeline"]["version"],
        "dialogue_track": snapshot["dialogue_track"]["version"],
        "production_audio_mix": snapshot["production_audio_mix"]["version"],
        "world": snapshot["world"]["version"],
    }
    plan = DirectorRevisionPlan.model_validate(
        {
            "summary": "Rewrite the first line with more urgency.",
            "operations": [
                {
                    "id": "rewrite_line_1",
                    "kind": "dialogue.rewrite",
                    "target_ids": ["cue:line_1"],
                    "instruction": "Make the courier sound alert.",
                    "rationale": "The lanterns have just appeared.",
                    "dependencies": [],
                    "dialogue": {"text": "Wait—the lanterns are moving."},
                }
            ],
            "preserve": ["The second line, speaker, voice, timing, and all visuals"],
            "questions": [],
            "requires_clarification": False,
        }
    )
    plan_store = RevisionPlanStore(database)
    stored = plan_store.create(
        "dialogue-project",
        prompt="Make the first line more urgent.",
        project_version=versions["project"],
        context_versions=versions,
        plan=plan.model_dump(mode="json"),
    )
    plan_store.approve(
        "dialogue-project",
        stored["revision_id"],
        expected_project_version=versions["project"],
        context_versions=versions,
    )

    speech_provider = FakeSpeechProvider()
    specialists = create_core_specialist_registry(
        UnusedProvider(),
        database_path=database,
        speech_provider=speech_provider,
    )
    task_store = ProductionTaskGraphStore(database)
    dispatcher = ProductionTaskDispatcher(task_store, specialists)
    director = DirectorOrchestrator(
        planner=lambda _prompt: None,
        task_store=task_store,
        dispatcher=dispatcher,
    )
    monkeypatch.setattr(
        revisions_api,
        "create_production_runtime_from_env",
        lambda **_kwargs: SimpleNamespace(task_store=task_store, director=director),
    )

    response = execute_approved_project_revision(
        "dialogue-project",
        stored["revision_id"],
        RevisionApprovalRequest(
            expected_project_version=versions["project"],
            expected_context_versions=versions,
        ),
    )

    assert response["execution_status"] == "completed"
    assert response["applied"] is True
    assert [task["kind"] for task in response["tasks"]] == [
        "revision.dialogue.apply",
        "dialogue.synthesize",
    ]
    assert response["tasks"][1]["output"]["synthesized_cues"] == 1
    assert [request.text for request in speech_provider.requests] == [
        "Wait—the lanterns are moving."
    ]
    assert speech_provider.requests[0].voice_id == "voice-a"
    saved = dialogue_store.get("dialogue-project")
    updated = DialogueTrack.model_validate(saved["track"])
    first, second = updated.cues
    assert first.text == "Wait—the lanterns are moving."
    assert first.start_seconds == 0.5
    assert first.end_seconds == 2.0
    assert first.audio_file is not None
    assert first.audio_duration_seconds == 0.5
    assert first.voice_id == "voice-a"
    assert second == original_track.cues[1]
    assert updated.speakers == original_track.speakers
    assert saved["version"] == versions["dialogue_track"] + 2


def test_dialogue_revision_requires_structured_text():
    with pytest.raises(ValidationError, match="structured dialogue values"):
        DirectorRevisionPlan.model_validate(
            {
                "summary": "Rewrite a line.",
                "operations": [
                    {
                        "id": "rewrite",
                        "kind": "dialogue.rewrite",
                        "target_ids": ["cue:line_1"],
                        "instruction": "Make it urgent.",
                        "rationale": "Improve delivery.",
                        "dependencies": [],
                    }
                ],
                "preserve": ["All other cues"],
                "questions": [],
                "requires_clarification": False,
            }
        )
