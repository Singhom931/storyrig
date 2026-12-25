# StoryRig project state

Last updated: 2026-12-25

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Active branch: feat/character-rig-system
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status
- M0 foundation is merged.
- PR #2 is open and intentionally unmerged: https://github.com/Singhom931/storyrig/pull/2
- Character rig, animation, timeline, multi-character scene composition, SVG sequence rendering, world schemas, raster asset import, and weighted IK constraints with pole vectors are implemented on the feature branch.
- The asset API supports multipart upload, list/search, metadata retrieval, thumbnail serving, and original-file download. Scene schemas accept asset references for characters, outfits, materials, props, and image environment shapes; scene APIs validate all referenced IDs against the registry.
- GitHub Actions run 51725684324 passed install, Ruff lint, and pytest on commit e72a8631cc9a6a9580be8c7b2fada21ace109c40 (90 passed, 1 warning).
- GitHub Actions run 51726176299 passed install, Ruff lint, and pytest on commit 3b48f6e71a06543329f697ca98bf861898250c1a (93 passed, 1 warning).
- GitHub Actions run 51726962914 passed install, Ruff lint, and pytest on commit 86ca17cce93ec661a49b149e06ee73ebacb75efa (96 passed, 1 warning).
- GitHub Actions run 51728363057 passed install, Ruff lint, and pytest on commit 10ff719fb9b5c594962bc83e07e63115b68bc716 (98 passed, 1 warning).
- GitHub Actions run 51729284243 passed install, Ruff lint, and pytest on commit 0f44e2b5a6d51ab79a4ad202ded6918a7cca5de9 (101 passed, 1 warning).
- GitHub Actions run 51729405305 passed install, Ruff lint, and pytest on commit 0796b2eeff74fc63e53dcfc64f04046bc209898b (101 passed, 1 warning).
- GitHub Actions run 51730639617 passed install, Ruff lint, and pytest on commit 0562ac9b0c4392e97f90145e6f811ebe202c4940 (105 passed, 2 warnings).

## Completed on the current branch
- Typed character, scene, and world models with cross-reference and quest-cycle validation.
- Motion catalog, deterministic motion clips, interpolation, looping, weighted blending, and override/additive animation layers.
- Hierarchical character rigs, deterministic transforms, humanoid rig, attachment sockets, and SVG preview.
- Prop definitions, grip-pose metadata, socket-relative attachments, outfit definitions, and reusable materials.
- Deterministic two-bone inverse kinematics with reach clamping and rig-pose integration.
- Weighted IK constraints blended over animation/base poses, pole-vector bend-side selection, and scene-render integration.
- Global timeline placement, playback speed, crossfades, structured events, and sampling API.
- Multi-character SVG scene composition and preview API.
- Timeline-to-scene frame rendering and deterministic multi-frame SVG sequence rendering.
- Environment primitives, depth-sorted parallax layers, and camera movement through scene state or timeline channels.
- Raster image importer for PNG/JPEG/WebP/GIF with 50 MiB limit, originals, 256px WebP thumbnails, SHA-256, dimensions, tags, provenance, and license metadata.
- Asset API: POST /api/v1/assets; GET /api/v1/assets; GET /api/v1/assets/{asset_id}; GET /api/v1/assets/{asset_id}/thumbnail; GET /api/v1/assets/{asset_id}/file.
- Registry-backed asset references on characters, outfits, materials, props, and environment image shapes. Preview, frame, and sequence APIs reject unknown asset IDs. Material assets render as SVG image patterns clipped to torso polygons and rig-segment strokes; prop assets render as images inside socket-relative transforms. Rig segments now accept registered sprite assets rendered along evaluated bone transforms, including the torso. Segment sprite IDs are checked against the asset registry on scene API requests. Character-level assets remain metadata pending full character-sheet/atlas assignment. Rig segments and props now support validated atlas source regions and normalized pivots. Asset file and thumbnail responses use immutable caching with SHA-256 ETags.

## Next tasks
1. Add cache-aware raster export from deterministic SVG frames.
2. Add raster/video render export adapters after sequence output is stable.
3. Start the autonomous director: story brief parsing, scene decomposition, and provider-agnostic structured generation.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change; verify the exact commit through GitHub Actions.
- Treat AI-generated scene plans as untrusted structured data; never execute model-generated code.
- Preserve manual approval gates.
- Keep PR #2 open unless explicitly asked to merge it.
