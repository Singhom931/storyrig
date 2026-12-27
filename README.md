# StoryRig

A Python-first autonomous 2D side-view storytelling and animation engine.

## Foundation milestone

- Typed character and scene models
- Deterministic motion primitives
- Geometric SVG character preview
- FastAPI health, motion-catalog, and scene-validation endpoints
- Automated tests and GitHub Actions CI

## Development

Requires Python 3.10 or newer.

    python -m venv .venv
    python -m pip install -e ".[dev]"
    cd frontend
    npm install
    npm run build
    cd ..
    storyrig run

The TypeScript browser workspaces (Scene Studio, Scene Template Designer, and Project Browser) require the frontend build. Run `npm run build` from `frontend` after checking out a branch or changing frontend source; it copies the compiled browser assets into `src/storyrig/static`. Without this step, those pages return a clear 503 asset-build error instead of loading their controls.

API docs: http://localhost:4310/docs
Automation API and live job events: [docs/AUTOMATION_API.md](docs/AUTOMATION_API.md)
Project browser: http://localhost:4310/projects
Director workspace: http://localhost:4310/studio

The first project-browser slice is read-only: search and filter saved projects, paginate results, and inspect a project's stored brief and draft. Continue editing in the existing Studio. The browser does not create, approve, mutate, or render stories; production approval remains a separate human action.

In Studio, open a director project and use the **Project scene** selector to edit each scene's composition independently. Each scene starts with its own starter layout when no saved layout exists; switching scenes preserves in-memory edits. Use **Save project scenes** to persist the complete set with optimistic versioning. After approval, use **Render approved production MP4** to queue the complete multi-scene export, follow job progress, and download the finished video. Production exports default to the **draft** profile (360p at 12 fps) to keep longer stories within the default 300-million-pixel safety budget; API clients can explicitly request `standard` (720p/24 fps), `high` (1080p/30 fps), or `source` quality when their configured pixel budget and hardware allow it.
Run tests with: pytest

## Asynchronous render jobs

- `POST /api/v1/render-jobs` queues a single-scene ZIP or MP4 export.
- `PUT /api/v1/director/projects/{story_id}/scenes` stores every scene's `ScenePreviewRequest` composition before approval. Use the returned version for optimistic updates; `GET .../scenes` reads the saved compositions and `GET .../scenes/revisions` lists revision metadata. Approved projects lock their compositions.
- `POST /api/v1/render-jobs/production` queues an approved-story multi-scene MP4 export. Submit a stored `story_id`; the API loads saved scene compositions automatically. A complete `scene_requests` map may still be supplied for one-off exports. The API rejects pending/unapproved drafts, compiles the approved draft into the authoritative manifest, and applies its scene order and local timelines.
- `GET /api/v1/render-jobs/{job_id}` reports queued/running/completed/failed/cancelled status and monotonic progress.
- `GET /api/v1/render-jobs/{job_id}/events` streams changed job snapshots as Server-Sent Events (`render-job` events) and closes on completion, failure, or cancellation; reconnecting clients immediately receive the latest snapshot.
- `POST /api/v1/render-jobs/{job_id}/cancel` requests cooperative cancellation.
- `GET /api/v1/render-jobs/{job_id}/download` downloads a completed ZIP or MP4 artifact.

Scene compositions are persisted in the director database with independent optimistic versions and immutable revision records. Production jobs validate that every manifest scene has exactly one matching composition and that all referenced image assets exist before entering the queue. They share the existing bounded worker pool, persistent SQLite job store, cancellation, progress, download protection, and artifact-retention lifecycle. The endpoint accepts only an already-approved production manifest; it does not bypass the director's approval gate or invent scene compositions. Configure `STORYRIG_RENDER_JOB_DB` and `STORYRIG_RENDER_OUTPUT_ROOT` on persistent storage when job state and completed videos must survive restarts.

### MP4 audio tracks

