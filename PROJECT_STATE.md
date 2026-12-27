# StoryRig project state

Last updated: 2026-12-27

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Active development branch: `main` after PR #129. Latest main commit: `273f4c39c365d030b54a848f5d6e317e8dbea234`; post-merge CI run #1614 is running at the time of this update.
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status

### Latest merged increments (2026-12-27)
- PR #125 merged as `bf0523a00b11d538d9c3664b9ff74e92a1544bea`: bounded WAV preflight now detects a data chunk that ends before its declared frame count, without mistaking bounded inspection of long files for truncation. Exact-head CI #1605 and post-merge main CI #1608 passed.
- PR #126 merged as `7177ceaec8457aedbabcbda1cd2faa9f23edd9e5`: browser audio validation now has explicit job, browser-engine installation, and real-browser test timeouts. Exact-head CI #1606 and post-merge main CI #1607 passed.
- PR #127 merged as `13ab567cd2a0be6aa72c9c5fe3de14e33678e33c`: Studio labels files with truncated WAV payloads using an explicit `TRUNCATED WAV DATA` marker while retaining the advisory warning. Exact-head CI #1609 and post-merge main CI #1610 passed both Python 3.10 and cross-browser audio preview jobs.
- PR #128 merged as `e2918bb65e3cfeec0ed71b2a2003aa502e3632e1`: refreshed this project-state record after PR #127. Exact-head CI #1611 and post-merge main CI #1612 passed both jobs.
- PR #129 merged as `273f4c39c365d030b54a848f5d6e317e8dbea234`: malformed RIFF headers and truncated WAV format chunks now produce unavailable/advisory diagnostics instead of failing production preparation. Regression tests cover incomplete RIFF and format chunks. Exact-head CI #1613 passed both jobs; post-merge main CI #1614 is running.
- These audio diagnostics remain read-only and advisory: they do not modify source media, block review, or bypass the explicit human approval gate.

- PR #123 is merged: bounded WAV preflight now reports the maximum absolute per-channel mean DC offset and advisory warnings at 5% full scale. Exact-head CI #1601 and post-merge main CI #1602 passed both jobs.
- PR #122 is merged as `0887a92a81d47dc31c44f32c77a9c952cd88c105`; exact-head CI #1598 and post-merge main CI #1599 passed both jobs.
- PR #121 is merged: automatic camera framing now includes rotated loose-prop bounds using a rotated-rectangle AABB, with regression coverage at 0°, 30°, 45°, 90°, and 135°. Manual camera overrides and the human approval gate are unchanged.
- PR #120 is merged: real-browser coverage validates long-story audio synchronization at late timeline offsets in Chromium, Firefox, and WebKit.
- PR #119 and PR #118 are merged: Studio displays bounded, read-only WAV quality metrics and advisory silence/clipping warnings without changing the human approval gate.
- M0 foundation is merged.
- PR #2 (character rig and SVG preview) was squash-merged into main: https://github.com/Singhom931/storyrig/pull/2
- PRs #39–#43 and #54–#60, #62–#63 are merged into main. PR #61 was superseded and closed unmerged.
- The production branch includes deterministic approved-story manifests, scene-local timeline extraction, ordered render request planning, and multi-scene MP4 assembly.
- Asynchronous render jobs accept a stored director project ID, verify approval, compile the authoritative production manifest, load persisted scene compositions, validate every scene and registered asset, then queue a multi-scene MP4 through the existing progress/cancellation/download lifecycle.
- Studio now loads and saves versioned scene compositions with the director project, provides a scene selector with independent per-scene layouts and reset-to-starter, and launches approved production MP4 jobs with progress polling and a download link.
- Studio renders multi-clip timelines with editable clip placement, speed, blend weight/mode, per-lane source keyframes, source-aware trimming, source-time splitting, and visual crossfade authoring. Trims and splits interpolate boundary poses and preserve playback timing; crossfades are editable by clip pair and global time range, validated against clip overlap and conflicting transitions. All multi-clip edits participate in undo/redo.
- Character rig, animation, timeline, multi-character scene composition, SVG sequence rendering, world schemas, raster asset import, and weighted IK constraints with pole vectors are implemented.
- The asset API supports multipart upload, list/search, metadata retrieval, thumbnail serving, and original-file download. Scene schemas accept asset references for characters, outfits, materials, props, and image environment shapes; scene APIs validate all referenced IDs against the registry.
- Cancellation, restart-recovery, artifact retention, periodic cleanup, real FFmpeg integration coverage in CI, and local soundtrack mixing for single-scene and approved multi-scene MP4 exports are implemented.

## Completed on the current branch
- Studio-to-production workflow: persistent independently editable project scene compositions, scene selection and reset, optimistic versioning, approval-gated production render launch, job progress polling, and MP4 download link.
- Typed character, scene, and world models with cross-reference and quest-cycle validation.
- Motion catalog, deterministic motion clips, interpolation, looping, weighted blending, and override/additive animation layers.
- Hierarchical character rigs, deterministic transforms, humanoid rig, attachment sockets, and SVG preview.
- Prop definitions, grip-pose metadata, socket-relative attachments, director-driven pickup/release/throw events, frame-time held-prop attachments, outfit definitions, and reusable materials.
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

## Asynchronous render jobs
- Added a SQLite-backed render-job store with durable request payloads, queued/running/completed/failed states, monotonic progress counters, result metadata, bounded recent-job listing, and startup recovery for jobs left running after a process restart.
- Added POST /api/v1/render-jobs for ZIP/MP4 submission, GET /api/v1/render-jobs/{job_id} for status and progress, and GET /api/v1/render-jobs/{job_id}/download for completed artifacts.
- The in-process worker pool allows two concurrent renderers and up to ten accepted in-flight jobs. Queue saturation returns HTTP 503 and rolls back the queued record.
- ZIP and MP4 exporters report per-frame progress; MP4 progress reserves a final unit for FFmpeg encoding so completion is not reported prematurely.
- Configure the SQLite database with STORYRIG_RENDER_JOB_DB and artifact output directory with STORYRIG_RENDER_OUTPUT_ROOT. Both must be on persistent storage in deployments that need restart durability.
- Startup recovery marks stale running jobs failed, preserves persisted cancellation requests as cancelled, and resumes queued jobs. This worker model is intentionally single-process; multiple app processes or hosts need a dedicated queue/worker architecture.
- Added POST /api/v1/render-jobs/{job_id}/cancel. Queued jobs transition immediately to cancelled; running jobs persist a cancellation request and stop cooperatively at frame boundaries.
- ZIP export checks cancellation between frames and removes partial archives. MP4 export checks between frames and monitors FFmpeg with Popen so it can terminate/kill the encoder when cancellation is requested; encoder timeout handling remains bounded.
- Existing SQLite job databases are migrated to add the cancellation flag and cancelled terminal state without discarding job records.
- Completed ZIP/MP4 artifacts expire after seven days by default. Configure `STORYRIG_RENDER_RETENTION_SECONDS`; set it to `0` to disable retention cleanup.
- Expired artifacts are swept during startup and before new render submissions. Cleanup removes the artifact before deleting its completed job record, and skips paths outside the configured output root.
- Downloads are reference-counted under a shared in-process lock. Cleanup cannot remove an artifact while one or more downloads are active; the protection supports concurrent downloads within the documented single-process worker model.
- A lifespan-managed periodic retention sweeper runs every hour by default using `STORYRIG_RENDER_CLEANUP_INTERVAL_SECONDS`; set it to `0` to disable periodic sweeps. Cleanup runs off the event loop, logs failures, and is cancelled cleanly during application shutdown.
- Added an optional real-FFmpeg integration test: it runs when FFmpeg with `libx264` is available and otherwise skips cleanly.

