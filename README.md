# StoryRig

A Python-first autonomous 2D side-view storytelling and animation engine.

## Foundation milestone

- Typed character and scene models
- Deterministic motion primitives
- Geometric SVG character preview
- FastAPI health, motion-catalog, and scene-validation endpoints
- Automated tests and GitHub Actions CI

## Development

Requires Python 3.11+.

    python -m venv .venv
    python -m pip install -e ".[dev]"
    uvicorn storyrig.api.app:app --reload --port 4310

API docs: http://localhost:4310/docs
Run tests with: pytest

Python owns planning, world state, validation, assets, and rendering jobs. The planned TypeScript studio will consume versioned JSON APIs. AI output is treated as untrusted structured data and is never executed as code.

See docs/ARCHITECTURE.md and docs/ROADMAP.md.
