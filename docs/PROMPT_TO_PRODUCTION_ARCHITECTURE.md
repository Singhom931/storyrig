# Prompt-to-Production Architecture

## Status

Proposed architecture for the next StoryRig development phase. This document describes the target design and migration strategy; it does not claim that the components below are already implemented.

## Product contract

StoryRig accepts a creative prompt and turns it into a rendered, editable production. The primary interaction is a conversation with one Director/Orchestrator. The Director interprets intent, creates a structured plan, chooses the specialist capabilities required for that request, coordinates dependencies, validates outputs, retries recoverable failures, and starts rendering. The user should not have to manually advance a rigid sequence of editors or approve every intermediate stage.

The system remains deterministic and inspectable at its execution boundaries: model output is untrusted data, all persisted objects are schema-validated, operations are bounded, and each generated result records provenance. Optional review controls may exist, but review is not a mandatory lock on ordinary creation, editing, regeneration, or export.

## Existing foundations to preserve

The current repository already contains useful, separate persistence and rendering foundations:

- `CharacterLibraryStore` stores reusable, versioned character definitions.
- `PropLibraryStore` stores reusable, versioned prop definitions.
- `SceneTemplateLibraryStore` stores reusable scene templates.
- `SceneCompositionStore` stores per-project scene compositions.
- The image asset registry stores validated image assets and provenance.
- `DirectorDraftStore`, `DialogueTrackStore`, production workflow storage, timeline compilation, scene composition, SVG/frame rendering, and FFmpeg export provide useful project and production capabilities.

The target architecture should compose these systems behind stable domain interfaces. It should not replace working renderer, rig, timeline, dialogue, or export code merely to create a new abstraction.

## Target architecture

```text
Creative prompt / natural-language revision
                 |
                 v
        Director / Orchestrator
          |      |       |
          |      |       +----> Asset Library / Retrieval
          |      |
          |      +------------> Production Task Graph
          |                         |
          v                         v
     Story Planner             Specialist Registry
          |                  /   |    |    |    \
          v                 /    |    |    |     \
   Production Plan     Scene  Character Props Dialogue Voice
          |             |       |      |      |      |
          +-------------+-------+------+------+------+
                                |
                         Validated outputs
                                |
                    Persistent assets + project refs
                                |
                     Timeline / audio / renderer
                                |
                          First video render
```

### 1. Persistent asset library

Introduce a unified asset catalogue/index over the existing domain stores, not a destructive rewrite of them.

Supported initial asset kinds:

- `scene`: environment, layout, dimensions, lighting, atmosphere, camera defaults, and reusable set dressing.
- `character`: stable identity, appearance, rig, clothing, expressions, movement profile, and optional voice assignment.
- `prop`: reusable object definition, appearance, dimensions, materials, attachment/interaction metadata.
- `object`: general reusable set or world object when it is not a hand-held prop.

Every catalogue record should expose a common envelope:

- stable `asset_id` and `kind`
- display name, description, tags, and searchable metadata
- current version and immutable version history
- typed payload reference to the existing store or image registry
- thumbnail/preview reference when available
- dependencies and compatible asset references
- provenance (user-authored, generated, imported), generator/model metadata when applicable, and timestamps

The catalogue must not duplicate full character/scene/prop payloads into a second source of truth. It indexes and resolves the existing stores first. Migration should be incremental and preserve existing IDs.

### 2. Per-category asset sourcing policies

A production request carries an explicit policy per asset category:

- `saved_only`: use only assets explicitly selected by the user; report missing required assets instead of silently inventing replacements.
- `generate_new`: create new assets for this production; do not silently substitute a saved asset.
- `mixed`: retrieve suitable saved assets first, reuse them when identity/intent matches, and generate only missing or unsuitable assets.

The policy is independently configurable for scenes, characters, props, and objects. The Director records each resolution decision in the plan. Repeated references to the same character or scene across a story resolve to one stable asset identity unless the prompt explicitly requests a variant.

### 3. Structured production plan

The story planner returns a versioned, validated plan rather than a monolithic final draft. The plan contains:

- story premise, tone, target duration, and scene order
- scene intents, duration, location/set references, and transitions
- character identities and per-scene appearances
- props and world objects, including placement/use requirements
- dialogue cues and speaker references
- voice requirements and casting constraints
- animation, blocking, and camera intent
- music, ambience, and sound-effect intent
- asset sourcing policies and resolved asset references
- task dependencies, validation criteria, and expected outputs

The plan is data, not executable instructions. Validate IDs, references, durations, counts, and resource bounds before dispatch.

### 4. Dynamic specialist orchestration

The Director owns a registry of specialist capabilities. A capability declares its input/output schema, task kinds, dependency requirements, cost/time bounds, and validation contract.

The Director selects only the specialists needed for the prompt. A specialist may return a validated result, a recoverable failure, or a structured request for additional work. It cannot directly execute arbitrary tools or mutate unrelated project state.

Represent work as a persisted task graph:

- stable task ID, task kind, input references, output references
- dependency IDs and readiness state
- attempt count, bounded retry policy, and failure classification
- timestamps, logs, validation results, and provenance
- cancellation and idempotency keys

Independent tasks may run concurrently. Downstream tasks run only when their declared dependencies have succeeded. Retries are bounded and should not duplicate already-created assets or project revisions.

### 5. Automatic production

A successful plan proceeds automatically through asset resolution/generation, scene composition, dialogue and voice assignment, timeline construction, audio preparation, and rendering. Existing workflow stages may remain as internal task names and diagnostics, but they are not user-facing approval gates.

The project should retain a useful partial state after recoverable failures. The Director reports what failed, retries when safe, and allows a user to revise the prompt or request a targeted repair. A successful production should yield a playable first video without requiring manual stage advancement.

### 6. Persistent character voice casting

Voice casting is a specialist capability that ranks the installed voice catalogue against character and performance requirements: language, accent, perceived age range, pitch, timbre, vocal weight, texture, and emotional range. The selected voice ID and rationale are stored with the character or a versioned voice profile so that the character remains recognisable across projects.

The catalogue must expose only voices actually available from the configured provider. A missing model or unsupported language is a clear capability gap, not a fabricated voice. Voice cloning is out of scope unless a separately configured and consent-compliant provider supports it.

### 7. Natural-language revisions and incremental regeneration

A revision prompt is converted into a change set over plan nodes, assets, scene compositions, dialogue cues, or timeline sections. The Director computes the affected dependency closure and regenerates only impacted outputs. Unchanged assets, dialogue, animation, and rendered segments should be reused when their inputs and versions remain valid.

Examples include changing one scene's lighting, weather, camera, props, clothing, dialogue delivery, voice, music, or duration without rebuilding unrelated scenes.

### 8. Unified Studio

The primary Studio layout should make the Director conversation the main control surface and keep production visible:

- Director conversation and prompt input
- always-visible video/frame preview
- timeline with scene, dialogue, and audio tracks
- contextual inspector for the selected scene/character/prop/task
- persistent asset library and asset picker
- concise production/task status, diagnostics, and retry controls

Avoid forcing users through separate editor workflows for normal prompt-to-video creation. Existing specialized editors may remain available as advanced tools and should open the selected asset in context.

## API and data migration strategy

1. Add versioned Pydantic contracts for asset catalogue entries, asset sourcing policies, production plans, specialist task declarations, task results, and revision change sets.
2. Add a catalogue facade that indexes existing character, prop, scene-template, and image stores; prove round-trip identity/version behavior before migrating any storage.
3. Add a persisted task graph store with idempotent task creation and bounded retries.
4. Add a Director service that plans, dispatches registered specialists, validates outputs, and records asset/project references.
5. Add an opt-in prompt-to-production endpoint and vertical slice while keeping legacy endpoints compatible.
6. Move the Studio primary flow to the Director endpoint only after the vertical slice has end-to-end coverage.
7. Make approval a configurable review policy, not a hard-coded prerequisite for production.

Use the existing `STORYRIG_DIRECTOR_DB` persistence boundary only if its lifecycle and deployment guarantees are adequate; otherwise introduce a clearly named database setting with an explicit migration/backup story. Hosted deployments must keep all project, asset, workflow, audio, and render stores on persistent storage.

## First vertical slice and acceptance criteria

Build the smallest end-to-end slice before broadening the agent catalogue:

1. User submits one prompt for a short story with one scene, one character, and one prop.
2. Director produces a versioned plan and records `mixed` asset policies.
3. Catalogue reuses a matching saved character/prop or creates a new versioned asset when missing.
4. A small specialist registry dispatches story/scene composition and dialogue tasks from declared dependencies.
5. The task graph persists task state and safely retries a simulated transient failure without duplicating assets.
6. The existing renderer produces a playable MP4 automatically, with no mandatory approval action.
7. A natural-language revision to the scene background changes only the scene composition/render dependencies; character identity and unrelated assets remain unchanged.

Tests must cover persistence/restart, schema rejection, duplicate/idempotent dispatch, dependency ordering, retry bounds, asset reuse vs generation policies, and the generated video's duration/streams.

## Non-goals for the first slice

- Replacing the renderer or timeline engine.
- Building a fully autonomous arbitrary-code agent.
- Claiming cinematic generative video capability where the current renderer is procedural 2D.
- Automatically downloading or licensing third-party assets without an explicit provider and license policy.
- Requiring approval for every ordinary edit or generation.


## Unified asset catalogue review metadata

The read-only `/api/v1/library/assets` catalogue now carries image-asset provenance, license terms, SHA-256 digest, media type, byte size, and pixel dimensions alongside its existing identity/version/preview references. This lets a production planner or review surface inspect the source and usage terms before selecting an imported image. The catalogue remains a facade over the existing stores: it does not duplicate payloads or silently alter source metadata. Character, prop, and scene-template entries expose these fields only when their underlying domain records provide equivalent metadata.