## Autonomous story director (first milestone)
- Added bounded, versioned Pydantic contracts for story briefs and scene drafts, with strict rejection of unknown fields and duplicate identifiers.
- Added a provider-independent `DirectorProvider` protocol and an OpenAI-compatible chat-completions adapter that works with local Ollama-compatible servers and hosted gateways. It requests normalized strict JSON-schema output (all object keys required, no additional properties) and enforces timeout, output-token, and response-byte limits.
- Semantic checks enforce story identity, requested scene count, cast membership, location membership, unique scene IDs, and bounded aggregate duration.
- Provider-supplied approval state is ignored: generated drafts are always forced to `pending_approval`.
- Approved story actions compile into real actor-scoped motion clips on the global timeline. Actions for the same actor are scheduled sequentially within a scene, while different actors can animate concurrently; action events are timestamped at their clip starts. The existing scene-frame renderer applies the namespaced channels to only the matching character rig. Optional absolute scene-space action targets compile into per-actor position tracks that interpolate from the prior position and persist across scene boundaries. The renderer applies those tracks to the correct character and mirrors the rig toward the travel direction; facing changes are stepped at action boundaries rather than interpolated through an unintended backward-facing turn. Actions can also declare prop pickup, release, or throw interactions; the compiler enforces ownership transitions across scenes and emits timestamped prop events. Frame rendering reconstructs held-prop state at any timestamp and attaches registered props to the actor's configured hand socket while held. Throw actions compile independent prop-space position and rotation tracks using configurable initial velocity and a gravity arc; scene previews render free props at their sampled trajectory positions. Props are clamped to the scene ground plane on contact, preventing free props from falling through the floor. Pickup actions can declare a rig-local wrist offset and a named grip-pose ID; the renderer interpolates a two-bone IK reach, moves the loose prop toward the animated hand with smoothstep easing, then applies the selected wrist/finger grip when attaching it at contact. Unknown grip IDs are rejected during frame rendering.
- Deterministic rig-channel motion templates now cover all ten catalog actions (idle, walk, run, jump, wave, point, punch, kick, talk, and fall), scale to each action's duration, and preserve looping behavior for idle/walk/run. Legacy procedural walk-cycle and jump-arc helpers remain available.
- Added `POST /api/v1/director/drafts/generate`, `POST /api/v1/director/drafts/validate`, and `POST /api/v1/director/drafts/approve`. Generation is disabled until `STORYRIG_LLM_MODEL` is configured; approval requires explicit confirmation and compiles approved scenes into existing `ScenePlan` objects.
- Added a SQLite-backed project store with persistent briefs/drafts, versioned updates, immutable approved records, and an append-only event history for creation, revision, and approval.
- Added list/get/create/update/approve/event-history project APIs. Generated drafts are saved automatically; configure `STORYRIG_DIRECTOR_DB` (default `.storyrig/director.sqlite3`) on persistent storage.
- Optimistic version checks prevent stale edits or approvals from overwriting newer revisions. Unapproved drafts cannot be compiled.
- Both approval endpoints now require `STORYRIG_DIRECTOR_APPROVAL_API_KEY` via `X-StoryRig-Approval-Key`; approval is disabled with HTTP 503 if the secret is not configured and rejects missing/incorrect credentials with HTTP 401. Keys are compared using `secrets.compare_digest`; the `approved_by` value remains audit metadata only. This shared-secret guard does not provide per-user identity or role-based authorization.
- Added tests for missing, invalid, and unconfigured keys, plus successful approval with the correct key. Actions run #188 (51754477303) passed the approval-auth milestone: Ruff clean, 185 passed, 1 skipped.
- Added immutable SQLite snapshots for every draft revision, including transactional snapshot writes for create/update/approval and a safe migration that seeds the current revision for existing projects.
- Added revision history, restore-as-new-version, and branch-from-current-or-historical-version operations. Restore uses optimistic version checks and is disabled for approved projects; branches receive a new story ID, independent history, and pending approval state.
- Added portable versioned JSON project exports containing the current draft and full immutable revision history. Imports validate project/revision schemas, contiguous version numbering, matching story IDs, and semantic scene references. Imported approval state is always reset to pending; source audit events are retained as provenance metadata rather than replayed as trusted local events.
- Project listing supports case-insensitive search across story IDs and titles, approval-status filtering, bounded limit/offset pagination, and total matching counts. SQL wildcard characters are treated literally. Portable imports validate project/revision schemas, contiguous version numbering, matching story IDs, and semantic scene references; imported approval state is reset to pending and source audit events remain provenance only.

