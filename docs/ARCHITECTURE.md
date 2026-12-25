# Architecture

## Runtime boundaries

- **Core (Python):** typed domain model, world state, continuity, scene planning, validation, asset metadata, render orchestration.
- **Director (Python):** provider-agnostic structured scene plans. Model output is untrusted and must pass validation.
- **Renderer (Python):** deterministic SVG/vector preview first; later frame composition and FFmpeg export.
- **Studio (browser client, first milestone):** `/studio` provides a project dashboard, JSON editing, revision restore, branching, import/export, and approval workflow over the versioned API. The first scene composition scratchpad loads a valid two-character rigged starter payload and renders through the existing scene preview endpoint. A richer TypeScript character editor, interactive scene graph, timeline, and direct manipulation remain planned.

## Character model

Character identity is stable. Outfit, accessories, equipped props, facial expression, pose, and temporary status are separate state/layers.

A rig is a parented hierarchy of local-space segments. Segment pivots are transformed by their parent's world rotation; named sockets are evaluated from their owning segment and can anchor props, equipment, hair, and other attachments. A rig definition is independent of a character's momentary pose.

Props have reusable definitions and separate attachment instances. An attachment names a rig socket, a socket-local offset, and an orientation offset. A grip pose contributes wrist rotation and normalized finger-curl metadata. The SVG rig renderer draws attached prop geometry at evaluated socket transforms and uses grip metadata to draw articulated finger strokes at hand sockets. These strokes are a lightweight preview representation; full finger joints remain a future rig refinement.

Outfits are separate from character identity. An outfit assigns reusable material IDs to the torso and individual rig segments; material definitions hold color, outline color, and a bounded thickness scale. The renderer resolves these references at render time and rejects missing materials. This keeps character identity, outfit selection, and visual material palettes independently reusable.

## Animation model

Motion clips contain uniquely named channel tracks with strictly increasing keyframes beginning at time zero. The sampler uses deterministic linear interpolation and either clamps at the clip end or wraps looping clips.

Channels use names such as root.x, root.y, and joint.upper_arm_l. rig_pose_from_channels maps root translation and joint rotations into the rig evaluator; other channels remain available for face, outfit, and prop systems.

Animation layers are applied in order. Override layers interpolate from the accumulated channel value toward the sampled clip value by layer weight. Additive layers add the sampled value multiplied by the layer weight. Independent clip samples can also be blended using normalized per-channel weights.

The sampling API is POST /api/v1/animation/sample. The endpoint accepts a validated clip and time, and returns sampled channel values. The future studio timeline will build on these same deterministic primitives.

## Scene lifecycle

Story brief -> plan -> validate -> draft preview -> human approval -> render -> export.

An edit after approval invalidates that approval. No model-generated script or code is executed.

## Persistence

The first milestone uses typed in-memory objects. Later milestones add repository interfaces and durable storage for worlds, assets, scene versions, approvals, and render jobs.
