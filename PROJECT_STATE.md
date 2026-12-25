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
- Multi-character scene preview is implemented and the corrected scene-preview suite passed in Actions run 51723161696 on commit e12b1e97d6a5892c8c0a83283d06f53f5748b8c3.
- Timeline-to-scene frame rendering is implemented at POST /api/v1/scenes/frame. Actor-scoped channels use actor.<character_id>.root.x, actor.<character_id>.root.y, and actor.<character_id>.joint.<segment_id>; unscoped root/joint channels remain shared for simple scenes.
- Latest branch head 283f29b1b7871084e4765bba41debff24b4b090e contains the frame-rendering feature and an import-order cleanup; CI for this exact head is pending.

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
- Scene frame rendering from timeline samples at POST /api/v1/scenes/frame, with actor-scoped animation channels and timeline events.

## Next tasks
1. Add reusable environment layers and parallax backgrounds to scene rendering.
2. Add IK-aware animation blending and pole-vector controls.
3. Add deterministic multi-frame render orchestration and output metadata.
4. Begin world and asset pipeline schemas.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
