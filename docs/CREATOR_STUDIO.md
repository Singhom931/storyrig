# StoryRig Creator

Start the local StoryRig server with `storyrig run` and open:

- Creator: http://127.0.0.1:4310/create
- Studio: http://127.0.0.1:4310/studio
- Asset library: http://127.0.0.1:4310/assets
- API reference: http://127.0.0.1:4310/docs

The Creator is a prompt-first interface backed by the AI provider already configured in `.storyrig/config.json`.

## Video story

Choose **Video story**, describe the idea, select a target duration and scene count, then generate.

The browser performs two bounded requests:

1. `POST /api/v1/ai/generate` converts the natural-language prompt into a schema-constrained `StoryBrief`.
2. `POST /api/v1/director/drafts/generate` asks the StoryRig director to create and persist a scene-by-scene draft.

The resulting project remains `pending_approval`. Open Studio, refresh the project list, select the new story, review and edit it, then use the existing approval and production workflow. The Creator does not bypass approval or claim that a rendered video exists before the render job completes.

## Asset library

Open `/assets` from the Creator to import and browse image assets. The library accepts PNG, JPEG, WebP, and GIF files up to 50 MiB, records source provenance and license metadata, and provides searchable thumbnails and original-file links. Imported asset IDs can be referenced by StoryRig scene composition APIs. This workflow imports existing artwork; it does not generate images.

## Other creative modes

Character, Scene / world, Dialogue, and Anything use `POST /api/v1/ai/generate` in text mode with a mode-specific system prompt. Character and scene modes can produce visual descriptions and image-generation prompts; they do not create raster image files.

## Security and runtime

The Creator is intended for the local StoryRig server. Keep the server bound to localhost and do not expose its unauthenticated generation endpoint to an untrusted network. Prompts and generated text are sent through the provider configured for StoryRig.
