import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.core.director import DirectorSceneDraft, StoryBrief, StoryDraft
from storyrig.core.director_store import DirectorDraftConflict, DirectorDraftStore
from storyrig.core.production_audio import ProductionAudioMixStore
from storyrig.render.scene_svg import AudioDucking, AudioTrack


def _create_symlink_or_skip(link, target):
    try:
        link.symlink_to(target)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip(
                "Windows symlink creation requires Developer Mode or elevated privileges."
            )
        raise


def make_project(database):
    brief = StoryBrief(
        story_id="audio-mix-story",
        title="Audio mix story",
        premise="A project for testing persistent audio mix settings.",
        genre="adventure",
        tone="hopeful",
        target_duration_seconds=5,
        desired_scene_count=1,
        cast_ids=["hero"],
    )
    draft = StoryDraft(
        story_id="audio-mix-story",
        title="Audio mix story",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="A short opening.",
                dramatic_purpose="Introduce the story.",
                duration_seconds=1,
                character_ids=["hero"],
            )
        ],
    )
    DirectorDraftStore(database).create(brief, draft, actor="test")


def test_production_audio_mix_persists_with_optimistic_versions(tmp_path):
    database = tmp_path / "director.sqlite3"
    make_project(database)
    store = ProductionAudioMixStore(database)
    assert store.get("audio-mix-story") == {
        "tracks": [], "version": 0, "updated_at": None
    }
    tracks = [
        AudioTrack(
            file="music/theme.mp3",
            role="music",
            ducking=AudioDucking(threshold=0.04, ratio=10, attack_ms=15, release_ms=300),
        )
    ]
    saved = store.save(
        "audio-mix-story", tracks, expected_version=0, actor="studio"
    )
    assert saved["version"] == 1
    assert saved["tracks"][0]["ducking"]["ratio"] == 10
    assert ProductionAudioMixStore(database).get("audio-mix-story") == saved
    assert store.revisions("audio-mix-story")[0]["actor"] == "studio"
    with pytest.raises(DirectorDraftConflict, match="Stale production audio mix version"):
        store.save("audio-mix-story", tracks, expected_version=0, actor="stale-tab")



def test_production_audio_mix_accepts_more_than_sixteen_tracks(tmp_path):
    database = tmp_path / "director.sqlite3"
    make_project(database)
    store = ProductionAudioMixStore(database)
    tracks = [
        AudioTrack(file=f"audio/track-{index:02d}.wav", role="effects")
        for index in range(24)
    ]

    saved = store.save(
        "audio-mix-story", tracks, expected_version=0, actor="studio"
    )

    assert len(saved["tracks"]) == 24
    assert len(store.get("audio-mix-story")["tracks"]) == 24


def test_production_audio_mix_remains_editable_after_approval(tmp_path):
    database = tmp_path / "director.sqlite3"
    make_project(database)
    projects = DirectorDraftStore(database)
    projects.approve("audio-mix-story", expected_version=1, approved_by="reviewer")
    saved = ProductionAudioMixStore(database).save(
        "audio-mix-story", [AudioTrack(file="score.mp3")],
        expected_version=0, actor="studio",
    )
    assert saved["version"] == 1
    assert projects.get("audio-mix-story").status == "approved"


def test_production_audio_mix_api_saves_reads_and_lists_revisions(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    make_project(database)
    with TestClient(app) as client:
        payload = {
            "tracks": [
                {"file": "theme.mp3", "role": "music",
                 "ducking": {"threshold": 0.05, "ratio": 8,
                             "attack_ms": 20, "release_ms": 250}}
            ],
            "expected_version": 0,
            "updated_by": "studio",
        }
        saved = client.put("/api/v1/director/projects/audio-mix-story/audio-mix", json=payload)
        assert saved.status_code == 200
        assert saved.json()["version"] == 1
        loaded = client.get("/api/v1/director/projects/audio-mix-story/audio-mix")
        assert loaded.status_code == 200
        assert loaded.json()["tracks"][0]["role"] == "music"
        revisions = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-mix/revisions"
        )
        assert revisions.status_code == 200
        assert revisions.json()["revisions"][0]["actor"] == "studio"
        stale = client.put("/api/v1/director/projects/audio-mix-story/audio-mix", json=payload)
        assert stale.status_code == 409