- Added `/studio`, a browser-based director workspace with searchable/filterable projects, JSON brief/draft editing, optimistic version saves, revision history and restore, branching, package import/export, and approval using the configured shared API key. Approval key is held in page memory only; the page sets a restrictive CSP and anti-framing/nosniff headers.
- Extended the Studio timeline editor with an explicit update-selected-keyframe action; it validates that the selected character/segment/IK target still owns the selected channel before changing its value, and preserves the keyframe timestamp. Added regression coverage.
- Extended the Studio scene scratchpad timeline with segment angle, actor root X/Y, IK target X/Y channels, editable event markers, keyframe removal, scrubbing, and playback through the production `/api/v1/scenes/frame` renderer.
- Added project-associated animation timeline persistence with independent optimistic versions: `GET/PUT /api/v1/director/projects/{story_id}/timeline`. Timelines are stored in the director SQLite database, stale writes return HTTP 409, and approved projects cannot change their timeline.
- Studio now loads a project's timeline when opening it and exposes explicit save/load controls. Timeline data is included in project JSON exports/imports; current-project branches copy the timeline, while historical-revision branches do not copy a potentially mismatched current timeline.
- Project animation timelines now retain immutable, actor-attributed revision snapshots. Added timeline revision listing and restore-as-new-version APIs with optimistic concurrency, approved-project protection, and migration backfill for existing saved timelines.
- Studio now displays timeline revision history with actor/time metadata and supports restoring an earlier timeline as a new version; restores refresh keyframes/events and preserve the manual approval lock.
- Studio timeline edits now support bounded (100-step) local undo/redo for keyframe recording, value edits, deletion, drag moves, event creation/edits/deletion, and duration changes. Loading or restoring a saved project timeline clears the local edit stacks; persisted revision history remains the durable recovery mechanism.
- Timeline validation rejects simultaneous crossfades that share a clip, avoiding ambiguous double participation during sampling.\n- Added validated timeline clip transformation primitives: move a clip on the global timeline, retime playback speed without changing source keyframes, and trim either source-time edge while generating interpolated boundary poses. Every operation rebuilds and validates the timeline, so duration/transition constraints remain enforced. Added a validated clip blend update primitive for weight and override/additive mode; it preserves source animation and revalidates the complete timeline. Added transition create/replace/remove primitives; every edit validates clip references, overlap bounds, and timeline duration.
- Studio exposes start-position, playback-speed, and source-edge trim controls for single clips, plus editable multi-clip lane placement, speed, blend settings, source keyframes, and source-aware trimming. Multi-clip trims interpolate boundary poses and preserve the remaining source-time keyframes; crossfade validation prevents invalid edits. Timeline edits participate in local undo/redo.
- The timeline backend can split a non-looping clip at source time into two independently placed clips, preserving interpolated boundary poses, playback speed, blend settings, and global timing. Splits are rejected when a transition references the clip; transitions must be removed and rebuilt against the new clip IDs. Studio exposes this operation and visual crossfade create/update/remove controls.

## Latest repository verification (2026-12-26)
- PR #2 and the subsequent production milestones are merged. Recent PRs #54–#60 and #62–#63 passed their final pull-request CI runs; main CI is run after each merge. PR #61 was superseded by #62.
- PR #5 implementation head `03e60be8169c24d19660bbc1aea350e4be633fad` passed push run #877 (`51839976672`) and PR run #878 (`51839981330`): Ruff clean; 360 passed, 1 skipped, 90 warnings.
- PR #5 now adds validated local audio tracks to single-scene and approved multi-scene MP4 exports. Production soundtracks are mixed once after scene concatenation, with offsets relative to the whole story. Audio files are constrained to `STORYRIG_AUDIO_ROOT`, checked before job queueing, and encoded as AAC.
- Regression coverage includes audio delay/volume mixing, path traversal and symlink escape rejection, missing-file rejection before queueing, and ZIP/audio incompatibility.
- PR #4's standalone audio branch passed its pull-request CI run #568 (`51807049700`): Ruff clean; 276 passed, 1 skipped. Its branch is based on `main`, so the audio functionality has been ported into PR #5 rather than merging the divergent branch wholesale.
- CI reports 75 Pydantic serializer warnings across director approval-state, sprite mapping, and timeline blend serialization tests; these do not fail the suite and remain a cleanup candidate.
- The new dialogue/TTS contract is validated by the same runs: 324 passed, 1 skipped; no provider dependency or credential was introduced.

## Next tasks
1. Add a local-first TTS adapter behind `SpeechSynthesisProvider`, with generated voice assets written beneath the protected audio root.
2. Add voice catalog and speaker-to-voice assignments, then dialogue preview and Studio editing.
3. Add ducking/side-chain controls, then continue with per-user authorization and a durable multi-process render queue.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change; verify the exact commit through GitHub Actions.
- Treat AI-generated scene plans as untrusted structured data; never execute model-generated code.
- Preserve manual approval gates.
- PR #2 was merged into `main` on 2026-12-25 (merge commit `8980df73d6bc8cd7e68a049076a36ff3802e298c`). Future feature work should use focused branches and pull requests; verify CI on the exact head before merging.


## Dialogue and TTS foundation
- Added bounded `DialogueCue` and `DialogueTrack` models with unique cue IDs, speaker attribution, optional voice IDs, timed line validation, and a 500-cue limit.
- Dialogue audio references accept only safe relative POSIX paths with supported audio extensions; traversal, absolute paths, Windows paths, and unsupported extensions are rejected.
- Added a provider-neutral `SpeechSynthesisRequest` and `SpeechSynthesisProvider` protocol. No vendor SDK, external service, or credential is required by the domain contract.
- Added tests for timing, track bounds, duplicate IDs, path safety, request limits, and a fake provider implementation.
- Not yet implemented: dialogue persistence/API, voice catalog, real TTS adapters, audio generation, Studio editing/preview, and final render integration.


## Versioned dialogue tracks
- Added `DialogueTrackStore` in the shared director SQLite database, with per-project optimistic versions and immutable revision snapshots.
- Added GET/PUT dialogue endpoints, revision listing, and restore-as-new-version endpoint under `/api/v1/director/projects/{story_id}/dialogue`.
- Dialogue tracks can only be edited while the project is pending approval; approved projects return a conflict. Missing projects return 404 and stale versions return 409.
- Added store and API regression tests for persistence across store instances, revision restoration, stale writes, approval lock, missing projects, and invalid tracks.
- Remaining: speaker/voice catalog, real TTS adapter, generated asset registration, audio preview, Studio authoring UI, and mixing dialogue into production MP4.


## Dialogue audio production integration
- Approved production render submissions now load the project's saved dialogue track and compile cues with generated `audio_file` references into story-relative audio tracks.
- Text-only cues are preserved and skipped until audio generation is available; cue audio files are validated under `STORYRIG_AUDIO_ROOT` before a render job is queued.
- At the time this milestone was introduced, combined dialogue, music, and effects were subject to a 16-track cap. That arbitrary cap has since been removed; see the production audio track-cap removal entry below.
- This integrates pre-generated dialogue audio only; local TTS generation, voice catalog, preview, and Studio editing remain outstanding.


