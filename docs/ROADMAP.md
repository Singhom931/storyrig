# Roadmap

## M0 — Foundation
- [x] Python package and typed domain model
- [x] Motion vocabulary and deterministic sampling primitives
- [x] SVG geometric character preview
- [x] FastAPI health, catalog, and scene-validation endpoints
- [x] Initial tests and CI workflow
- [x] Full character rig and attachment sockets

## M1 — Character and motion system
- [x] Rig hierarchy, deterministic joint transforms, attachment sockets, and SVG preview
- [x] Time-based motion clips, interpolation, looping, blending, and animation layers
- [x] Animation-channel to rig-pose mapping and animation sampling API
- [x] Prop definitions, socket-relative attachments, and grip-pose preview
- [x] Reusable outfit and material definitions
- [x] Stable geometric character identity options for face shape, hairstyle, eye and hair color, and clothing silhouette/palette
- [x] SQLite-backed reusable character library with search, version-checked edits, and deletion API
- [x] Scene Studio character-library workflow to search saved designs, save new designs from scene characters, and apply designs to pending scenes while preserving actor IDs
- [x] Standalone character design authoring/editing with version-checked updates and a live visual guide
- [x] Versioned SQLite-backed reusable prop library API with search, version-checked edits, and deletion
- [x] Standalone prop authoring/editing workspace with version-checked updates, sprite metadata editing, and live shape preview
- [x] Versioned SQLite-backed reusable scene-template API for self-contained scene compositions
- [x] Standalone scene-template authoring workspace with validated renderer preview and version-checked CRUD
- [x] Explicit Scene Studio scene-template application for environment/props/camera and ID-matched actor placement, preserving story character definitions and rigs
- [x] Deterministic two-bone IK solver and rig-pose integration
- [x] Weighted IK constraints, shortest-angle blending, and pole-vector controls
- [x] Global timeline placement, playback speed, crossfades, and structured events
- [x] Multi-character SVG scene composition and preview API
- [x] Timeline-to-scene pose application and single-frame SVG rendering
- [x] Story-director action compilation into actor-scoped timeline clips, with per-actor sequential scheduling and multi-character frame rendering
- [x] Absolute action-target travel, per-actor position continuity across scenes, and automatic facing direction in the SVG renderer
- [x] Director prop pickup/release/throw state events with actor ownership checks and frame-time hand attachment for held props
- [x] Ballistic throw trajectories with independent prop position/rotation tracks and free-prop SVG rendering
- [x] Timed pickup reach targets with interpolated two-bone IK, eased loose-prop travel, named grip-pose selection, and contact-time attachment

## M2 — World and asset pipeline (current)
- [x] World, region, location, interior, NPC, quest, and interactable schemas with cross-reference and quest-cycle validation
- [x] Raster asset importer with thumbnails, tags, SHA-256 hashes, and provenance
- [x] Per-asset license and attribution records
- [x] Multipart upload, asset registry/list/search, metadata, thumbnail, and original-file API
- [x] Side-view environment primitives and depth-sorted parallax layers
- [x] Camera movement via scene camera position and camera.x timeline channel
- [x] Registry-backed asset references for characters, outfits, materials, props, and image environment shapes
- [x] SVG material textures clipped to rig geometry and socket-transformed prop image sprites
- [x] Rig-segment sprite mapping that follows evaluated bone transforms
- [x] Atlas source-region crops and normalized sprite pivots for rig segments and props
- [x] Immutable asset response caching with SHA-256 ETags

## M3 — Autonomous director
- [x] Deterministic story-text parsing into editable scene beats with character/location hints and review notes
- [x] Provider-agnostic structured generation interface
- [x] Deterministic continuity reports for invalid references, unused cast/locations, and character re-entry gaps
- [x] Draft preview and human approval gates

## M4 — Studio and production
- [x] Browser-based director project studio with search, editing, revision restore, branching, import/export, and approval
- [x] Scene composition scratchpad with rigged starter characters, live SVG preview, draggable character placement, coordinate/layer controls, and per-segment angle offsets and draggable two-bone hand IK targets
- [x] Deterministic automatic scene composition for missing story scenes, preserving hand-authored layouts and the human approval gate
- [x] Validated scene-environment directives for biome, time of day, weather, and lighting, applied to deterministic palettes and procedural atmosphere
- [x] Durable SQLite-backed production preparation workflows with stage progress, missing-scene composition, audio preflight, human approval gate, automatic MP4 handoff, retry, and restart recovery
- [x] Automatic dialogue writing and TTS generation during production preparation
- [x] Original deterministic procedural soundtrack generation with scene-specific harmony, adaptive instrumentation, smooth crossfades, recurring character leitmotifs, preservation of manual music, and dialogue ducking
- [x] Deterministic scene-synchronized ambience and procedural action effects with surface-aware footsteps, material-specific prop interactions, stereo action panning, and manual effects-track preservation
- [x] Continuous movement-aware stereo footsteps that interpolate along each actor's authored scene-space path and preserve position across sequential actions
- [x] Explicit physical materials for registered props, listener-relative distance attenuation, and environment-dependent procedural reverb
- [x] End-to-end approved-story production workflow through real FFmpeg multi-scene MP4 assembly and artifact download, retaining the persisted human approval gate
- [ ] Richer AI-directed dialogue/audio preparation and production quality checks