def test_production_audio_mix_api_rejects_ducking_on_effects(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    make_project(database)
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/director/projects/audio-mix-story/audio-mix",
            json={
                "tracks": [
                    {"file": "effect.wav", "role": "effects",
                     "ducking": {"threshold": 0.05, "ratio": 8,
                                 "attack_ms": 20, "release_ms": 250}}
                ],
                "expected_version": 0, "updated_by": "studio",
            },
        )
    assert response.status_code == 422


def test_production_audio_waveform_api_is_project_scoped_and_bounded(tmp_path, monkeypatch):
    from storyrig.api import routes

    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    (audio_root / "theme.wav").write_bytes(b"wave")
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    make_project(database)
    ProductionAudioMixStore(database).save(
        "audio-mix-story", [AudioTrack(file="theme.wav")],
        expected_version=0, actor="test",
    )
    monkeypatch.setattr(
        routes, "generate_audio_waveform",
        lambda path: {"sample_rate": 4000, "duration_seconds": 1.0,
                      "peaks": [0.0, 0.5], "truncated": False},
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-waveform",
            params={"file": "theme.wav"},
        )
        assert response.status_code == 200
        assert response.json()["peaks"] == [0.0, 0.5]
        unknown = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-waveform",
            params={"file": "other.wav"},
        )
        assert unknown.status_code == 404


def test_production_audio_waveform_api_rejects_paths_outside_audio_root(
    tmp_path, monkeypatch
):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    outside = tmp_path / "outside.wav"
    outside.write_bytes(b"wave")
    _create_symlink_or_skip(audio_root / "escape.wav", outside)
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    make_project(database)
    ProductionAudioMixStore(database).save(
        "audio-mix-story", [AudioTrack(file="escape.wav")],
        expected_version=0, actor="test",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-waveform",
            params={"file": "escape.wav"},
        )
    assert response.status_code == 422


def test_production_audio_waveform_decoder_returns_normalized_peak_buckets(
    tmp_path, monkeypatch
):
    import struct

    from storyrig.render import audio_waveform

    class Result:
        returncode = 0
        stdout = b"".join(struct.pack("<h", value) for value in [0, 16384, -32768, 8192])
        stderr = b""

    monkeypatch.setattr(audio_waveform.shutil, "which", lambda _: "ffmpeg")
    monkeypatch.setattr(audio_waveform.subprocess, "run", lambda *args, **kwargs: Result())
    result = audio_waveform.generate_audio_waveform(tmp_path / "track.wav", sample_count=16)
    assert result["sample_rate"] == 4000
    assert result["peaks"][0] == 0.0
    assert result["peaks"][4] == 0.5
    assert result["peaks"][8] == 1.0
    assert result["peaks"][12] == 0.25
    assert len(result["peaks"]) == 16


def test_production_audio_preview_streams_only_saved_project_assets(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    audio = audio_root / "theme.wav"
    audio.write_bytes(b"RIFF-preview-audio")
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    make_project(database)
    ProductionAudioMixStore(database).save(
        "audio-mix-story", [AudioTrack(file="theme.wav")],
        expected_version=0, actor="test",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-preview",
            params={"file": "theme.wav"},
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "audio/wav"
        assert response.headers["cache-control"] == "no-store"
        assert response.content == b"RIFF-preview-audio"
        unknown = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-preview",
            params={"file": "other.wav"},
        )
        assert unknown.status_code == 404


def test_production_audio_preview_rejects_symlink_escape(tmp_path, monkeypatch):
    database = tmp_path / "director.sqlite3"
    audio_root = tmp_path / "audio"
    audio_root.mkdir()
    outside = tmp_path / "outside.wav"
    outside.write_bytes(b"outside")
    _create_symlink_or_skip(audio_root / "escape.wav", outside)
    monkeypatch.setenv("STORYRIG_DIRECTOR_DB", str(database))
    monkeypatch.setenv("STORYRIG_AUDIO_ROOT", str(audio_root))
    make_project(database)
    ProductionAudioMixStore(database).save(
        "audio-mix-story", [AudioTrack(file="escape.wav")],
        expected_version=0, actor="test",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/director/projects/audio-mix-story/audio-preview",
            params={"file": "escape.wav"},
        )
    assert response.status_code == 422
