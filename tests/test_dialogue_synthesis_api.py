from __future__ import annotations

import io
import wave

from fastapi.testclient import TestClient

from storyrig.api.app import app


def project_payload():
    return {
        "brief": {"story_id": "dialogue-synthesis-story",
                  "title": "The Dialogue Synthesis Story",
                  "premise": "A courier carries a fading lantern through a storm.",
                  "genre": "fantasy", "tone": "hopeful", "desired_scene_count": 1,
                  "cast_ids": ["courier"], "location_ids": ["village"]},
        "draft": {"story_id": "dialogue-synthesis-story",
                  "title": "The Dialogue Synthesis Story",
                  "scenes": [{"scene_id": "opening", "title": "Opening",
                              "summary": "A courier receives a lantern.",
                              "dramatic_purpose": "Introduce the mission.",
                              "duration_seconds": 20, "character_ids": ["courier"],
                              "location_id": "village"}]},
    }


def make_wav(duration_seconds: float = 1.0) -> bytes:
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(8000)
        wav.writeframes(b"\x00\x00" * int(8000 * duration_seconds))
    return output.getvalue()


class FakeSpeechProvider:
    def synthesize(self, request):
        assert request.voice_id == "en"
        assert request.text == "The lantern is fading."
        return make_wav(1.25)


def save_track(client, *, end_seconds=4, voice_id="en"):
    client.post("/api/v1/director/projects", json=project_payload())
    track = {"id": "main-dialogue", "duration_seconds": 20,
             "cues": [{"id": "line-1", "speaker_id": "courier",
                       "text": "The lantern is fading.", "start_seconds": 1,
                       "end_seconds": end_seconds, "voice_id": voice_id}]}
    return client.put(
        "/api/v1/director/projects/dialogue-synthesis-story/dialogue",
        json={"track": track, "expected_version": 0, "updated_by": "writer"},
    )


def test_dialogue_synthesis_saves_generated_audio_and_advances_revision(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env",
                        lambda: FakeSpeechProvider())
    with TestClient(app) as client:
        assert save_track(client).status_code == 200
        response = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/synthesize",
            json={"expected_version": 1, "synthesized_by": "voice-editor"},
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["version"] == 2
        assert payload["audio_duration_seconds"] == 1.25
        assert payload["track"]["cues"][0]["audio_file"].startswith("dialogue/")
        path = tmp_path / "audio" / payload["audio_file"]
        assert path.is_file() and path.read_bytes().startswith(b"RIFF")


def test_dialogue_synthesis_rejects_stale_versions_and_missing_voice(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env",
                        lambda: FakeSpeechProvider())
    with TestClient(app) as client:
        save_track(client, voice_id=None)
        stale = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/synthesize",
            json={"expected_version": 0, "synthesized_by": "editor"},
        )
        assert stale.status_code == 409
        missing_voice = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/synthesize",
            json={"expected_version": 1, "voice_id": "", "synthesized_by": "editor"},
        )
        assert missing_voice.status_code == 422


def test_dialogue_synthesis_accepts_audio_longer_than_cue_window(
    tmp_path, monkeypatch
):
    class LongSpeechProvider:
        def synthesize(self, request):
            return make_wav(4)

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: LongSpeechProvider(),
    )
    with TestClient(app) as client:
        save_track(client, end_seconds=2)
        response = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/synthesize",
            json={"expected_version": 1, "synthesized_by": "editor"},
        )
        assert response.status_code == 200, response.text
        payload = response.json()
        assert payload["audio_duration_seconds"] == 4
        cue = payload["track"]["cues"][0]
        assert cue["end_seconds"] == 2
        assert cue["audio_duration_seconds"] == 4
        assert (tmp_path / "audio" / payload["audio_file"]).is_file()



def test_dialogue_audio_preview_streams_only_saved_cue_audio(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env",
                        lambda: FakeSpeechProvider())
    with TestClient(app) as client:
        assert save_track(client).status_code == 200
        generated = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/synthesize",
            json={"expected_version": 1, "synthesized_by": "voice-editor"},
        )
        audio_url = "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/audio"
        preview = client.get(audio_url)
        assert generated.status_code == 200
        assert preview.status_code == 200
        assert preview.headers["content-type"] == "audio/wav"
        assert preview.headers["cache-control"] == "private, no-store"
        assert float(preview.headers["X-Audio-Duration"]) > 0
        assert preview.content.startswith(b"RIFF")