Single-scene MP4 render requests accept an optional `audio_tracks` array (maximum 16 entries). Each track has a safe relative `file` path, `start_seconds` offset, and `volume` multiplier (0–2). Supported extensions are AAC, FLAC, M4A, MP3, OGG, OPUS, and WAV. Files are resolved only beneath `STORYRIG_AUDIO_ROOT` (default `.storyrig/audio`); missing files, symlinks/path escapes, and unsupported extensions are rejected. MP4 exports mix tracks with FFmpeg and encode the result as AAC; silent exports retain the no-audio path. ZIP jobs reject audio tracks.

Approved production render-job requests accept the same top-level `audio_tracks` field. The soundtrack is mixed once after the ordered scene segments are concatenated, so a track's offset is relative to the complete story rather than restarting at each scene. Audio files are validated before a job enters the queue.

Example production job body:

```json
{
  "story_id": "my_approved_story",
  "audio_tracks": [
    {"file": "music/main-theme.mp3", "start_seconds": 0, "volume": 0.65},
    {"file": "effects/ending.wav", "start_seconds": 24.5, "volume": 0.9}
  ]
}
```

Store audio files under the configured audio root. Story drafts now carry timed, scene-relative dialogue lines. Installed eSpeak NG voices are discoverable through `GET /api/v1/dialogue/voices`; generated cue audio can be streamed for preview through `GET /api/v1/director/projects/{story_id}/dialogue/cues/{cue_id}/audio`. Studio includes a project dialogue editor for timed cues, speaker IDs, installed voice selection, per-cue and asynchronous batch synthesis, saved-audio playback, and immutable dialogue revision restore. Per-scene audio editing and ducking/side-chain controls remain future work.

### Use your ChatGPT web account for story generation (guided setup)

StoryRig includes a guided terminal wizard, so you do not need to set environment variables manually. This connects your existing ChatGPT web account; it does not use an OpenAI API key. This is an unofficial consumer-web integration, not the official OpenAI API, and its behavior may change.

Install StoryRig with its development tools once:

```powershell
python -m pip install -e ".[dev]"
```

Then run:

```powershell
storyrig ai setup
```

The wizard checks Node.js 24+ and `curl`, offers to install the optional ChatGPT connector, opens the interactive ChatGPT login, verifies the saved session, and asks for the model and reasoning-effort preferences. It stores non-secret settings in `.storyrig/config.json` and the reusable session in `.storyrig/chatgpt_auth.json`; both are local and git-ignored.

Useful commands:

```powershell
storyrig ai status       # Check the saved ChatGPT connection
storyrig ai setup        # Reconnect or change model/reasoning preferences
storyrig ai disconnect  # Confirm before removing local settings and session
storyrig run             # Start the API and browser Studio
```

Open the Studio at http://127.0.0.1:4310/studio. The ChatGPT provider currently powers `POST /api/v1/director/drafts/generate`; StoryRig validates the returned JSON against its Pydantic contract and leaves each draft pending human approval. A timeout can leave the remote send outcome uncertain, so StoryRig never automatically retries it; inspect the ChatGPT conversation before submitting again.

The adapter requires Python 3.10+, Node.js 24+, `curl`, and an authenticated ChatGPT account. Keep the auth file private; never commit, share, or attach it to bug reports. To use the existing OpenAI-compatible/local provider instead, remove the ChatGPT setup with `storyrig ai disconnect` and configure the existing `STORYRIG_LLM_*` environment variables.

### Dialogue and text-to-speech

Dialogue tracks are versioned in the director database, with immutable revision history and an approval lock. Autonomous production preparation creates a track from scene dialogue when no manual track exists, preserves an existing hand-authored track, synthesizes cues without audio, and validates every audio reference before approval. Approved production MP4 jobs mix saved cues at their story-relative start offsets.

