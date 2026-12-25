# Architecture

## Runtime boundaries

- **Core (Python):** typed domain model, world state, continuity, scene planning, validation, asset metadata, render orchestration.
- **Director (Python):** provider-agnostic structured scene plans. Model output is untrusted and must pass validation.
- **Renderer (Python):** deterministic SVG/vector preview first; later frame composition and FFmpeg export.
- **Studio (TypeScript, planned):** browser character editor, scene graph, timeline, preview, and approval workflow. It consumes the same versioned API as external clients.

## Character model

Character identity is stable. Outfit, accessories, equipped props, facial expression, pose, and temporary status are separate state/layers.

## Animation model

Motions compose channels: root translation, legs, torso, arms, head, face, and prop grip. Motion clips are deterministic and parameterized by time. Higher-level actions compose reusable clips and events.

## Scene lifecycle

Story brief -> plan -> validate -> draft preview -> human approval -> render -> export.

An edit after approval invalidates that approval. No model-generated script or code is executed.

## Persistence

The first milestone uses typed in-memory objects. Later milestones add repository interfaces and durable storage for worlds, assets, scene versions, approvals, and render jobs.
