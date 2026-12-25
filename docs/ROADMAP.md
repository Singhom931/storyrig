# Roadmap

## M0 — Foundation
- [x] Python package and typed domain model
- [x] Motion vocabulary and deterministic sampling primitives
- [x] SVG geometric character preview
- [x] FastAPI health, catalog, and scene-validation endpoints
- [x] Initial tests and CI workflow
- [x] Full character rig and attachment sockets

## M1 — Character and motion system (current)
- [x] Rig hierarchy for torso, arms, hands, legs, and feet
- [x] Deterministic local-to-world joint transform evaluation
- [x] Named head, hand, and back attachment sockets
- [x] Default geometric humanoid rig generator
- [x] SVG rig preview renderer
- [x] Time-based motion clips with linear keyframe interpolation
- [x] Looping, weighted clip blending, and additive/override layers
- [x] Rig pose mapping from animation channels
- [x] Animation sampling API
- [x] Prop definitions and reusable grip-pose metadata
- [x] Socket-relative prop attachment transforms
- [x] SVG prop geometry and grip-driven finger preview strokes
- [x] Reusable outfit and material definitions with SVG rendering
- [x] Deterministic two-bone IK solver with reach clamping and bend-direction control
- [x] Rig-pose integration for parent-child limb chains (usable for elbows and knees)
- [x] Global timeline clip placement with playback speed and weighted layers
- [x] Linear crossfades between overlapping clip placements
- [x] Timestamped structured timeline events and timeline sampling API
- [x] Multi-character SVG scene composition with backgrounds and optional ground plane
- [x] Scene preview API with validated character, rig, outfit, and prop inputs
- [x] Timeline-to-scene pose application with actor-scoped channels
- [x] Single-frame SVG rendering endpoint driven by a global animation timeline

## M2 — World and asset pipeline
- [ ] World, region, location, interior, NPC, quest, and interactable schemas
- [ ] Asset importer with thumbnails, tags, hashes, and provenance
- [ ] Per-asset license and attribution records
- [ ] Side-view environment composition and parallax layers

## M3 — Autonomous director
- [ ] Story brief parser and scene decomposition
- [ ] Provider-agnostic structured generation interface
- [ ] Continuity checks across scenes
- [ ] Draft preview and human approval gates

## M4 — Studio and production
- [ ] TypeScript visual studio
- [ ] Scene timeline and character editor
- [ ] Render queue, frame output, audio, and FFmpeg export
- [ ] Public automation API and job status events
