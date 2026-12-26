"""Guided command-line setup for StoryRig's local AI providers."""

from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

CONFIG_PATH = Path(".storyrig") / "config.json"
AUTH_PATH = Path(".storyrig") / "chatgpt_auth.json"
APPROVAL_KEY_PATH = Path(".storyrig") / "director_approval_key"


def _run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=check, text=True)


def _check_prerequisites() -> bool:
    missing: list[str] = []
    node = shutil.which("node")
    if not node:
        missing.append("Node.js 24 or newer")
    else:
        result = subprocess.run(
            [node, "--version"], capture_output=True, text=True, check=False
        )
        version = result.stdout.strip().lstrip("v").split(".")
        try:
            major = int(version[0])
        except (ValueError, IndexError):
            major = 0
        if major < 24:
            missing.append("Node.js 24 or newer (found " + result.stdout.strip() + ")")
    if not shutil.which("curl"):
        missing.append("curl")
    if missing:
        print("\nMissing prerequisites:")
        for item in missing:
            print(f"  - {item}")
        print("\nInstall the missing tools, reopen PowerShell, then run: storyrig ai setup")
        return False
    print("✓ Node.js and curl found")
    return True


def _install_adapter() -> bool:
    try:
        import chatgpt_web_adapter  # noqa: F401
        return True
    except ImportError:
        print("\nStoryRig needs the optional ChatGPT web connector.")
        answer = input("Install it now? [Y/n]: ").strip().lower()
        if answer not in {"", "y", "yes"}:
            print('Run: python -m pip install "chatgpt-web-adapter[browser]>=0.4.2,<0.5"')
            return False
        try:
            _run([
                sys.executable, "-m", "pip", "install",
                "chatgpt-web-adapter[browser]>=0.4.2,<0.5",
            ])
        except subprocess.CalledProcessError:
            print("Installation failed. Check the pip output and try again.")
            return False
        try:
            import chatgpt_web_adapter  # noqa: F401
        except ImportError:
            print("The connector still cannot be imported. Restart the terminal and retry.")
            return False
        return True


def _save_config(config: dict[str, object]) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = CONFIG_PATH.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(CONFIG_PATH)
    if os.name == "posix":
        CONFIG_PATH.chmod(0o600)


def _read_config() -> dict[str, object]:
    try:
        value = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read {CONFIG_PATH}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError(f"{CONFIG_PATH} must contain a JSON object.")
    return value


def ai_setup() -> int:
    print("\nStoryRig AI setup")
    print("=================")
    print("This connects StoryRig to your existing ChatGPT web account.")
    print("It does not use an OpenAI API key. This is an unofficial integration.\n")
    if not _check_prerequisites() or not _install_adapter():
        return 1

    AUTH_PATH.parent.mkdir(parents=True, exist_ok=True)
    print("\nStep 1/2 — Sign in to ChatGPT")
    print("A browser window will open. Sign in to the account you want StoryRig to use.")
    try:
        _run([
            "chatgpt-web-adapter", "auth", "login",
            "--auth-file", str(AUTH_PATH),
        ])
        _run([
            "chatgpt-web-adapter", "auth", "status",
            "--auth-file", str(AUTH_PATH),
        ])
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Authentication did not complete: {exc}")
        print("Run 'storyrig ai setup' again when you're ready.")
        return 1

    print("\nStep 2/2 — Choose generation settings")
    model = input("Model [gpt-6]: ").strip() or "gpt-6"
    while True:
        effort = input("Reasoning effort (low/medium/high) [high]: ").strip().lower() or "high"
        if effort in {"low", "medium", "high"}:
            break
        print("Please enter low, medium, or high.")

    _save_config({
        "provider": "chatgpt-web",
        "model": model,
        "reasoning_effort": effort,
        "auth_file": str(AUTH_PATH),
    })
    print(f"\n✓ ChatGPT connection settings saved to {CONFIG_PATH}")
    print("✓ Your session file is local and git-ignored.")
    print("\nStart StoryRig with: storyrig run")
    print("Open Studio at: http://127.0.0.1:4310/studio")
    return 0


