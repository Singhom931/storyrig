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
- Latest fully green baseline before render-job changes: 1648bacd89213b734a374f0c83255b61834ada5a (Actions run 51749748291 passed). Render-job store commits are in progress; the first CI attempt found and fixed a Ruff import-order issue. Latest source commit: cdb7eafd410e99188faaec7e64f97ff7f45c33ad; its CI result is pending.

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
- POST /api/v1/scenes/render.zip exports bounded PNG timeline frames and manifest.json with frame timestamps, timeline events, and SHA-256 checksums. Registered image assets are resolved through the asset registry before rasterization; export defaults to a 256 MiB cap.
- POST /api/v1/scenes/render.mp4 encodes the deterministic PNG timeline to H.264 MP4 via local FFmpeg. It uses yuv420p output, pads odd dimensions to even dimensions, caps output size (512 MiB default), caps total raster pixels (120 million default), and enforces a 900-second encoder timeout. FFmpeg remains an optional system dependency.

## Render-job foundation
- Added a SQLite-backed render-job store with durable request payloads, queued/running/completed/failed states, monotonic progress counters, result metadata, bounded recent-job listing, and startup recovery for jobs left running after a process restart.
- The store opens a fresh SQLite connection per operation and closes it reliably; the database path is configurable by the caller and must point to persistent storage.
- This is a storage foundation only: public job endpoints, worker scheduling, live progress reporting from the exporters, cancellation, and artifact retention/cleanup are not yet connected.

## Next tasks
1. Integrate the durable store with API submission/status/download endpoints and a bounded background worker; add cooperative cancellation and retention cleanup only when the worker can enforce them safely.
2. Start the autonomous director: story brief parsing, scene decomposition, and provider-agnostic structured generation.
3. Add an integration test against a real FFmpeg binary in an optional CI job when the encoder is available.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change; verify the exact commit through GitHub Actions.
- Treat AI-generated scene plans as untrusted structured data; never execute model-generated code.
- Preserve manual approval gates.
- Keep PR #2 open unless explicitly asked to merge it.
