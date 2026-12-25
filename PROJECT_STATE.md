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
- Scene preview is implemented: multiple rigged characters can be positioned and layered in a shared SVG scene, with a background and optional ground line.
- Actions run 51722960802 failed on commit e85785b4538ad76827e76a742a7b75097e31aed7: Ruff passed; pytest had one assertion failure because the test counted character limb lines along with the ground line. This is a test-selector issue, not a renderer failure; a targeted marker and corrected assertion are now pushed for re-verification.
- Last fully green run before scene preview: 51721267086 on commit 600171b127383a0e33e3c02224da6ec30523ece6.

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

## Next tasks
1. Connect timeline samples directly to scene character poses for frame rendering.
2. Add scene layers, parallax backgrounds, and reusable environment primitives.
3. Add IK-aware animation blending and pole-vector controls.
4. Begin world and asset pipeline schemas.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
