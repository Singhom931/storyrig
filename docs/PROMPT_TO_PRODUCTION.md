# Prompt-to-production API

StoryRig's first model-driven production runtime is exposed through the local API.

## Create a story and compose its scenes

Configure the existing Director provider first. For an OpenAI-compatible local model, set
`STORYRIG_LLM_MODEL` and optionally `STORYRIG_LLM_BASE_URL`. For the authenticated ChatGPT
web provider, use the existing `storyrig ai setup` flow and set
`STORYRIG_LLM_PROVIDER=chatgpt-web`.

Submit a creative prompt:

```http
POST /api/v1/production/director
Content-Type: application/json

{
  "prompt": "A fox follows a trail of lanterns through a snowy forest.",
  "workflow_id": "lantern-fox",
  "asset_policies": {
    "scenes": "mixed",
    "characters": "saved_only",
    "props": "generate_new",
    "objects": "mixed"
  }
}
```

Both the workflow ID and `asset_policies` are optional. When omitted, StoryRig generates a
workflow ID and the Director chooses per-category sourcing policies. Supplying `asset_policies`
overrides the model's choices. The response includes the effective policies, persisted task
states, task outputs, and progress.
Use the returned workflow ID to inspect progress later:

```http
GET /api/v1/production/director/lantern-fox
```

Task execution is constrained to registered specialist capabilities. The built-in capability pool currently contains:

- `story.generate`: create and persist a validated StoryBrief and StoryDraft using the configured
  Director provider.
- `scene.compose`: create deterministic, editable scene compositions using StoryRig's existing
  scene composer and versioned composition store.
- `asset.resolve`: resolve a reusable character, prop/object, or scene template according to the
  plan's category policy. The policy is enforced by the orchestrator rather than trusted from an
  individual model-generated task. Newly generated definitions are validated against the existing
  domain schemas and persisted to the versioned character, prop, or scene-template library.

The Director plan carries independent policies for scenes, characters, props, and objects:
`saved_only`, `generate_new`, or `mixed`. `saved_only` fails when no sufficiently matching
saved definition is found; `generate_new` creates a new definition instead of selecting a
semantic match; `mixed` reuses a sufficiently matching saved definition or generates one.
Saved-asset matching is currently deterministic token overlap with exact stable-ID preference,
not embedding-based semantic search. Objects currently share the prop definition/library because
there is not yet a separate object-definition store.

Downstream tasks can reference outputs from declared direct dependencies with the
`$task_output` reference object. The dispatcher resolves references only from successful
dependency outputs and validates the resulting specialist input against its Pydantic contract.

## Current boundary

This is the first automated vertical slice, not yet the complete prompt-to-MP4 pipeline. Dialogue authoring, persistent
semantic voice casting, audio synthesis, animation/camera direction, and automatic MP4 queueing
are not yet registered as built-in specialists. The existing render
endpoint still enforces its established approval policy; this API does not silently approve a
project or bypass that policy.

Workflow tasks and story/scene records are persisted in the configured
`STORYRIG_DIRECTOR_DB` database (default: `.storyrig/director.sqlite3`). Keep that database on
persistent storage in deployed environments.
