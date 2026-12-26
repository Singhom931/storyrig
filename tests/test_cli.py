import json

from storyrig import cli


def test_local_ai_config_round_trips_without_exposing_secrets(tmp_path, monkeypatch):
    config_path = tmp_path / ".storyrig" / "config.json"
    monkeypatch.setattr(cli, "CONFIG_PATH", config_path)
    expected = {
        "provider": "chatgpt-web",
        "model": "gpt-6",
        "reasoning_effort": "high",
        "auth_file": ".storyrig/chatgpt_auth.json",
    }

    cli._save_config(expected)

    assert cli._read_config() == expected
    assert json.loads(config_path.read_text(encoding="utf-8")) == expected


def test_local_ai_config_missing_returns_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "CONFIG_PATH", tmp_path / "missing.json")
    assert cli._read_config() == {}


def test_ai_status_explains_unconfigured_state(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "CONFIG_PATH", tmp_path / "missing.json")

    assert cli.ai_status() == 1
    assert "storyrig ai setup" in capsys.readouterr().out


def test_disconnect_requires_confirmation_and_removes_only_local_files(
    tmp_path, monkeypatch, capsys
):
    config_path = tmp_path / ".storyrig" / "config.json"
    auth_path = tmp_path / ".storyrig" / "chatgpt_auth.json"
    monkeypatch.setattr(cli, "CONFIG_PATH", config_path)
    config_path.parent.mkdir()
    config_path.write_text(
        json.dumps({"provider": "chatgpt-web", "auth_file": str(auth_path)}),
        encoding="utf-8",
    )
    auth_path.write_text("local-session", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _prompt: "no")

    assert cli.ai_disconnect() == 0
    assert config_path.exists()
    assert auth_path.exists()
    assert "Cancelled" in capsys.readouterr().out


def test_disconnect_removes_config_and_auth_after_confirmation(
    tmp_path, monkeypatch
):
    config_path = tmp_path / ".storyrig" / "config.json"
    auth_path = tmp_path / ".storyrig" / "chatgpt_auth.json"
    monkeypatch.setattr(cli, "CONFIG_PATH", config_path)
    config_path.parent.mkdir()
    config_path.write_text(
        json.dumps({"provider": "chatgpt-web", "auth_file": str(auth_path)}),
        encoding="utf-8",
    )
    auth_path.write_text("local-session", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _prompt: "yes")

    assert cli.ai_disconnect() == 0
    assert not config_path.exists()
    assert not auth_path.exists()


def test_director_approval_key_is_generated_once_and_saved_locally(
    tmp_path, monkeypatch, capsys
):
    key_path = tmp_path / ".storyrig" / "director_approval_key"
    monkeypatch.setattr(cli, "APPROVAL_KEY_PATH", key_path)

    assert cli.director_approval_key() == 0
    key = key_path.read_text(encoding="utf-8").strip()
    assert len(key) >= 40
    assert key in capsys.readouterr().out

    assert cli.director_approval_key() == 1
    assert key_path.read_text(encoding="utf-8").strip() == key


def test_director_approval_key_rotation_replaces_existing_key(
    tmp_path, monkeypatch, capsys
):
    key_path = tmp_path / ".storyrig" / "director_approval_key"
    key_path.parent.mkdir()
    key_path.write_text("old-key", encoding="utf-8")
    monkeypatch.setattr(cli, "APPROVAL_KEY_PATH", key_path)

    assert cli.director_approval_key(rotate=True) == 0
    new_key = key_path.read_text(encoding="utf-8").strip()
    assert new_key != "old-key"
    assert new_key in capsys.readouterr().out


def test_run_server_loads_saved_approval_key_when_environment_is_unset(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    key_path = tmp_path / ".storyrig" / "director_approval_key"
    key_path.parent.mkdir()
    key_path.write_text("saved-local-key", encoding="utf-8")
    monkeypatch.setattr(cli, "APPROVAL_KEY_PATH", key_path)
    monkeypatch.delenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", raising=False)
    monkeypatch.setitem(
        cli.sys.modules, "uvicorn", SimpleNamespace(run=lambda *_a, **_k: None)
    )

    assert cli.run_server() == 0
    assert cli.os.environ["STORYRIG_DIRECTOR_APPROVAL_API_KEY"] == "saved-local-key"


def test_run_server_prefers_explicit_approval_environment_key(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    key_path = tmp_path / ".storyrig" / "director_approval_key"
    key_path.parent.mkdir()
    key_path.write_text("saved-local-key", encoding="utf-8")
    monkeypatch.setattr(cli, "APPROVAL_KEY_PATH", key_path)
    monkeypatch.setenv("STORYRIG_DIRECTOR_APPROVAL_API_KEY", "deployment-key")
    monkeypatch.setitem(
        cli.sys.modules, "uvicorn", SimpleNamespace(run=lambda *_a, **_k: None)
    )

    assert cli.run_server() == 0
    assert cli.os.environ["STORYRIG_DIRECTOR_APPROVAL_API_KEY"] == "deployment-key"