## Local dialogue speech synthesis
- Added an optional local eSpeak NG CLI adapter implementing the provider-neutral speech synthesis contract. It invokes the executable without a shell, sends dialogue text through stdin, applies a bounded speaking-rate mapping, enforces a timeout and output-size cap, and accepts only valid WAV output.
- Added POST `/api/v1/director/projects/{story_id}/dialogue/cues/{cue_id}/synthesize`. It checks the expected dialogue version, uses the cue's voice ID or a request override, validates the generated WAV duration against the authored cue window, writes the audio atomically under `STORYRIG_AUDIO_ROOT/dialogue`, and saves the asset reference as a new immutable dialogue revision.
- Configure `STORYRIG_TTS_PROVIDER=espeak-ng` (default) and install the `espeak-ng` executable; `STORYRIG_ESPEAK_NG_PATH` can select a non-PATH executable. No Python TTS package or hosted credential is required.
- Added fake-provider API tests and isolated CLI adapter tests; CI does not require eSpeak NG to be installed.
- Remaining: voice discovery/catalog, preview, batch/async synthesis, Studio dialogue editing, and additional providers.



## Voice discovery and dialogue preview
- Added eSpeak NG voice discovery using the local executable's \`--voices\` output. The parser ignores headers/unrecognized rows, returns stable executable voice IDs plus language, display name, age/gender, and priority metadata, and reports CLI failures as service-unavailable errors.
- Added \`GET /api/v1/dialogue/voices\` for the installed local voice catalog; it does not require a project or expose arbitrary filesystem paths.
- Added \`GET /api/v1/director/projects/{story_id}/dialogue/cues/{cue_id}/audio\` to stream only audio attached to a cue in that project. It checks project, track, cue, and audio existence; resolves paths beneath \`STORYRIG_AUDIO_ROOT\` (including symlink escape protection); selects a media type from the validated extension; and disables caching.
- Added tests for voice parsing, CLI errors, API catalog response, cue audio streaming, and missing audio.
- Remaining: Studio dialogue authoring/editing, asynchronous batch synthesis, additional TTS providers, and audio ducking/side-chain controls.



## Studio dialogue editor
- Added a browser Studio dialogue panel connected to the versioned project dialogue API.
- Users can create, edit, and delete timed dialogue cues with stable cue/speaker IDs, text, start/end timing, and voice IDs; duration and cue windows are validated client-side before persistence.
- The editor loads the local voice catalog into a voice-ID datalist while allowing manual voice IDs when the catalog is unavailable.
- Per-cue synthesis saves the current dialogue track first, uses the returned optimistic version, then stores generated WAV as a new immutable revision. Generated audio can be auditioned directly in Studio using the project/cue preview endpoint.
- Dialogue revision history is visible in Studio and can be restored as a new version. Approved projects keep editing/synthesis controls disabled.
- Added UI regression tests for cue controls, voice catalog, synthesis, preview, and revision restore.
- Remaining: asynchronous batch synthesis, per-scene audio editing, additional TTS providers, and audio ducking/side-chain controls.


## Batch dialogue synthesis
- Added POST `/api/v1/director/projects/{story_id}/dialogue/synthesize-batch` to synthesize up to 25 unsynthesized cues in one request. A caller may supply cue IDs to target a subset; otherwise the first 25 missing-audio cues are selected.
- Each successful cue is written atomically beneath `STORYRIG_AUDIO_ROOT` and saved as its own immutable dialogue revision using optimistic version checks. A failed cue does not discard successful earlier cues; the response includes per-cue synthesized, failed, and skipped outcomes, the latest track/version, and the remaining unsynthesized count.
- Cues without a voice are skipped, existing audio is preserved, duplicate or missing requested IDs are rejected, and approved projects are blocked before synthesis begins.
- Studio now exposes a `Synthesize missing cues` action, applies the current editor values before submission, and refreshes the dialogue track and revision history after the batch.
- Added API and Studio regression tests for partial success, missing voices, stale versions, duplicate IDs, and the batch action.
- Batch work is bounded to 25 cues per request; larger tracks can be processed in successive batches. A durable background batch job remains a future improvement for long-running TTS workloads.


## Speaker voice presets
- Dialogue tracks now persist up to 100 speaker presets, each with a stable speaker ID, optional display name and voice ID, and a bounded default speaking rate. Duplicate speaker IDs and invalid rates are rejected.
- Dialogue cues may persist a cue-level speaking-rate override. Cue-level voice/rate values take precedence over speaker defaults; an explicit synthesis request override takes precedence over both.
- Single-cue and batch synthesis resolve voice/rate from request overrides, then cue overrides, then speaker defaults, and finally the neutral rate of 1.0. Existing dialogue JSON without a speakers list remains valid.
- Studio can add/update speaker presets, displays the saved roster, pre-fills cue defaults when a speaker is selected, and retains cue-level overrides.
- Regression coverage verifies model bounds, legacy-track compatibility, preset resolution, cue override precedence, and Studio controls.


## Durable background dialogue synthesis
- Added a separate SQLite-backed dialogue synthesis job store with queued/running/completed/failed states, persisted request/result payloads, per-cue progress, timestamps, and restart recovery.
- Added project-scoped endpoints:
  - `POST /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs` returns 202 and a durable job ID.
  - `GET /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs` lists recent jobs for reconnecting after closing Studio.
  - `GET /api/v1/director/projects/{story_id}/dialogue/synthesis-jobs/{job_id}` reports status, progress, result, and errors.
- The worker reuses the existing version-safe batch synthesis path, so each generated cue remains its own immutable dialogue revision and partial failures do not discard successes.
- Jobs run in a bounded two-worker executor. Queued work is resumed at application startup; jobs interrupted while running are marked failed with a recoverable message rather than silently replayed against a possibly changed dialogue version.
- Added durable cancellation requests: queued jobs cancel immediately; running jobs stop between cues and immediately after an in-flight provider call returns. Already committed cue revisions remain intact, and cancelled jobs remain visible in job history. Restart recovery preserves cancellation as a cancelled terminal state.
- Studio now submits background jobs, polls progress, displays recent jobs, and can resume monitoring a queued/running job after reloading the project.
- The synchronous batch endpoint remains available for direct API clients. The durable job endpoint is the preferred path for long-running Studio batches.
- Cancellation is cooperative: an in-flight TTS provider call is not forcibly terminated, but its output is discarded if cancellation was requested before the cue is committed.


## Dialogue-aware audio ducking
- Audio tracks now declare a role: dialogue, music, or effects. Legacy tracks default to effects, preserving their previous mixing behavior.
- Music tracks may opt into side-chain compression settings (threshold, ratio, attack, release). When dialogue tracks are present, FFmpeg derives a side-chain bus from the delayed/volume-adjusted dialogue and ducks configured music tracks automatically.
- The same filter-graph builder is used by single-scene MP4 exports and approved multi-scene production exports, where the full-story mix still happens after scene concatenation.
- Dialogue cue audio is tagged as dialogue during production-track compilation. Existing audio tracks without roles or ducking settings remain unchanged.
- Regression tests cover filter graph construction, invalid role/config combinations, and production-level side-chain wiring.
- Remaining: visual Studio controls for authoring track roles and ducking settings, audio waveform editing, and richer per-track automation.


## Studio production audio controls
- Added a session-local production audio mixer to Studio for authored full-story soundtrack tracks.
- Users can add, edit, remove, and assign dialogue/music/effects roles; set project-relative file path, story start offset, and volume; and configure music side-chain threshold, ratio, attack, and release.
- Production render submission now sends the authored audio track list to the existing approval-gated job API. Generated dialogue audio continues to be compiled automatically and shares the 16-track limit.
- The editor validates safe relative paths and numeric bounds client-side; the API remains authoritative for file existence, audio-root confinement, model validation, and the combined track limit.
- Audio track edits are session-local until a production render is submitted; waveform editing and persistent per-project audio mix manifests remain future work.


## Persistent production audio mixes
- Added a versioned, project-scoped production audio mix store sharing the director database and optimistic concurrency model.
- Studio can save and reload soundtrack tracks before project approval; approved projects lock audio mix changes.
- Production render submissions now use the saved project mix by default, while explicit API-supplied audio tracks remain supported as an override. Generated dialogue audio is still merged into the final track list and validated against the combined 16-track cap.
- Mix revisions record actor and timestamp. Audio file existence and STORYRIG_AUDIO_ROOT confinement remain enforced at render submission.



## Latest production milestone (2026-12-26)
- PR #39 enforces the persisted director-project approval state immediately before the production MP4 handoff.
- PR #40 verifies workflow preparation, the approval gate, render-job lifecycle, and artifact download.
- PR #41 adds real FFmpeg/ffprobe validation, correct half-open playback frame intervals, and FFmpeg installation in the CI matrix.
- PR #42 verifies the complete approved-story workflow with the real background render worker: two scenes, generated soundtrack/effects, human approval, H.264/AAC MP4 assembly, download, duration/frame-count checks, and scene-order validation.
- Render-job progress now counts encoded playback frames rather than timeline-only endpoint samples. This applies to both single-scene and multi-scene MP4 jobs.
- Production jobs use `STORYRIG_PRODUCTION_MAX_TOTAL_PIXELS` (300,000,000 by default), preflight the budget before queueing, persist the accepted budget, and pass it to the worker. This default supports a two-scene, 12-second 720p composition (265,420,800 encoded pixels); raise it deliberately for longer or higher-resolution projects.
- The CI matrix installs FFmpeg and ffprobe is used to validate real MP4 artifacts. PR #43 and post-merge main CI both passed on Python 3.10 and 3.11 with 530 tests on each runtime.

## Next tasks
1. Add render profiles and resolution/frame-rate controls so longer stories can trade output quality against render time and pixel budget.
2. Expand director-driven blocking and registered motion coverage so characters perform more of the authored story actions across scene transitions.
3. Add production quality checks for missing/blank frames, audio gaps/clipping, and output continuity before marking a render complete.


## Production media quality reporting (2026-12-26)
- PR #57 merged as `23103bfbafd31a7842663aeb63f24da8a582226e`; production MP4 exports now run FFmpeg decode analysis for sustained black frames, sustained silence, and near-clipping audio peaks. Creative black/silence findings are warnings; decode failures remain fatal.
- Follow-up work persists allowlisted render result metadata (scene/frame counts, dimensions, frame rate, duration, and quality report) in the render-job SQLite store, exposes it through the render-job API, and displays the quality summary and warnings in Studio after an approved production render completes.
- The result metadata schema is migrated additively for existing render-job databases; old jobs retain a null result payload.
- Human approval remains mandatory before production rendering.


## Real production MP4 integration coverage (2026-12-26)
- Expanded the real FFmpeg/ffprobe integration test from a two-second/two-scene smoke test to a 30-second, three-scene H.264/AAC export at 320×180 and 12 fps.
- The test validates the assembled duration, 360 encoded frames, frame rate, stream codecs, and the production media-quality report, including no clipping or warnings for the clean fixture.
- The test uses an explicitly approved fixture draft; production workflow approval remains a separate required human action.



## Stable character identity in autonomous compositions (2026-12-26)
- Procedural scene composition now derives each character's skin palette entry from a stable hash of its character ID rather than its position in the scene cast list.
- Reordering characters or changing which characters appear in a scene no longer changes the generated appearance of recurring characters.
- Added a regression test that compares full character definitions across scenes with reversed cast order.
- Human approval remains mandatory before production rendering.


## Director action output normalization (2026-12-26)
- Story director output is normalized before strict draft validation when it combines mutually exclusive target fields or uses a pickup reach target on another action type.
- Character targets take precedence over simultaneous absolute positions; handover reach coordinates are mapped to the dedicated handover field; unrelated reach targets are removed.
- Both director provider prompts now state these action constraints explicitly.
- Regression tests cover character targeting, handovers, invalid reach targets, and preserving valid pickup targets. Unknown fields and unrelated schema violations remain rejected.
- Human approval remains mandatory.




## Director-authored scene blocking (2026-12-26)
- Autonomous starter compositions now use each scene's validated `starting_positions` and `starting_facings` instead of always placing characters in a generic evenly spaced formation.
- Characters without authored blocking retain the existing deterministic layout and facing fallback; recurring identity and manual scene compositions remain unchanged.
- Regression tests cover explicit multi-character staging and mixed explicit/default blocking.
- Human approval remains mandatory before production rendering.


## Director-authored scene blocking (2026-12-26)
- PR #63 merged as `8eaee13f34c8ec3a673ea9975ede19274f8b701d`.
- Autonomous starter compositions now honor per-character `starting_positions` and `starting_facings` from the director draft, retaining deterministic fallbacks for unspecified characters.
- Regression tests cover explicit blocking, mixed explicit/default blocking, and facing consistency with the production timeline.
- PR #63 Actions run #1409 passed on exact head `f69ded8170f1bff43023ff67c880b36d91558e0d`; post-merge main run #1410 is being verified.
- Human approval remains mandatory before rendering.

## Director scene-blocking generation guidance (in progress)
- PR #64 asks both OpenAI-compatible and ChatGPT-web director providers to author deliberate per-character starting positions and facings in the 1280×720 scene coordinate space.
- Prompt guidance requests distinct, readable positions, a standing baseline, in-frame placement, and facings toward the story focus.
- Tests assert that both provider prompts contain the guidance; the deterministic composition fallback remains available for older drafts and providers.
- This is prompt guidance, not a replacement for schema validation or human review.

## Next production priorities
1. Improve director-generated scene composition and staging quality while preserving manually edited layouts.
2. Expand automated end-to-end validation from technical MP4 encoding to a genuinely authored multi-scene story with characters, dialogue, props, music, and effects.
3. Continue improving asset selection, visual continuity, and final-render quality reporting.
4. Keep production rendering behind explicit human approval.

## Unified full-story timeline foundation (in progress)
- Added a read-only story-time index that maps scene-relative director dialogue onto one cumulative story clock while retaining project-relative dialogue cues, animation clip/event timestamps, and production-audio offsets.
- Added a project API endpoint at `GET /api/v1/director/projects/{story_id}/story-timeline` that returns scene boundaries, coordinated media lanes, and the independent version numbers used to build the view.
- Added a Studio full-story timeline overview with a global scrubber and scene/dialogue/animation/event/production-audio lanes. Scrubbing selects the corresponding scene and displays scene-local time; it does not mutate saved project data.
- The current increment deliberately leaves frame-accurate cross-scene animation rendering and synchronized audio playback for the next step. Existing scene animation controls remain the frame-rendering path.
- Regression coverage added for scene offsets, exact scene-boundary mapping, mixed project/scene dialogue, production-audio trim offsets, animation markers, API behavior, and Studio integration.
- Human approval remains mandatory and this read-only endpoint does not change project approval state.


## Global timeline frame preview (in progress)
- PR #79 merged the read-only full-story timeline index and Studio overview.
- The next increment connects the global scrubber to the existing scene-frame renderer using the project's full animation timeline and the selected scene composition.
- The preview timeline is extended to cover the full cumulative scene duration without changing saved animation data; projects without an authored timeline receive an empty, non-mutating preview timeline.
- Scrubbing renders a scene-local composition at the global story timestamp and refreshes the camera-world viewport. This remains preview-only: it does not approve a draft, save edits, or start production rendering.


## Synchronized story preview playback (in progress)
- Added Studio play/pause controls to drive the global story clock continuously and render scene frames while playback advances.
- Browser preview synchronizes generated dialogue cue audio and production audio mix tracks to global story time, honoring track volume, source trim offsets, and cue/track start/end windows.
- Playback is preview-only and does not save scene edits, produce an MP4, or change the human approval state.
- Follow-up validation should focus on real browser playback latency, audio drift under slow frame rendering, and scene transitions in long stories.


## Temporal camera follow (merged; validation continuing)
- PR #82 merged frame-to-frame camera state into scene-frame preview requests and responses.
- Automatic camera follow supports time-based exponential smoothing and a configurable center dead zone, while preserving the manual camera override.
- Studio timeline preview carries camera state between consecutive frames and resets it on seeks or scene changes.
- PR #83 adds regression coverage for frame-cadence invariance and stale-camera reset behavior. The feature remains preview-only and does not mutate saved scene composition.
- PR #84 adds safe zoom-out behavior: camera widening is immediate when the cast spreads, while zoom-in remains eased during regrouping.
- PR #85 adds camera-center containment during cast expansion: when zoom-out is required, the camera recenters on the complete cast bounds instead of easing from a stale center.
- Remaining validation: rapid multi-character crossings, abrupt cuts, and real browser playback under variable frame cadence.

## Production preparation concurrency guard (merged in PR #87)
- PR #87 merged the atomic SQLite claim for queued production workflows before project preparation.
- A second worker cannot claim the same workflow or another preparation for the same story while one is active; unrelated stories can prepare concurrently.
- This prevents duplicate workers from racing on versioned scene/audio stores and causing stale-version failures.
- The claim is durable across processes and releases naturally when the workflow reaches its next state; interrupted preparations remain recoverable through the existing startup recovery path.

## Rapid cast-crossing camera regression (revalidated)
- Rebased the opposing-character crossing containment test onto the production-preparation concurrency fix.
- The test verifies each character's complete bounds remain within the computed camera viewport across five timeline samples while carrying camera state forward.
- The accompanying production-workflow fixture now uses a unique story ID to avoid cross-test interference from shared workflow executors.
- Preview/test-only coverage; no saved composition or approval-state changes.


## Full-story preview camera continuity (in progress)
- The global Studio story-preview path now carries the previous camera state and story timestamp between rendered frames, allowing the existing time-based camera follow smoothing to operate during full-story playback rather than resetting on every frame.
- Camera state resets on the first preview frame, when the selected scene changes (an abrupt scene cut), and when the user seeks backward. This prevents camera state from leaking across unrelated scene compositions or reverse seeks.
- The preview remains non-persistent: no saved scene composition, timeline, draft, or approval status is modified. Production rendering remains behind the explicit human approval gate.
- Added Studio integration regression coverage for camera-state carry-forward and reset conditions. Browser-level timing/audio-drift validation remains outstanding.


## Story preview reload race guard (2026-12-26)
- Timeline reload now increments the preview seek sequence before resetting camera state and fetching the new timeline. Any older in-flight scene-frame response is ignored instead of replacing the newly loaded preview or restoring stale camera state.
- Regression coverage asserts the invalidation happens before camera reset. This is preview-only and does not modify saved scenes, timeline data, drafts, or approval state.


## Concurrent story timeline reload guard (2026-12-26)
- Full-story timeline reloads now use a monotonically increasing load sequence. Only the latest request may replace timeline data, display an error, or re-enable the reload control.
- Older in-flight fetches are ignored when a newer reload has started, preventing out-of-order responses from restoring stale story timelines.
- Regression coverage verifies stale success/error responses and stale cleanup cannot override the latest load. Preview-only; saved project data and approval state are unchanged.

## Story preview pause race guard (2026-12-26)
- Pausing full-story preview now invalidates any in-flight scene-frame request. A late response from a render started before pause cannot replace the frame shown after playback has stopped.
- This also protects the final frame when playback reaches the end while a slower render is still pending. Preview-only; no saved scene, timeline, draft, or approval state is changed.


## Studio playback runtime contract tests (2026-12-26)
- Added a dependency-free Node.js 20 test harness that executes the actual playback functions extracted from the Studio page script against controllable HTMLAudioElement fakes.
- Coverage checks story-time media mapping, dialogue and production-audio active windows, source-trim offsets, per-track volume, seek-drift tolerance, pause behavior, and the independence of the global story clock from a busy scene-frame renderer.
- CI now runs these JavaScript runtime tests alongside the Python suite. This is deterministic runtime contract coverage, not a substitute for real-browser codec/autoplay/audio-device testing; browser-level latency and long-story drift validation remains open.
- The tests and CI wiring do not alter saved stories, production output, or the explicit human approval gate.


## Real-browser Story Studio audio preview test (2026-12-26)
- Added an isolated Chromium CI job that loads the actual `storyPlaybackPlayer` and `syncStoryPlaybackAudio` functions extracted from the Studio page.
- The browser test uses a generated PCM WAV fixture and a real HTMLAudioElement to exercise user-initiated playback, media readiness/decoding, source-trim positioning, track volume, drift correction, and the exclusive end boundary.
- The existing dependency-free Node.js tests remain the fast playback-logic contract suite. The Chromium job is a first browser-level media test, not a full long-story audiovisual drift benchmark or production-render test.
- This test does not write story data or alter the human approval gate.


## Browser playback clock drift sampling (2026-12-27)
- Extended the real Chromium audio preview test to sample a moving story clock over a 1.5-second playback interval while dialogue and music overlap.
- The test measures music media-time drift against the advancing story clock, asserts the existing 280 ms correction tolerance is maintained, and verifies dialogue can end independently while music continues.
- This is a short deterministic browser regression check, not a full-length audiovisual benchmark or a substitute for listening tests across browsers and devices.
- Test-only preview coverage; no saved story data, production renders, or approval state are modified.


## Audio clock under delayed scene-frame rendering (2026-12-27)
- Added a real Chromium regression test around the production storyPlaybackTick, storyPlaybackPlayer, and syncStoryPlaybackAudio functions.
- The test holds the scene-frame request unresolved while checking that the global story position advances and real HTMLAudioElement playback continues.
- This isolates the preview clock/audio path from slow frame rendering; it does not benchmark full-story video throughput or validate physical audio output across devices.
- Test-only coverage; no saved story, production render, or approval state is changed.



## Long frame-stall audiovisual preview regression (2026-12-27)
- Extended real Chromium coverage to hold one production scene-frame request unresolved for 2.2 seconds while the Studio's 50 ms playback timer continues.
- The test checks that the global story clock and real music HTMLAudioElement continue advancing, media time remains within 350 ms of the story-time offset, and no duplicate frame requests are issued while the renderer is busy.
- This is a deterministic browser regression under a simulated stalled frame request, not a full-length audiovisual benchmark or cross-device listening test.
- Test-only preview coverage; no saved story, production render, or approval state is changed.


## Studio scene-selection race guard (2026-12-27)
- Rapid full-story scrubbing or manual scene changes can overlap asynchronous starter-layout and scene-preview requests.
- Studio scene selection now uses a monotonically increasing request sequence. Only the latest selection may install a starter layout, update the selected-scene control, or commit a rendered preview; late preview responses are ignored.
- Added Node.js concurrency regressions for out-of-order starter responses and stale scene-preview completion, plus a Python Studio integration assertion.
- This protects preview/UI state only. It does not alter saved scenes, story timelines, production renders, or the human approval gate.



## Long-story A/V synchronization regression (2026-12-27)
- Extended the real Chromium playback-stall regression from a 2.2-second observation to a six-second sustained frame-render stall.
- Samples the real audio element against the advancing Studio story clock throughout the stall and asserts maximum drift remains below 400 ms.
- Confirms the story clock and audio continue advancing while the original frame request remains pending, with no duplicate frame requests.
- Test/documentation-only; production rendering and its human approval gate are unchanged.



## Full-story audio continuity across scene cuts (2026-12-27)
- Added a real Chromium regression that runs the Studio story clock across an exact two-scene boundary using the actual `storyPlaybackTick`, `syncStoryPlaybackAudio`, and `seekStoryTimeline` functions.
- Verifies an active music HTMLAudioElement keeps playing and advances continuously after the scene changes.
- Verifies camera state is reset for the new scene at the cut, without pausing or restarting the soundtrack.
- Browser-test/documentation-only; no saved story, production output, or approval state changes.


## Studio keyboard accessibility baseline (2026-12-27)
- Added a visible-on-focus skip link to bypass the project sidebar and jump directly to the main editing workspace.
- Added a consistent high-visibility keyboard focus outline for interactive controls.
- Respects the operating system's reduced-motion preference by minimizing animation and transition durations and disabling smooth scrolling.
- Accessibility-only Studio presentation changes; no project data, timeline, production output, or approval state is modified.



## Studio form-control accessible names (2026-12-27)
- Added explicit accessible names to the project search, approval-status filter, JSON package import, and story brief/draft editors.
- Added Studio HTML regression coverage for all five controls so their purpose is exposed to assistive technology independently of visual placement.
- Accessibility-only markup and test changes; no project data, timeline, production output, or approval state is modified.


## Studio project pagination accessibility (2026-12-27)
- Added explicit accessible names to the icon-only previous/next project pagination controls.
- Added Studio HTML regression coverage for both navigation controls.
- Accessibility-only markup and test changes; no project data, timeline, production output, or approval state is modified.


## Keyboard-operable scene stage handles (2026-12-27)
- Character and inverse-kinematics target handles in the scene stage can be moved with the arrow keys; hold Shift for larger 10-unit steps.
- Movement is constrained to the existing scene/IK coordinate bounds, updates the editable scene model, and refreshes the scene preview while restoring keyboard focus to the moved handle.
- Keyboard preview requests use the existing scene-selection sequence guard so stale responses cannot replace a newer edit.
- This improves scene-composition accessibility; edits remain in the normal unsaved composition state until the user explicitly saves scenes. Production rendering remains approval-gated.


## Keyboard-operable environment stage handles (2026-12-27)
- Environment vector-shape and image-layer markers can be moved with the arrow keys; Shift+Arrow moves in 10-unit increments.
- Movement respects scene bounds (including ellipse radii), updates the unsaved scene composition, refreshes the preview, and restores focus to the same handle.
- Preview refreshes use the scene-selection sequence guard so stale responses cannot overwrite a newer composition.
- Added Studio HTML regression coverage. Scene edits still require an explicit save, and production rendering remains behind human approval.


## Keyboard-operable environment resize handles (2026-12-27)
- The selected environment image and vector-shape resize handles can be adjusted with arrow keys; Shift+Arrow applies 10-unit increments.
- Resizing respects scene-edge limits for rectangles/images and ellipse radii, updates the unsaved composition, refreshes the preview, and restores focus to the corresponding resize handle.
- Preview requests retain the scene-selection sequence guard; saving and production rendering remain explicit separate actions.


## Specific accessible names for environment stage handles (2026-12-27)
- Environment shape move handles announce the shape type and its one-based position in the shape list, rather than only saying rectangle or ellipse.
- Resize handles identify the exact image layer or vector shape they resize; image move handles retain the layer ID in their accessible name.
- Added Studio HTML regression coverage for all dynamic names. This is a presentation/accessibility-only change and does not modify scene data or production approval state.


## Bounded environment pointer dragging (2026-12-27)
- Dragging image layers and vector shapes now constrains their position to the scene bounds, matching keyboard movement behavior.
- Rectangles and image layers are clamped by their top-left corner and dimensions; ellipses are clamped by their center and radii.
- Added Studio regression coverage for both pointer-drag paths and their geometry-specific bounds. Scene edits remain unsaved until explicitly saved; production approval is unchanged.


## Environment position geometry regression (2026-12-27)
- Added executable Node.js tests for the Studio's actual environment-position clamp helper.
- Verifies rectangle and image top-left coordinates respect scene dimensions and object sizes, while ellipse centers respect both radii at every edge.
- This supplements the existing pointer-handler integration assertions with direct runtime checks of the geometry calculation; no project data or production approval state is changed.


## Bounded environment pointer resizing (2026-12-27)
- Pointer-based environment resize now shares the same scene-bound size calculation as keyboard resizing.
- Rectangles and images cannot grow beyond the right/bottom scene edges; ellipses cannot grow beyond the nearest horizontal/vertical edge from their center.
- Added executable Node.js coverage for maximum dimensions and the minimum one-unit size across all three geometry cases. Changes remain unsaved until explicitly saved; production approval remains unchanged.


## Bounded numeric environment edits (2026-12-27)
- Applying exact position and dimension values to image layers and vector shapes now normalizes the complete geometry to the scene bounds, consistent with pointer and keyboard edits.
- Rectangles and images are kept fully inside the scene; ellipse centers and radii are constrained so the full ellipse remains visible.
- Added executable Node.js geometry tests and Studio HTML integration assertions. Edits remain unsaved until explicitly saved; production approval remains unchanged.

## Cross-browser audiovisual preview validation (in progress)
- Expanded the real-browser Story Studio playback regression suite to run against Chromium, Firefox, and WebKit using the same production Studio functions and generated WAV fixtures.
- CI installs all three browser engines and runs the existing audio-start, track timing/drift, long frame-stall, and scene-cut continuity checks in each engine.
- This validates browser-engine behavior in CI; it does not replace testing on physical devices, operating-system audio stacks, or a full-length production render.

## Keyboard-accessible timeline marker editing
- Animation keyframes and event markers can be moved with Left/Right arrow keys in 0.05-second increments; holding Shift moves by one second.
- Keyboard movement respects the timeline duration, updates the visible marker and editor state, and records each adjustment in the existing undo history.
- Added Studio HTML integration coverage for both marker types. Pointer dragging remains available.


## Production WAV signal-quality preflight (2026-12-27)
- The final production-preparation audio check now inspects referenced WAV files without modifying them, reporting duration, channels, sample rate, peak, RMS, and clipped-sample ratio.
- Near-silent and potentially clipped files produce advisory warnings in the workflow stage diagnostics; they do not block the approval review or silently alter source audio.
- Compressed audio formats retain existing safe-path and file-existence validation and are explicitly excluded from PCM signal metrics.


## TypeScript Studio API milestone (2026-12-27)
- PR #142 merged as `ca01d575bf433428c0dc778adba23c06782e6376`: the TypeScript client now has typed scene-composition documents, scene-starter loading, and version-aware missing-scene auto-composition. Auto-compose preserves existing layouts by default and remains restricted by the backend to pending-approval stories. Exact-head CI #1654 and post-merge main CI #1655 passed both Python 3.10 and cross-browser jobs.
- The API foundation remains non-mutating from the new browser project list; approval and production controls stay in the existing Studio.


## TypeScript Scene Studio milestone (2026-12-27)
- PR #143 merged as `5281cb8ccb1464195cb2be8e82152d851c548e45`: the read-only project browser can inspect saved scene compositions and request renderer-backed SVG previews. Exact-head CI #1659 passed both jobs.
- The next TypeScript Studio slice is a separate `/scene-studio` workspace for pending-approval projects. It edits character scene-space X/Y placement and layer order, previews through the existing SVG renderer, and saves all locally edited scene compositions with optimistic version checks.
- The legacy `/studio` remains the full scene, timeline, dialogue, approval, and production workspace. This incremental editor does not change or bypass the human approval gate.


## TypeScript Scene Studio editor (2026-12-27)
- PR #144 merged as `a0360b08762a93894164e43a369bf3c654457401`: the new `/scene-studio` workspace edits pending-approval character placement, previews scenes through the renderer, and saves scene maps with optimistic versions. It retains local edits across scene switching and prompts before discarding them. Exact-head CI #1672 and post-merge main CI #1673 passed both jobs.
- PR #145 merged: camera-aware drag handles overlay the rendered preview and map pointer positions through the renderer's world-space camera viewport.


## Camera-aware Scene Studio manipulation (2026-12-27)
- PR #145 merged as `27d4d9503054c0c874450722ecc5ab53a67d3f32`: scene preview responses now expose validated camera viewport bounds, and the TypeScript Scene Studio overlays draggable character handles. Pointer positions are mapped into scene-world coordinates, numeric controls stay synchronized, and the user can save with existing optimistic version checks. Exact-head CI #1678 passed both jobs, including 20 browser tests.
- PR #146 merged as `71fac0c867a1a2be9238af20b33480228fdaafb7`: focused character handles support 10-unit arrow-key movement and 50-unit Shift+Arrow movement, keep numeric controls synchronized, and retain focus after preview refresh. Exact-head CI #1682 passed both jobs, including 20 browser tests.
- Next scene-editing increment: expose renderer-supported character facing and mouth-expression controls in the TypeScript Scene Studio.


## Unbounded production audio track count (2026-12-27)
- Removed the arbitrary 16-track cap from authored music/effects, generated dialogue cues, persisted audio mixes, production render submissions, and the Studio editor.
- FFmpeg's generated mix graph now receives every validated track. Existing file-root confinement, per-track schema validation, output-size and render-time limits, worker concurrency, and approval-gated production submission remain in force.
- Added regression coverage proving dialogue compilation and persistent audio mixes accept more than 16 tracks. The number of tracks is no longer a product-level rejection criterion.


## Character facing and mouth expression controls (2026-12-27)
- PR #147 is being rebased onto the current main line: the TypeScript Scene Studio adds per-character facing direction and bounded mouth-open, mouth-round, and mouth-width controls. These values use the existing renderer model, remain local until save, and are covered by browser persistence tests.