StoryRig includes two local WAV speech adapters behind `SpeechSynthesisProvider`. The default `espeak-ng` adapter requires the eSpeak NG executable; set `STORYRIG_ESPEAK_NG_PATH` when it is not on PATH. The optional neural `piper` adapter requires the Piper CLI and a separately downloaded `.onnx` voice model plus its matching configuration file; set `STORYRIG_TTS_PROVIDER=piper`, `STORYRIG_PIPER_MODEL`, and optionally `STORYRIG_PIPER_PATH`, `STORYRIG_PIPER_VOICE_ID`, and `STORYRIG_PIPER_LANGUAGE`. No voice model is downloaded automatically and audio remains local. `STORYRIG_TTS_VOICE` selects the fallback voice for automatically authored dialogue and missing voice assignments (default `en`); when using Piper, select the configured model's voice ID from `GET /api/v1/dialogue/voices`. Synthesis validates the WAV output and cue timing before saving a new dialogue revision. `GET /api/v1/dialogue/voices` returns the configured provider and voice catalog; `GET /api/v1/director/projects/{story_id}/dialogue/cues/{cue_id}/audio` streams saved cue audio with project/cue checks and audio-root path confinement. The browser Studio exposes timed dialogue editing, speaker presets, voice selection, per-cue and batch synthesis, preview playback, and revision restore. The production audio editor supports saved-track placement, role, volume, waveform trimming, volume automation, and configurable music ducking. Piper is WAV-only. It supports either the backwards-compatible single-model configuration or an explicit `STORYRIG_PIPER_VOICES` JSON registry that routes stable character voice IDs to separate locally installed models; check each voice-model license before distribution.

For more natural offline English voices, StoryRig also supports the optional **Kokoro-82M** neural provider. Install it with `python -m pip install -e ".[kokoro]"`, then download [`kokoro-v1.0.onnx`](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx) and [`voices-v1.0.bin`](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin) from the upstream release. Configure `STORYRIG_TTS_PROVIDER=kokoro`, `STORYRIG_KOKORO_MODEL` with the local `kokoro-v1.0.onnx` path, and `STORYRIG_KOKORO_VOICES` with the local `voices-v1.0.bin` path. Kokoro exposes 28 English presets (American and British) such as `af_heart`, `am_michael`, `bf_emma`, and `bm_george`. It produces WAV and reuses the loaded model within the server process. Model files are not downloaded automatically. The provider requires the optional `kokoro-onnx` and `soundfile` dependencies; check the upstream code and model licenses before distribution.

### Automatic scene composition

The first autonomous visual-production pass is available through **Auto-compose missing scenes** in Studio or `POST /api/v1/director/projects/{story_id}/scenes/auto-compose`. It creates an editable 1280×720 composition for every missing story scene, using deterministic environment palettes, geometric scenery, stable character IDs, and the existing default character rigs. Existing hand-authored scene layouts are preserved by default; API clients can explicitly set `overwrite_existing: true` to regenerate them. The endpoint uses optimistic scene-composition versions and is available only while the story is pending approval. It does not approve the story. Review the generated scenes, approve the story, and then use the existing approved-production MP4 render workflow.

This is a deterministic fallback compositor, not generative image creation. It makes a complete story structurally renderable alongside the director's timed dialogue, voice synthesis, and approval-gated production workflow. Richer scene direction and asset selection/generation remain future milestones. The compositor now derives a validated environment directive from each scene's title, summary, dramatic purpose, and location: biome, time of day, weather, and lighting. It uses those directions to choose the palette and add bounded geometric weather/atmosphere details (rain, snow, fog, and night stars) while retaining deterministic output and editable SVG primitives. This is procedural visual direction, not a claim of AI image generation.



### Autonomous production workflows

