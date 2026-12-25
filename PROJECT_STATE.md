# StoryRig project state

Last updated: 2026-12-25

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status
- M0 foundation is merged.
- PR #1 fixed the initial Ruff lint failure and added SVG XML/input validation; CI passed.
- PR #2 is open on feat/character-rig-system.
- Actions run 51720444429 failed on Ruff I001 in the outfit and prop rendering tests. Import-block formatting was corrected in follow-up commits; the next run must be inspected before marking CI green.
- SVG previews render socket-attached prop geometry and grip-driven finger strokes.
- Reusable outfit/material definitions and SVG styling are now implemented.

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
- Tests for rig hierarchy, animation, props, grip previews, outfit validation, and SVG material rendering.

## Next tasks
1. Add IK-aware animation blending and pole-vector controls to make limb posing easier.
2. Add timeline events, transitions, and clip composition.
3. Add a scene preview endpoint and studio integration contract.
4. Expand finger geometry into explicit rig segments and add prop-specific shapes.
5. Begin world and asset pipeline schemas.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