- [x] Non-destructive WAV signal quality preflight for silence and clipping, with per-file metrics and advisory warnings in production workflow diagnostics
- [x] Deterministic scene-aware selection of registered landscape assets during production preparation, preserving manual scenes and falling back safely when no strong match exists
- [x] Structured per-scene background asset requirements (biome, time of day, weather, story terms) with contextual library ranking and workflow diagnostics
- [x] Prompt-ready visual briefs with fixed 2D side-view style, per-scene palette/mood, cast and location continuity anchors, and safe exclusions
- [x] Explicit per-scene AI background generation from validated visual briefs, with version-checked composition attachment and preserved manual artwork
- [x] Bounded multi-scene visual generation in production preparation, with per-workflow opt-in, a 1–10 image budget, fallback diagnostics, and preserved manual artwork
- [x] Opt-in AI dialogue enrichment for silent scenes during production preparation, with validated story-director output, preserved authored lines/manual tracks, editable dialogue revisions, and fallback diagnostics
- [x] Dialogue coverage preflight reports timed cues that overlap no scene interval, with cue IDs surfaced in Studio as advisory diagnostics
- [ ] TypeScript visual studio for character, scene, and timeline editing
- [x] Initial TypeScript Scene Studio workspace for pending-project character placement, renderer-backed SVG preview, and optimistic scene-composition saves
- [x] Direct manipulation: drag character markers on the rendered stage, mapped through the renderer's camera viewport
- [x] Keyboard-accessible character movement through focused scene handles
- [x] TypeScript Scene Studio controls for character facing and mouth expression, with browser regression coverage for editing, scene-switch persistence, preview, and save
- [x] TypeScript API foundation for typed scene documents, scene-starter loading, and version-aware missing-scene composition
- [x] Visual timeline keyframe selection and drag-to-reposition editing
- [x] Timeline track visibility toggles and draggable/editable event markers
- [x] Integrated character/scene editing and advanced multi-lane timeline operations (clip splitting and visual transition authoring)
- [x] Multi-clip lane editing for clip placement, speed, blend settings, source keyframes, source-aware trimming, source-time splitting, and crossfade authoring
- [x] Deterministic multi-frame SVG render orchestration and output metadata
- [x] ZIP timeline export and H.264 MP4 export through FFmpeg, including bounded asynchronous render jobs, progress, cancellation, recovery, and artifact retention
- [x] Approved-story production manifests, scene-local timeline extraction, and deterministic multi-scene MP4 assembly
- [x] Asynchronous production MP4 jobs with validation, progress, cancellation, and artifact downloads
- [x] Real FFmpeg/ffprobe integration coverage from approved workflow through MP4 download, including stream, duration, frame-count, and scene-order checks
- [x] Playback-frame-based render progress accounting for single-scene and multi-scene MP4 jobs
- [x] Configurable production pixel budget with preflight validation and persisted worker settings
- [x] Studio project scene composition persistence and approved production render launch with progress and download
- [x] Local audio-track mixing and final AAC muxing for single-scene and approved multi-scene MP4 exports
- [x] Provider-neutral timed dialogue cue models, safe audio references, and TTS adapter contract
- [x] Versioned dialogue-track persistence, revision restore, project API, and approval lock
- [x] Local eSpeak NG voice catalog endpoint and project-scoped dialogue audio preview
- [x] Studio dialogue authoring and editing with voice selection, per-cue synthesis, preview, and revision restore
- [x] Mix saved dialogue cue audio assets into approved production MP4 exports at story-relative cue offsets
- [x] Local eSpeak NG WAV synthesis adapter and versioned per-cue generation endpoint
- [x] Additional local TTS provider: opt-in Piper neural WAV synthesis with model-backed voice catalog, bounded execution, and validated temporary audio output
- [x] Persistent speaker voice presets with per-cue voice and speaking-rate overrides
- [x] Version-safe batch synthesis of up to 25 missing dialogue cues, with per-cue success/failure/skip results and partial revision persistence
- [x] Durable SQLite-backed background dialogue synthesis jobs with per-cue progress, restart recovery, job history, Studio monitoring/resume, and cooperative cancellation
- [x] Dialogue-aware music ducking with configurable side-chain threshold, ratio, attack, and release in single-scene and approved production MP4 exports
- [x] Visual Studio production audio editor for track roles and configurable music ducking; per-track volume and story-relative placement
- [x] Bounded FFmpeg waveform previews for saved production audio tracks in Studio
- [x] Waveform drag-selection and non-destructive source in/out trimming for production audio
- [x] Draggable waveform volume automation points with bounded, order-preserving edits and delete controls
- [x] Project-scoped saved-audio playback preview in Studio with audio-root and symlink confinement
- [x] Bounded linear per-track volume automation keyframes (backend model and FFmpeg rendering)
- [x] Render-job submission, status, progress, cancellation, and artifact download API
- [x] Public automation API and push/event-based job status notifications (REST job/workflow APIs and SSE streams for render, dialogue synthesis, and production workflows; see [Automation API](AUTOMATION_API.md))
