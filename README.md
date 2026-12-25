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

## Scene rendering API

- `POST /api/v1/scenes/preview` renders a static scene to SVG.
- `POST /api/v1/scenes/frame` samples one timeline timestamp and returns the SVG plus crossed events.
- `POST /api/v1/scenes/render` renders a timeline as a deterministic SVG frame sequence.
- `POST /api/v1/worlds/validate` validates a world graph and reports entity counts.

The sequence request contains a `scene`, an `AnimationTimeline`, optional `fps` (1–60, default 24), and `max_frames` (default 600, hard limit 3,600). The response includes dimensions, duration, frame count, timestamps, per-frame events, and each SVG frame. The frame budget is validated before rendering starts.

World payloads use typed region, location, interior, NPC, quest, interactable, and character records. Validation checks unique IDs, bidirectional region/location membership, all cross-entity references, and cycles in quest prerequisites. Location connections are directed; scene IDs remain references for the scene registry to resolve.\n\nThe Python asset importer accepts PNG, JPEG, WebP, and GIF images up to 50 MiB. It stores an original, a 256-pixel WebP thumbnail, and JSON metadata containing SHA-256, dimensions, normalized tags, provenance, and license/attribution fields. Import is a local filesystem operation; the browser upload API is a separate future integration.

Python owns planning, world state, validation, assets, and rendering jobs. The planned TypeScript studio will consume versioned JSON APIs. AI output is treated as untrusted structured data and is never executed as code.

See docs/ARCHITECTURE.md and docs/ROADMAP.md.
