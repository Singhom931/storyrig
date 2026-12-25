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
