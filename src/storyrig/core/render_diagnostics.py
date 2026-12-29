from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from storyrig.core.compat import UTC

_LOCK = threading.Lock()
_SAFE_ID = re.compile(r"^[a-zA-Z0-9_-]{1,128}$")


def _root() -> Path:
    return Path(
        os.environ.get("STORYRIG_RENDER_DIAGNOSTICS_ROOT", ".storyrig/render-diagnostics")
    )


def record_render_diagnostic(
    job_id: str, stage: str, status: str, details: dict[str, Any] | None = None
) -> None:
    """Append a compact, opt-in diagnostic event for one render job."""
    if not _SAFE_ID.fullmatch(job_id):
        return
    root = _root()
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{job_id}.json"
    event = {
        "timestamp": datetime.now(UTC).isoformat(),
        "stage": stage,
        "status": status,
        "details": details or {},
    }
    with _LOCK:
        try:
            events = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
            if not isinstance(events, list):
                events = []
        except (OSError, json.JSONDecodeError):
            events = []
        events.append(event)
        # Keep a hard ceiling so a diagnostic session cannot grow without bound.
        path.write_text(
            json.dumps(events[-500:], ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )


def read_render_diagnostics(job_id: str) -> list[dict[str, Any]]:
    if not _SAFE_ID.fullmatch(job_id):
        raise ValueError("Invalid render job ID.")
    path = _root() / f"{job_id}.json"
    if not path.is_file():
        return []
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return value if isinstance(value, list) else []
