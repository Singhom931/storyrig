# StoryRig

A Python-first autonomous 2D side-view storytelling and animation engine.

## Foundation milestone

- Typed character and scene models
- Deterministic motion primitives
- Geometric SVG character preview
- FastAPI health, motion-catalog, and scene-validation endpoints
- Automated tests and GitHub Actions CI

## Development

Requires Python 3.10 or newer.

    python -m venv .venv
    python -m pip install -e ".[dev]"
    uvicorn storyrig.api.app:app --reload --port 4310

API docs: http://localhost:4310/docs
Automation API and live job events: [docs/AUTOMATION_API.md](docs/AUTOMATION_API.md)
Project browser: http://localhost:4310/projects
Director workspace: http://localhost:4310/studio

The first project-browser slice is read-only: search and filter saved projects, paginate results, and inspect a project's stored brief and draft. Continue editing in the existing Studio. The browser does not create, approve, mutate, or render stories; all production approval remains a separate human action.

In Studio, open a director project and use the **Project scene** selector to edit each scene's composition independently. Each scene starts with its own starter layout when no saved layout exists; switching scenes preserves in-memory edits. Use **Save project scenes** to persist the complete set with optimistic versioning. After approval, use **Render approved production MP4** to queue the complete multi-scene export, follow job progress, and download the finished video. Production exports default to the **draft** profile (360p at 12 fps) to keep longer stories within the default 300-million-pixel safety budget; API clients can explicitly request `standard` (720p/24 fps), `high` (1080p/30 fps), or `source` quality when their configured pixel budget and hardware allow it.
Run tests with: pytest