def ai_status() -> int:
    config = _read_config()
    if config.get("provider") != "chatgpt-web":
        print("No ChatGPT provider is configured. Run: storyrig ai setup")
        return 1
    auth_file = Path(str(config.get("auth_file", AUTH_PATH)))
    if not auth_file.is_file():
        print(f"ChatGPT session file not found: {auth_file}")
        print("Run: storyrig ai setup")
        return 1
    print("Provider: ChatGPT web")
    print(f"Model preference: {config.get('model', 'gpt-6')}")
    print(f"Reasoning effort preference: {config.get('reasoning_effort', 'high')}")
    try:
        return _run([
            "chatgpt-web-adapter", "auth", "status",
            "--auth-file", str(auth_file),
        ]).returncode
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Could not verify the saved session: {exc}")
        return 1


def ai_disconnect() -> int:
    config = _read_config()
    auth_file = Path(str(config.get("auth_file", AUTH_PATH)))
    if not CONFIG_PATH.exists() and not auth_file.exists():
        print("No saved ChatGPT connection was found.")
        return 0
    answer = input("Remove StoryRig's saved ChatGPT settings and session file? [y/N]: ")
    if answer.strip().lower() not in {"y", "yes"}:
        print("Cancelled.")
        return 0
    CONFIG_PATH.unlink(missing_ok=True)
    auth_file.unlink(missing_ok=True)
    print("StoryRig's local ChatGPT settings and session file were removed.")
    return 0


def director_approval_key(*, rotate: bool = False) -> int:
    """Create a local approval key for the Studio and API server."""
    if APPROVAL_KEY_PATH.exists() and not rotate:
        print(
            f"An approval key already exists at {APPROVAL_KEY_PATH}. "
            "Use --rotate to replace it."
        )
        return 1

    APPROVAL_KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(32)
    temporary = APPROVAL_KEY_PATH.with_suffix(".tmp")
    temporary.write_text(key + "\n", encoding="utf-8")
    if os.name == "posix":
        temporary.chmod(0o600)
    temporary.replace(APPROVAL_KEY_PATH)
    if os.name == "posix":
        APPROVAL_KEY_PATH.chmod(0o600)

    print("Generated a local director approval key.")
    print("Copy this value into Studio's Approval API key field:")
    print(key)
    print(
        f"The key is saved in {APPROVAL_KEY_PATH}; "
        "storyrig run loads it automatically when no environment key is set."
    )
    print("Keep the key private. Use --rotate to invalidate and replace it.")
    return 0


def run_server() -> int:
    if not os.environ.get("STORYRIG_DIRECTOR_APPROVAL_API_KEY"):
        try:
            saved_key = APPROVAL_KEY_PATH.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            saved_key = ""
        if saved_key:
            os.environ["STORYRIG_DIRECTOR_APPROVAL_API_KEY"] = saved_key

    try:
        import uvicorn
    except ImportError:
        print("Install StoryRig first: python -m pip install -e '.[dev]'")
        return 1
    uvicorn.run("storyrig.api.app:app", host="127.0.0.1", port=4310, reload=True)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="storyrig", description="StoryRig local tools")
    subparsers = parser.add_subparsers(dest="command")
    ai_parser = subparsers.add_parser("ai", help="Configure AI providers")
    ai_sub = ai_parser.add_subparsers(dest="ai_command")
    ai_sub.add_parser("setup", help="Guided ChatGPT account setup")
    ai_sub.add_parser("status", help="Check saved ChatGPT connection")
    ai_sub.add_parser("disconnect", help="Remove saved ChatGPT connection")
    director_parser = subparsers.add_parser(
        "director", help="Configure director approval"
    )
    director_sub = director_parser.add_subparsers(dest="director_command")
    approval_key_parser = director_sub.add_parser(
        "approval-key", help="Generate or rotate the local Studio approval key"
    )
    approval_key_parser.add_argument(
        "--rotate", action="store_true", help="Replace an existing local approval key"
    )
    subparsers.add_parser("run", help="Start the local StoryRig API and Studio")
    args = parser.parse_args(argv)
    if args.command == "ai":
        if args.ai_command == "setup":
            return ai_setup()
        if args.ai_command == "status":
            return ai_status()
        if args.ai_command == "disconnect":
            return ai_disconnect()
        ai_parser.print_help()
        return 0
    if args.command == "director":
        if args.director_command == "approval-key":
            return director_approval_key(rotate=args.rotate)
        director_parser.print_help()
        return 0
    if args.command == "run":
        return run_server()
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