def test_dialogue_audio_preview_returns_not_found_without_audio(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    with TestClient(app) as client:
        save_track(client)
        response = client.get(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues/line-1/audio"
        )
    assert response.status_code == 404


def test_dialogue_voice_preview_streams_disposable_audio_without_saving(tmp_path, monkeypatch):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: FakeSpeechProvider(),
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/dialogue/voices/preview",
            json={
                "text": "The lantern is fading.",
                "voice_id": "en",
                "speaking_rate": 1.0,
            },
        )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.headers["cache-control"] == "private, no-store"
    assert float(response.headers["X-Audio-Duration"]) == 1.25
    assert response.content.startswith(b"RIFF")
    assert not (tmp_path / "director.sqlite3").exists()
    assert not (tmp_path / "audio").exists()


def test_dialogue_voice_catalog_api_returns_local_voices(monkeypatch):
    class VoiceProvider:
        provider_name = "piper"

        def list_voices(self):
            return [{"id": "en-us", "language": "en", "name": "English (America)",
                     "age_gender": "--/M", "priority": 5}]

        def runtime_info(self):
            return {
                "device": "gpu",
                "gpu_execution_enabled": True,
                "execution_providers": ["CUDAExecutionProvider", "CPUExecutionProvider"],
                "gpu_providers": ["CUDAExecutionProvider"],
            }

    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env",
                        lambda: VoiceProvider())
    with TestClient(app) as client:
        response = client.get("/api/v1/dialogue/voices")
    assert response.status_code == 200
    assert response.json()["provider"] == "piper"
    assert response.json()["count"] == 1
    assert response.json()["voices"][0]["id"] == "en-us"
    assert response.json()["runtime"]["gpu_execution_enabled"] is True
    assert response.json()["runtime"]["gpu_providers"] == ["CUDAExecutionProvider"]


def test_dialogue_voice_catalog_reports_missing_local_provider(monkeypatch):
    def unavailable():
        raise RuntimeError("eSpeak NG executable is missing")

    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env", unavailable)
    with TestClient(app) as client:
        response = client.get("/api/v1/dialogue/voices")
    assert response.status_code == 503


