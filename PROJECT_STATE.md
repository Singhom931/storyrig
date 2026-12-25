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
- Multi-character scene preview is implemented and the corrected scene-preview suite passed in Actions run 51723161696.
- Timeline-to-scene frame rendering is implemented at POST /api/v1/scenes/frame, including actor-scoped animation channels and timeline events.
- Environment primitives and depth-sorted parallax layers are implemented in the scene renderer. The camera can be set with scene.camera_x or animated through the camera.x timeline channel.
- Deterministic SVG sequence rendering is available at POST /api/v1/scenes/render, with explicit timestamps, event delivery, output metadata, and a configurable frame budget.
- Typed world schemas now cover characters, regions, locations, interiors, NPCs, quests, and interactables, with cross-reference and quest-cycle validation at POST /api/v1/worlds/validate.\n- A local raster asset importer now validates PNG/JPEG/WebP/GIF files, writes originals and 256px WebP thumbnails, and records SHA-256, dimensions, tags, provenance, and license metadata.
- Actions run 51724155540 passed Ruff and pytest on commit d42d799b66e76967cf75e4ee6001f2752585618c.
- Actions run 51724252038 passed install, Ruff lint, and pytest on documentation commit bb014942eab205bd20aa160f45e00778a58b9048.\n- Actions run 51724998757 passed install, Ruff lint, and all 87 pytest tests on asset-importer commit 7702070deb4c7ff2881519702a348a8a603a1661.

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
- IK-to-rig-pose integration for parent-child limb chains, enabling elbow and knee targeting.
- Global timeline clip placement with playback speed, crossfades, structured timestamped events, and a sampling API.
- Multi-character SVG scene composition with validated character, rig, outfit, props, positions, and z-order.
- Scene preview API at POST /api/v1/scenes/preview.
- Scene frame rendering from timeline samples at POST /api/v1/scenes/frame.
- Reusable environment shape primitives (rectangles, circles, ellipses, lines, polygons).
- Environment layers with opacity, z-order, and parallax factors.
- Camera movement through the scene camera_x field and animated camera.x timeline channel.
- Deterministic multi-frame SVG sequence rendering with frame timestamps, per-frame events, output dimensions, FPS, and a bounded frame budget.

## Next tasks
1. Add IK-aware animation blending and pole-vector controls.
2. Add asset importer with thumbnails, tags, hashes, provenance, and license records.
3. Add render export adapters for raster/video formats after sequence output is stable.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