Studio's **Prepare production automatically** action starts a durable, stage-tracked workflow through `POST /api/v1/director/projects/{story_id}/production-workflows`. The orchestrator validates the pending story, creates only missing scene compositions while preserving manual layouts, selects relevant landscape images from the registered asset library for newly generated scenes (falling back to vector scenery when no strong match exists), generates an original procedural soundtrack when no music track exists, creates location ambience plus action-synchronized procedural effects with surface-aware footsteps, material-specific prop interactions, and stereo positioning from authored action targets, turns timed dialogue in the story draft into a versioned dialogue track when no manual track exists, synthesizes unsynthesized cues with eSpeak NG, validates dialogue/music files, and pauses at an explicit human approval gate. Existing manual dialogue text, timing, voice choices, and audio references are preserved. It never approves a story on the user's behalf. Once a human approves the project in Studio, the workflow submits the existing multi-scene MP4 render job. Workflow status exposes each preparation stage and the final MP4 download URL.

- `GET /api/v1/director/projects/{story_id}/production-workflows` lists recent workflows.
- `GET /api/v1/director/projects/{story_id}/production-workflows/{workflow_id}` reads stage progress and render handoff state.
- `POST /api/v1/director/projects/{story_id}/production-workflows/{workflow_id}/retry` retries a failed preparation or render stage.

Workflow state is stored in `STORYRIG_PRODUCTION_WORKFLOW_DB` (default `.storyrig/production-workflows.sqlite3`). Interrupted preparation is re-queued on server startup; approval-waiting workflows remain paused, and approved workflows are resumed after restart. Keep this database and the existing director, dialogue, render-job, audio, and render-output stores on persistent storage in hosted deployments. Automatic speech synthesis requires the `espeak-ng` executable; if synthesis is unavailable or a cue cannot fit its authored timing window, preparation fails with a stage-specific error rather than silently producing a supposedly voiced video. When no music track is already present, the workflow writes a deterministic original stereo WAV score under `STORYRIG_AUDIO_ROOT/soundtracks`, deriving a shared key and tempo plus per-scene major/minor harmony and intensity from each scene's dramatic text. Quiet, reflective scenes use warm pads and a softer melody; moderate scenes add bass and plucked arpeggios; action and danger scenes add faster arpeggios and a low rhythmic pulse. Scene boundaries use a short linear crossfade so the arrangement evolves without an abrupt cut. Workflow metadata reports each scene's instruments and transition duration. Characters also receive deterministic four-note leitmotifs derived from their stable IDs; the same character keeps the same motif whenever they reappear, while different characters receive distinct motifs. These themes are rendered into the score and listed in each scene's soundtrack metadata. The built-in oscillator-based composer uses no samples, external services, API keys, or extra Python dependencies; generated cues are limited to 15 minutes and are automatically ducked under dialogue. Existing manual music tracks are preserved and suppress automatic score generation. Visual asset selection is local and deterministic: it uses asset names, tags, and landscape dimensions, never overwrites existing scene layouts, and records selected asset IDs in the workflow stage details.

## Scene rendering API

- `POST /api/v1/scenes/preview` renders a static scene to SVG.
- `POST /api/v1/scenes/frame` samples one timeline timestamp and returns the SVG plus crossed events.
- `POST /api/v1/scenes/render` renders a timeline as a deterministic SVG frame sequence.
- `POST /api/v1/scenes/contact-sheet.png` renders a bounded, labeled PNG sheet of evenly spaced or explicitly selected timeline moments for fast visual review (up to 16 samples).
- `POST /api/v1/worlds/validate` validates a world graph and reports entity counts.

The sequence request contains a `scene`, an `AnimationTimeline`, optional `fps` (1–60, default 24), and `max_frames` (default 600, hard limit 3,600). The response includes dimensions, duration, frame count, timestamps, per-frame events, and each SVG frame. The frame budget is validated before rendering starts.

World payloads use typed region, location, interior, NPC, quest, interactable, and character records. Validation checks unique IDs, bidirectional region/location membership, all cross-entity references, and cycles in quest prerequisites. Location connections are directed; scene IDs remain references for the scene registry to resolve.