def test_dialogue_batch_synthesis_saves_successes_and_reports_skips_and_failures(
    tmp_path, monkeypatch
):
    class BatchProvider:
        def synthesize(self, request):
            if request.text == "This line fails.":
                raise RuntimeError("synthetic provider failure")
            return make_wav(0.5)

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env", lambda: BatchProvider()
    )
    with TestClient(app) as client:
        assert client.post("/api/v1/director/projects", json=project_payload()).status_code == 201
        track = {
            "id": "main-dialogue", "duration_seconds": 20,
            "cues": [
                {"id": "line-1", "speaker_id": "courier", "text": "First line.",
                 "start_seconds": 0, "end_seconds": 2, "voice_id": "en"},
                {"id": "line-2", "speaker_id": "courier", "text": "This line fails.",
                 "start_seconds": 2, "end_seconds": 4, "voice_id": "en"},
                {"id": "line-3", "speaker_id": "guide", "text": "No voice assigned.",
                 "start_seconds": 4, "end_seconds": 6},
            ],
        }
        saved = client.put(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue",
            json={"track": track, "expected_version": 0, "updated_by": "writer"},
        )
        assert saved.status_code == 200
        response = client.post(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/synthesize-batch",
            json={"expected_version": 1, "synthesized_by": "batch-editor"},
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["version"] == 2
        assert payload["synthesized_count"] == 1
        assert payload["failed_count"] == 1
        assert payload["skipped_count"] == 1
        assert payload["remaining_unsynthesized"] == 2
        assert payload["track"]["cues"][0]["audio_file"].startswith("dialogue/")
        assert payload["results"][1]["reason"] == "synthetic provider failure"
        assert (tmp_path / "audio" / payload["track"]["cues"][0]["audio_file"]).is_file()


def test_dialogue_batch_synthesis_rejects_stale_versions_and_duplicate_ids(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env", lambda: FakeSpeechProvider()
    )
    with TestClient(app) as client:
        save_track(client)
        url = "/api/v1/director/projects/dialogue-synthesis-story/dialogue/synthesize-batch"
        stale = client.post(url, json={"expected_version": 0, "synthesized_by": "editor"})
        duplicate = client.post(
            url, json={"expected_version": 1, "cue_ids": ["line-1", "line-1"],
                      "synthesized_by": "editor"},
        )
        assert stale.status_code == 409
        assert duplicate.status_code == 422


def test_dialogue_synthesis_uses_speaker_defaults_and_cue_overrides(
    tmp_path, monkeypatch
):
    class PresetProvider:
        def __init__(self):
            self.requests = []

        def synthesize(self, request):
            self.requests.append(request)
            return make_wav(0.5)

    provider = PresetProvider()
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env", lambda: provider
    )
    with TestClient(app) as client:
        assert client.post(
            "/api/v1/director/projects", json=project_payload()
        ).status_code == 201
        track = {
            "id": "main-dialogue",
            "duration_seconds": 20,
            "speakers": [
                {"id": "courier", "name": "Courier", "voice_id": "en-preset",
                 "speaking_rate": 1.2}
            ],
            "cues": [
                {
                    "id": "line-1", "speaker_id": "courier",
                    "text": "The lantern is fading.",
                    "start_seconds": 1, "end_seconds": 4,
                },
                {
                    "id": "line-2", "speaker_id": "courier",
                    "text": "The lantern is fading.",
                    "start_seconds": 5, "end_seconds": 8, "voice_id": "en-cue",
                    "speaking_rate": 0.8,
                },
            ],
        }
        saved = client.put(
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue",
            json={"track": track, "expected_version": 0, "updated_by": "writer"},
        )
        assert saved.status_code == 200
        url = "/api/v1/director/projects/dialogue-synthesis-story/dialogue/cues"
        first = client.post(
            url + "/line-1/synthesize",
            json={"expected_version": 1, "synthesized_by": "editor"},
        )
        second = client.post(
            url + "/line-2/synthesize",
            json={"expected_version": 2, "synthesized_by": "editor"},
        )
        assert first.status_code == second.status_code == 200
        assert provider.requests[0].voice_id == "en-preset"
        assert provider.requests[0].speaking_rate == 1.2
        assert provider.requests[1].voice_id == "en-cue"
        assert provider.requests[1].speaking_rate == 0.8


def test_background_dialogue_synthesis_job_can_be_cancelled_before_worker_claim(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIALOGUE_JOB_DB", str(tmp_path / "dialogue-jobs.sqlite3"))
    monkeypatch.setattr("storyrig.api.dialogue_jobs._schedule", lambda job_id: True)
    with TestClient(app) as client:
        assert save_track(client).status_code == 200
        url = (
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/"
            "synthesis-jobs"
        )
        submitted = client.post(
            url, json={"expected_version": 1, "synthesized_by": "studio"}
        )
        assert submitted.status_code == 202
        job_id = submitted.json()["id"]
        cancelled = client.post(url + "/" + job_id + "/cancel")
        assert cancelled.status_code == 200
        assert cancelled.json()["status"] == "cancelled"
        assert cancelled.json()["cancel_requested"] is True
        assert client.get(url + "/" + job_id).json()["status"] == "cancelled"
        assert client.post(url + "/" + job_id + "/cancel").json()["status"] == "cancelled"


def test_background_dialogue_synthesis_job_persists_progress_and_result(
    tmp_path, monkeypatch
):
    import time

    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(tmp_path / "director.sqlite3"))
    monkeypatch.setenv("STORYRIG_DIALOGUE_JOB_DB", str(tmp_path / "dialogue-jobs.sqlite3"))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(tmp_path / "audio"))
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env",
        lambda: FakeSpeechProvider(),
    )
    with TestClient(app) as client:
        assert save_track(client).status_code == 200
        url = (
            "/api/v1/director/projects/dialogue-synthesis-story/dialogue/"
            "synthesis-jobs"
        )
        submitted = client.post(
            url, json={"expected_version": 1, "synthesized_by": "studio"}
        )
        assert submitted.status_code == 202
        job = submitted.json()
        assert job["status"] in {"queued", "running", "completed"}
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            response = client.get(url + "/" + job["id"])
            assert response.status_code == 200
            job = response.json()
            if job["status"] in {"completed", "failed"}:
                break
            time.sleep(0.01)
        assert job["status"] == "completed", job
        assert job["completed_units"] == job["total_units"] == 1
        assert job["progress"] == 1
        assert job["result"]["synthesized_count"] == 1
        assert job["result"]["track"]["cues"][0]["audio_file"].startswith("dialogue/")
        listed = client.get(url)
        assert listed.status_code == 200
        assert listed.json()["jobs"][0]["id"] == job["id"]
        assert client.get(url + "/wrong-project").status_code == 404


