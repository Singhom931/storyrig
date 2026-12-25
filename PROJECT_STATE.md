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
- Latest fully verified GitHub Actions run: 51748817764 passed on PR #2 at commit e9575d90d3ab868f05dbf82e92463198f28c166e. The subsequent PNG API changes are awaiting CI run 51748930133.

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
- Registry-backed asset references on characters, outfits, materials, props, and environment image shapes. Preview, frame, and sequence APIs reject unknown asset IDs. Material assets render as SVG image patterns clipped to torso polygons and rig-segment strokes; prop assets render as images inside socket-relative transforms. Rig segments support registered sprite assets along evaluated bone transforms. Segment sprite IDs are checked against the asset registry. Rig segments and props support validated atlas source regions and normalized pivots. Asset responses use immutable caching with SHA-256 ETags.
- Cache-aware SVG-to-PNG rasterization with content-addressed keys, output-dimension isolation, atomic cache writes, and PNG validation.
- POST /api/v1/scenes/preview.png returns a cached PNG preview with ETag and cache-hit metadata. Registered asset URLs are resolved to validated local asset files before rasterization; unknown or missing assets are rejected.

## Next tasks
1. Add bounded ZIP export over deterministic SVG frame sequences, including PNG frames and a manifest; then add FFmpeg video export.
2. Add render-job persistence and progress/status events.
3. Start the autonomous director: story brief parsing, scene decomposition, and provider-agnostic structured generation.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change; verify the exact commit through GitHub Actions.
- Treat AI-generated scene plans as untrusted structured data; never execute model-generated code.
- Preserve manual approval gates.
- Keep PR #2 open unless explicitly asked to merge it.