The Python asset importer accepts PNG, JPEG, WebP, and GIF images up to 50 MiB. It stores an original, a 256-pixel WebP thumbnail, and JSON metadata containing SHA-256, dimensions, normalized tags, provenance, and license/attribution fields. The importer is also exposed through a local upload and registry API.

## Inverse kinematics

Scene character entries can include ordered `ik_constraints`. Each constraint names a direct parent-child rig segment pair, a world-space target, an optional world-space `pole_vector`, a bend-direction fallback, and a weight from 0 to 1. Constraints are applied after the sampled/base pose, blending the affected local joint angles along the shortest angular path. This allows hand and foot targets to influence an animated pose without replacing it abruptly.

## Registry-backed scene assets

Characters, outfits, materials, and props accept optional `asset_id` references. Environment layers can contain `kind: "image"` shapes with a registered `asset_id`, width, and height; the SVG renderer emits an asset-file URL for these images. Scene preview, frame, and sequence APIs validate every referenced ID against the configured asset registry and reject missing assets with HTTP 422. Material and outfit assets render as SVG image patterns clipped to torso polygons or rig-segment strokes. Prop assets render as images inside socket-relative transforms, so they follow animated hands and other attachment sockets. Materials and props without image assets retain geometric fallbacks. Character-level assets remain metadata until a rig-aware sprite/atlas mapping is defined; static images do not silently replace animated rigs.

## Asset API

- `POST /api/v1/assets` accepts a multipart image upload with name, comma-separated tags, and JSON provenance/license fields.
- `GET /api/v1/assets` lists assets and supports `q` plus repeatable `tag` filters.
- `GET /api/v1/assets/{asset_id}` returns metadata, including provenance and license.
- `GET /api/v1/assets/{asset_id}/thumbnail` serves the generated WebP thumbnail.
- `GET /api/v1/assets/{asset_id}/file` downloads the original image.

Uploads are capped at 50 MiB, validated by Pillow rather than trusting the supplied MIME type, and stored under `STORYRIG_ASSET_ROOT` (default `.storyrig/assets`). The API streams uploads to a temporary file before invoking the existing importer.

Python owns planning, world state, validation, assets, and rendering jobs. The browser-based director studio at `/studio` consumes the same versioned JSON APIs and supports project search, editing, revision restore, branching, import/export, and approval. Its scene composition panel loads a valid two-character rigged starter scene, lets you edit the scene JSON, and renders a live SVG preview through the existing scene API. The studio is intentionally a lightweight first UI milestone; a richer TypeScript scene/timeline editor remains planned. AI output is treated as untrusted structured data and is never executed as code.

See docs/ARCHITECTURE.md and docs/ROADMAP.md.


### Rig-aware character sprites

Each rig segment can reference a registered image with `asset_id`. The SVG renderer places that image along the segment's evaluated bone axis, scaled to the segment length and thickness, so its position and rotation update with the sampled pose. The torso supports the same mapping. Segments without sprite assets retain the existing geometric renderer. Segment sprite IDs are checked against the asset registry at scene API boundaries.


### Sprite atlas regions and pivots

Rig segments and props can define an optional `sprite` mapping alongside their registered `asset_id`. A mapping can select a pixel rectangle from a shared atlas using `region.source_width`, `region.source_height`, `region.x`, `region.y`, `region.width`, and `region.height`. The crop is validated against the source dimensions. Normalized `pivot_x` and `pivot_y` values (0–1) control the artwork anchor within its destination bounds. Without a region, the whole registered image is used. Asset file and thumbnail responses advertise immutable one-year caching and an SHA-256 ETag; asset IDs are immutable in the registry.


### Sprite atlas regions and pivots