def test_dialogue_synthesis_job_stream_emits_terminal_snapshot(
    tmp_path, monkeypatch
):
    from storyrig.core.dialogue_jobs import DialogueSynthesisJobStore

    monkeypatch.setenv(
        "STORYRIG_DIALOGUE_JOB_DB", str(tmp_path / "dialogue-jobs.sqlite3")
    )
    store = DialogueSynthesisJobStore(tmp_path / "dialogue-jobs.sqlite3")
    job = store.create("dialogue-synthesis-story", {"expected_version": 1})
    cancelled = store.cancel(job.id)
    assert cancelled.status == "cancelled"

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/dialogue-synthesis-story/"
            f"dialogue/synthesis-jobs/{job.id}/events"
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-cache"
    assert "event: dialogue-job\n" in response.text
    event_data = next(
        line.removeprefix("data: ")
        for line in response.text.splitlines()
        if line.startswith("data: ")
    )
    import json

    payload = json.loads(event_data)
    assert payload["id"] == job.id
    assert payload["story_id"] == "dialogue-synthesis-story"
    assert payload["status"] == "cancelled"


def test_dialogue_synthesis_job_stream_is_scoped_to_story(
    tmp_path, monkeypatch
):
    from storyrig.core.dialogue_jobs import DialogueSynthesisJobStore

    monkeypatch.setenv(
        "STORYRIG_DIALOGUE_JOB_DB", str(tmp_path / "dialogue-jobs.sqlite3")
    )
    store = DialogueSynthesisJobStore(
        tmp_path / "dialogue-jobs.sqlite3"
    )
    job = store.create("dialogue-synthesis-story", {"expected_version": 1})
    store.cancel(job.id)

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/not-the-story/"
            f"dialogue/synthesis-jobs/{job.id}/events"
        )

    assert response.status_code == 404

def test_dialogue_voice_preview_synthesizes_without_saving_project_audio(monkeypatch):
    class PreviewProvider:
        def __init__(self):
            self.requests = []

        def synthesize(self, request):
            self.requests.append(request)
            return make_wav(0.75)

    provider = PreviewProvider()
    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env", lambda: provider
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/dialogue/voices/preview",
            json={
                "text": "Let us test this character voice.",
                "voice_id": "en-us",
                "speaking_rate": 1.15,
            },
        )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.headers["cache-control"] == "private, no-store"
    assert response.content.startswith(b"RIFF")
    assert len(provider.requests) == 1
    assert provider.requests[0].voice_id == "en-us"
    assert provider.requests[0].speaking_rate == 1.15
    assert provider.requests[0].text == "Let us test this character voice."


def test_dialogue_voice_preview_reports_provider_unavailable(monkeypatch):
    def unavailable():
        raise RuntimeError("TTS provider is not configured.")

    monkeypatch.setattr("storyrig.api.routes.create_speech_provider_from_env", unavailable)
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/dialogue/voices/preview",
            json={"text": "Preview.", "voice_id": "en"},
        )
    assert response.status_code == 503
    assert "not configured" in response.json()["detail"]


def test_dialogue_voice_preview_rejects_empty_audio(monkeypatch):
    class EmptyProvider:
        def synthesize(self, request):
            return b""

    monkeypatch.setattr(
        "storyrig.api.routes.create_speech_provider_from_env", lambda: EmptyProvider()
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/dialogue/voices/preview",
            json={"text": "Preview.", "voice_id": "en"},
        )
    assert response.status_code == 422

