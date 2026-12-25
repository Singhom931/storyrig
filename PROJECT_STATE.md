# StoryRig project state

Last updated: 2026-12-25

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status
- M0 foundation is merged.
- PR #1 fixed the initial Ruff lint failure and added SVG XML/input validation; CI passed.
- PR #2 is open on feat/character-rig-system and remains intentionally unmerged.
- Latest verified CI before the scene-preview change: run 51721267086 passed Ruff and pytest on commit 600171b127383a0e33e3c02224da6ec30523ece6.
- The scene-preview implementation is now committed; its Actions run must be checked before treating it as verified.
- SVG previews render socket-attached prop geometry and grip-driven finger strokes.
- Reusable outfit/material definitions and SVG styling are implemented.

## Completed on the current branch
- Typed character and scene models.
- Motion catalog and deterministic walk/jump primitives.
- Hierarchical rig models, deterministic joint transforms, default humanoid rig, attachment sockets, and SVG preview.
- Time-based motion clips with validated keyframe tracks and linear interpolation.
- Looping clips, normalized weighted sample blending, and ordered additive/override layers.
- Animation-channel to rig-pose mapping and animation sampling API.
- Prop definitions, grip-pose metadata, socket-relative transforms, and SVG rendering.
- Reusable material definitions and outfit-to-rig material assignments.
- Deterministic two-bone inverse kinematics with reachable-range clamping and mirrored bend direction.
- IK-to-rig-pose integration for any direct parent-child segment pair, enabling elbow and knee targeting.
- Global timeline clip placement with playback speed, crossfades, structured timestamped events, and a sampling API.
- Multi-character SVG scene composition with validated per-character rigs, outfits, props, positions, and z-order.
- Scene preview API at POST /api/v1/scenes/preview.
- Tests for rig hierarchy, animation, props, grip previews, outfit validation, SVG materials, and scene composition/API behavior.

## Next tasks
1. Add scene layers, parallax backgrounds, and reusable environment primitives.
2. Add IK-aware animation blending and pole-vector controls.
3. Connect timeline samples directly to scene character poses for frame rendering.
4. Begin world and asset pipeline schemas.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