Rig segments and props can define an optional `sprite` mapping alongside their registered `asset_id`. A mapping can select a pixel rectangle from a shared atlas using `region.source_width`, `region.source_height`, `region.x`, `region.y`, `region.width`, and `region.height`. The crop is validated against the source dimensions and the registered asset's actual dimensions. Normalized `pivot_x` and `pivot_y` values (0–1) control the artwork anchor within its destination bounds. Without a region, the whole registered image is used. Asset file and thumbnail responses advertise immutable one-year caching and an SHA-256 ETag; asset IDs are immutable in the registry.


## Autonomous story director (draft workflow)

The director uses a provider-independent adapter contract and strict Pydantic schemas. A provider implements `DirectorProvider.generate(brief, output_schema=...)`; the returned value is treated as untrusted, parsed against the versioned draft contract, and checked against the submitted cast, location, scene-count, and duration constraints. Provider output cannot set its own approval state.

- `POST /api/v1/director/drafts/generate` generates a draft through the configured OpenAI-compatible chat-completions endpoint using strict JSON-schema output, then saves it as a new persistent project. The standard-library adapter supports local Ollama-compatible servers and hosted gateways.
- Configure `STORYRIG_LLM_MODEL` (required), `STORYRIG_LLM_BASE_URL` (default `http://127.0.0.1:11434/v1`), and optional `STORYRIG_LLM_API_KEY`. Bound generation with `STORYRIG_LLM_TIMEOUT_SECONDS`, `STORYRIG_LLM_MAX_OUTPUT_TOKENS`, and `STORYRIG_LLM_MAX_RESPONSE_BYTES`.
- `POST /api/v1/director/drafts/validate` accepts a story brief and generated draft, validates semantic references, and always returns the draft as `pending_approval`.
- `POST /api/v1/director/drafts/approve` requires an explicit confirmation and approver label, then compiles the approved draft into engine `ScenePlan` records.
- Persistent projects are available through `POST/GET /api/v1/director/projects`, `GET /api/v1/director/projects/{story_id}`, `PUT /api/v1/director/projects/{story_id}`, `POST /api/v1/director/projects/{story_id}/approve`, and `GET /api/v1/director/projects/{story_id}/events`.
- `GET /api/v1/director/projects` supports `q`, `status`, `limit`, and `offset` filters and returns the total matching project count for paginated project browsers.
- `GET /api/v1/director/projects/{story_id}/revisions` lists immutable revision metadata. `POST /api/v1/director/projects/{story_id}/restore` restores a selected pending revision as a new version using an expected-version check.
- `POST /api/v1/director/projects/{story_id}/branches` creates an independent pending project from the current draft or a selected historical revision; the new branch gets its own story ID and revision history.
- `GET /api/v1/director/projects/{story_id}/export` returns a versioned JSON package containing the project and complete revision history. `POST /api/v1/director/projects/import` validates and imports that package; use `new_story_id` to import as a separate project.
- Configure `STORYRIG_DIRECTOR_DB` to place the SQLite store on persistent storage; the default is `.storyrig/director.sqlite3`. Project revisions use optimistic version checks, and approved drafts are immutable. Historical snapshots are stored transactionally; existing databases are upgraded by seeding a snapshot of each current project. Portable exports include all revisions and source audit-event metadata. Import validates the schema, contiguous version history, story IDs, and semantic references; imported actor claims are not replayed as trusted local events, and every imported revision is reset to pending approval so an exported approval cannot authorize a new installation.
- The Studio's Approve button works in one click when opened from the local server at `http://127.0.0.1:4310/studio`: the API accepts a same-origin request from a loopback client, so no approval key is exposed to or pasted into the browser. This local bypass requires a loopback client and a matching browser `Origin`; remote clients cannot use it. Remote/API approval remains protected by `STORYRIG_DIRECTOR_APPROVAL_API_KEY` and the `X-StoryRig-Approval-Key` header; configure that secret in the deployment's secret manager and never commit it. Hosted Studio deployments need a real administrator sign-in/session before enabling one-click browser approval.
- Unapproved drafts cannot be compiled into scene plans. The director never executes model-generated code.

CI runs on `main` and active feature-branch pushes, pull requests targeting `main`, and manual `workflow_dispatch` requests.

The provider adapter uses a strict JSON-schema request, a bounded HTTP timeout, output-token and response-byte limits, and rejects truncation or malformed output. Persisted projects record created, updated, and approved events with actor labels and revision numbers. Approval is protected by a dedicated API key checked with a constant-time comparison; the `approved_by` label remains audit metadata and is not an identity claim. This is a single shared-secret gate, not per-user identity or role-based access control.

 
### Versioned dialogue tracks

Each director project exposes a versioned dialogue track at `/api/v1/director/projects/{story_id}/dialogue`. Read with GET and save with PUT using `track`, `expected_version`, and `updated_by`. Revision metadata is available at `/dialogue/revisions`, and a prior snapshot can be restored as a new version through `/dialogue/restore`. Dialogue edits use the same `STORYRIG_DIRECTOR_DB` SQLite database as story projects, enforce optimistic concurrency, and are locked after project approval. Production MP4 submission includes saved dialogue cues with an `audio_file`, using each cue's story-relative start time. Text-only cues can be synthesized individually or through batch synthesis, and autonomous preparation performs that synthesis before the approval gate. Dialogue audio files are resolved beneath `STORYRIG_AUDIO_ROOT` and validated before queueing.


Procedural sound effects use deterministic built-in synthesis. Footsteps adapt to authored floor/action descriptions and location metadata (wood, stone, metal, gravel, grass, dirt, sand, snow, tile, or water); pickup/release/throw sounds adapt to material cues in prop IDs and action descriptions (metal, wood, glass, stone, or cloth). Action cues are panned across stereo using their authored target position and the scene width, with unpositioned actions centered. The generator records the selected surface, material, and pan in workflow cue metadata; no external samples or network services are used.


Procedural effects support explicit physical material metadata on registered props (`generic`, `metal`, `wood`, `glass`, `stone`, or `cloth`), with descriptive keyword inference as a fallback. Scene audio uses an optional listener position for stereo perspective and distance attenuation. Generated effects also receive deterministic scene-dependent delay/feedback: enclosed halls and caves sound more reverberant than outdoor environments. The production workflow resolves registered prop materials from each saved scene composition (character-held and loose props) and passes the actual composition dimensions to the sound generator.

### Scene-aware production asset selection

During production preparation, StoryRig derives a bounded asset requirement for each generated scene from its story text and validated environment direction. Requirements include the background role, biome, time of day, weather, and normalized story terms. The library selector ranks landscape assets using both asset names and registered tags, giving stronger weight to explicit environment metadata and stable asset IDs for tie-breaking. The production workflow records these requirements alongside selected asset IDs so editors can inspect why a scene received (or did not receive) a library background. Existing hand-authored scenes remain untouched, and weak matches continue to use the procedural vector scenery fallback. Asset provenance and license metadata remain attached to each registered asset.


### Prompt-ready scene visual briefs

Autonomous production preparation now derives a validated, provider-neutral visual brief for every scene and records it in the `select_visual_assets` stage. Each brief includes the scene environment, mood, 16:9 side-view composition, restrained palette, explicit cast, stable character/location continuity anchors, and exclusions that prevent text/watermarks, unlisted characters, and style drift. The brief is deterministic and editable; it is a safe handoff contract for a future image-generation adapter, not a claim that images are currently generated or fetched. Existing hand-authored scene compositions remain preserved.

## External research and third-party notices

StoryRig's animation design references and license-aware acknowledgements are recorded in [docs/THIRD_PARTY_REFERENCES.md](docs/THIRD_PARTY_REFERENCES.md). These are research references; the notice identifies whether any code or assets are included and records the relevant terms to check before reuse.
