# StoryRig Creator

Start the local StoryRig server with `storyrig run` and open:

- Creator: http://127.0.0.1:4310/create
- Studio: http://127.0.0.1:4310/studio
- Scene Studio: http://127.0.0.1:4310/scene-studio
- Character Studio (CharAI): http://127.0.0.1:4310/character-designer
- Prop Designer: http://127.0.0.1:4310/prop-designer
- Scene Template Designer: http://127.0.0.1:4310/scene-template-designer
- Asset library: http://127.0.0.1:4310/assets
- API reference: http://127.0.0.1:4310/docs

## Build the browser workspaces

The browser clients are TypeScript modules compiled into the package's static directory. From the repository root, run:

```bash
cd frontend
npm install
npm run build
cd ..
```

Rebuild after changing a frontend module, then restart StoryRig so the updated workspace assets are served.

The Creator is a prompt-first interface backed by the AI provider already configured in `.storyrig/config.json`.

## Video story

Choose **Video story**, describe the idea, select a target duration and scene count, then generate.

The browser performs two bounded requests:

1. `POST /api/v1/ai/generate` converts the natural-language prompt into a schema-constrained `StoryBrief`.
2. `POST /api/v1/director/drafts/generate` asks the StoryRig director to create and persist a scene-by-scene draft.

The resulting project remains `pending_approval`. Open Studio, refresh the project list, select the new story, review and edit it, then use the existing approval and production workflow. The Creator does not bypass approval or claim that a rendered video exists before the render job completes.

## Asset library

Open `/assets` from the Creator to import and browse image assets. The library accepts PNG, JPEG, WebP, and GIF files up to 50 MiB, records source provenance and license metadata, and provides searchable thumbnails and original-file links. Imported asset IDs can be referenced by StoryRig scene composition APIs. This workflow imports existing artwork; it does not generate images.

## Character Studio (CharAI)

Open **Character Studio** at `/character-designer` to create reusable characters without opening a story project. This is StoryRig's primary character-authoring workspace and uses the bundled CharAI engine for the actual preview and renderable character definition. Choose a modern human or humanoid skin, or switch to the animal/creature puppet catalogue. The local catalogue includes 224 skins (204 modern v2 and 20 classic), 46 animal/creature puppets, and 70 action modules. Prompt-based generation remixes the selected starter using documented CharAI fields; the generated definition can be previewed, edited as JSON when needed, and saved to the versioned CharAI library. Saved characters can be reused in Creator cast selection and scene composition. The previous primitive character editor is no longer the default route; its legacy library API remains available for compatibility, and existing legacy records are not deleted or silently converted.

## Standalone scene-template designer

Open **Scene Template Designer** at `/scene-template-designer` to create and edit scene templates without selecting a story project. Basic controls cover scene identity, dimensions, background/ground palette, and camera settings. Advanced JSON editors retain the complete validated environment-layer, loose-prop, and character-rig structures. **Render preview** calls the same validated scene-preview endpoint used by StoryRig and displays its generated SVG in an isolated image context. Saving and deleting use expected-version checks. This workspace authors templates; applying a template to an existing story scene remains an explicit follow-up workflow.

## Reusable scene template API

Scene templates store a self-contained `ScenePreviewRequest` together with a template ID, display name, and description. The versioned API supports:

- `GET /api/v1/library/scene-templates?q=market` to search by ID, name, or description.
- `POST /api/v1/library/scene-templates` to create a template.
- `GET /api/v1/library/scene-templates/{template_id}` to retrieve a template.
- `PUT /api/v1/library/scene-templates/{template_id}` to update with `expected_version`.
- `DELETE /api/v1/library/scene-templates/{template_id}` to delete with `expected_version`.

Templates retain their environment layers, free-standing props, camera settings, and self-contained character rigs. The library is separate from story projects and does not change any scene until a user explicitly applies a template. The standalone Scene Template Designer authors templates; Scene Studio's **Reusable scene templates** panel can now explicitly apply a template's environment, props, canvas, and camera to the selected pending-approval scene. Character placement is matched by character ID only. Existing story character definitions and rigs are never copied from the template; unmatched story characters keep their positions, and unmatched template characters are skipped. The operation remains local until the existing versioned scene-layout save action is used.

## Standalone prop designer

Open **Prop Designer** at `/prop-designer` to create and edit reusable props independently of a story scene. The editor covers dimensions, material, base color, image asset ID, and optional sprite-atlas mapping JSON. It previews the prop's dimensions and palette, while preserving atlas metadata for the production renderer. Create, update, and delete operations use the versioned prop library API; stale edits are rejected rather than silently overwriting newer versions. Deleting a library entry does not remove references from existing scenes.

## Reusable prop library API

Reusable prop definitions can be stored independently of any scene through the versioned API:

- `GET /api/v1/library/props?q=lantern` searches by prop ID or name.
- `POST /api/v1/library/props` creates a prop definition.
- `GET /api/v1/library/props/{prop_id}` retrieves a saved prop.
- `PUT /api/v1/library/props/{prop_id}` updates a prop with its `expected_version`.
- `DELETE /api/v1/library/props/{prop_id}` deletes a prop with its `expected_version`.

The library shares StoryRig's persistent director SQLite database. Version conflicts return HTTP 409 rather than overwriting a newer edit. A visual prop-authoring interface and scene/prop reuse controls are separate follow-up work.

## Reusable character designs

Open **Scene Studio** at `/scene-studio` and choose a pending-approval project and scene. The reusable character design panel can search saved designs, apply a saved visual definition to a character in the selected scene, and save the current character as a new reusable design. Applying a design preserves the story character ID and name and changes only its visual attributes in the local scene composition; use **Save scene layouts** to persist it. Saving a design creates a separate library entry and does not modify the story or approve the project. The library API uses versioned records to prevent stale updates.

## Image generation API

StoryRig can generate and register raster images through a separately configured OpenAI Images-compatible provider. Configure these environment variables before starting the server:

- `STORYRIG_IMAGE_API_KEY`: provider API key (required; never stored in the project config file).
- `STORYRIG_IMAGE_MODEL`: image model name supported by the provider (required).
- `STORYRIG_IMAGE_BASE_URL`: API base URL (defaults to `https://api.openai.com/v1`).
- `STORYRIG_IMAGE_TIMEOUT_SECONDS`: request timeout (defaults to 180 seconds).

Call `POST /api/v1/ai/images/generate` with a JSON body containing `prompt` and optional `name` and `tags`. The endpoint requests one image, accepts only a base64 image response, validates it through the existing image importer, and registers it in the asset library with `ai_generated` provenance and an explicit reminder to review provider terms. Generated files are subject to the existing image validation and size limits. Provider errors are not automatically retried because a timeout may occur after a paid request was accepted.

The Asset Library exposes this endpoint through its **Generate with AI** form, so generated artwork appears in the library immediately after validation. Each asset card also has **Use as scene background** controls: enter a pending project's story ID and scene ID, and StoryRig attaches the image as an environment layer using optimistic composition versioning. The scene's existing characters and layers are preserved. The Creator Character and Scene modes still return text concepts and image prompts rather than invoking image generation automatically. For an explicit per-scene generation request, call `POST /api/v1/ai/images/generate-for-scene` with `story_id`, `scene_id`, and the current `expected_version` from the scene composition record. This uses the validated scene visual brief, generates exactly one background, registers AI provenance and provider-terms metadata, then attaches it as an environment image layer while preserving existing vector scenery and characters. It rejects stale versions, approved projects, and scenes that already contain an image layer. This endpoint is opt-in and may incur provider charges; ordinary production preparation never calls it. A provider timeout is not automatically retried.

## Dialogue facial animation

Approved project timelines now include first-pass mouth animation for saved dialogue cues. If a cue has synthesized audio, StoryRig can use a locally installed Rhubarb Lip Sync executable for audio-based mouth-shape timing; otherwise it uses a lightweight text-informed approximation. Rhubarb is optional and is never downloaded or run as a remote service.

Configure:

- `STORYRIG_RHUBARB_PATH`: path to the Rhubarb executable (or a command available on `PATH`).
- `STORYRIG_RHUBARB_RECOGNIZER`: `pocketSphinx` for English (default) or `phonetic` for other languages.
- `STORYRIG_AUDIO_ROOT`: root directory containing generated dialogue audio (defaults to `.storyrig/audio`).

Rhubarb supports WAV and Ogg Vorbis input. Cues without a supported, available audio file use the text-informed fallback. Analysis runs locally against the existing audio file and the cue's authored text; StoryRig does not upload the audio to Rhubarb. Rhubarb is a separate third-party tool and retains its own license and distribution terms.

## Other creative modes

Character, Scene / world, Dialogue, and Anything use `POST /api/v1/ai/generate` in text mode with a mode-specific system prompt. Character and scene modes can produce visual descriptions and image-generation prompts.

## Security and runtime

The Creator is intended for the local StoryRig server. Keep the server bound to localhost and do not expose its unauthenticated generation endpoint to an untrusted network. Prompts and generated text are sent through the provider configured for StoryRig.


### Attaching an image to a scene through the API

The Asset Library uses `POST /api/v1/director/projects/{story_id}/scenes/{scene_id}/assets/background`. Supply `asset_id`, `expected_version`, and `updated_by`; optional placement fields are `x`, `y`, `width`, `height`, `layer_z_index`, `opacity`, and `parallax_factor`. The endpoint checks that the project is pending approval, the scene belongs to the draft, and the image exists in the asset registry. It creates a default scene composition if one does not yet exist, adds an image environment layer, and saves a new revision. A stale version returns HTTP 409; reload the composition before retrying.


## Editing environment image layers in Studio

The Studio scene composition editor includes an **Environment image layers** panel. It loads registered images from the Asset Library, adds an image layer to the selected project scene, and lets you select, reposition, resize, change depth order, opacity, and parallax, or remove the layer. Image markers can be dragged directly on the scene preview; numeric fields are available for exact placement and dimensions. Selected image layers also expose a corner resize handle that can be dragged on the preview. These edits are local to the current editor state until **Save project scenes** is used. Saving retains the existing optimistic version check and revision history; approved projects remain locked.

## Reordering environment layers in Studio

The **Environment layer order** panel lists the selected scene's image and vector environment layers with their current z-index. Select a layer and use **Move forward** or **Move backward** to exchange its order with the adjacent environment layer. Higher z-index values render in front. Equal-z layers retain deterministic ordering by their layer-list position. Reordering remains a local edit until **Save project scenes** is used.

### Editing vector environment shapes in Studio

Studio also provides an **Environment shapes** editor for rectangles and ellipses. Add a shape, select it, and edit its position, dimensions (or ellipse radii), fill, stroke, and stroke width. Drag its marker on the scene preview to reposition it. Select a shape to reveal a corner resize handle; dragging it updates rectangle dimensions or ellipse radii. Shapes are stored in the `environment-art` environment layer and rendered by the existing SVG scene renderer. Changes remain in the editor until **Save project scenes** is used; the normal composition version check and revision history still apply.

## Animating environment layers

Environment image and vector layers can now be animated by adding custom channels to a scene timeline. In the multi-clip editor, choose **New channel** and use the layer's exact ID in one of these channel names:

- `environment.<layer_id>.x`: horizontal offset in scene units.
- `environment.<layer_id>.y`: vertical offset in scene units.
- `environment.<layer_id>.opacity`: absolute opacity from 0 to 1.
- `environment.<layer_id>.scale`: uniform scale from 0.01 to 100.

For example, `environment.backdrop.x` moves the layer whose ID is `backdrop`. Keyframes interpolate through the existing timeline sampler, so the same animation works in frame previews and rendered sequences. Position channels are offsets from the saved layer placement; camera parallax remains applied. Invalid opacity or scale values are rejected during frame rendering. Timeline edits are saved independently with **Save timeline to project**.


## Recording environment animation in Studio

The **Environment animation** panel adds direct controls for image and vector layers. Select a layer, choose horizontal offset, vertical offset, opacity, or uniform scale, and move the playhead. The value field follows the interpolated value at that time when keys already exist; otherwise it starts from the layer's saved opacity or the neutral offset/scale. Enter a value and choose **Record environment keyframe**. Studio writes the corresponding `environment.<layer_id>.<property>` channel into the active timeline. Opacity is limited to 0–1 and scale to 0.01–100.

For a multi-clip timeline, the key is written in source time to the currently selected clip. For a single-clip timeline, it is recorded at the global playhead. The existing timeline save, revision history, undo/redo, and scene-frame preview paths are reused.


## Reviewing scene motion with a contact sheet

In Studio's animation timeline, choose **Render contact sheet** to sample the current scene and timeline at eight evenly spaced moments. The labeled PNG makes it easier to review blocking, camera framing, and motion progression without stepping through each frame. The preview uses the current editor state and is not saved into the project; regenerate it after making scene or timeline edits. The API bounds each request to at most 16 samples and returns it as a private, non-cacheable image.

## Opt-in production background generation

Production preparation remains provider-free by default. To allow it to generate missing scene backgrounds, submit the production workflow with an explicit JSON body:

```json
{
  "generate_missing_backgrounds": true,
  "max_generated_images": 3
}
```

The generation budget is bounded to 1–10 images per workflow (default 3). Existing hand-authored scene compositions and suitable registered library backgrounds are preserved and take precedence. Only scenes without a saved composition and without a sufficiently relevant library background are candidates. Each generated image uses that scene's validated visual brief, is registered with AI provenance and provider-terms metadata, and is attached as a background while retaining vector scenery and characters.

If image generation is not configured or a provider request or image validation fails, preparation records the scene-specific failure and keeps its deterministic vector scenery; the rest of production preparation continues. A request is made at most once per candidate scene and is not automatically retried. The workflow still stops at the existing human approval gate before rendering. AI generation may incur provider charges.



## Opt-in AI dialogue enrichment

Production preparation can fill dialogue only for scenes whose story draft has no spoken lines. Set `generate_missing_dialogue` to `true` in the production-workflow request body. StoryRig uses the configured story director provider once, validates the returned draft against the original brief, and copies dialogue only into previously silent scenes. Existing authored scene dialogue is never replaced, and an existing manual dialogue track takes precedence over generation. Generated lines are saved as a normal editable dialogue revision, synthesized through the configured TTS provider, and remain subject to the existing human approval gate. If the story director provider is unavailable or returns invalid output, the workflow records the failure and continues with authored dialogue; AI dialogue generation is disabled by default and may incur provider charges.


## Optional local Piper neural TTS

StoryRig supports Piper as an alternative local neural speech engine. Install the Piper CLI and download a compatible Piper `.onnx` voice model (and its matching model configuration file) separately. No model is downloaded automatically and no audio is sent to a hosted service.

Configure these environment variables before starting StoryRig:

- `STORYRIG_TTS_PROVIDER=piper` selects Piper; the default remains `espeak-ng`.
- `STORYRIG_PIPER_MODEL` is the path to the downloaded `.onnx` voice model.
- `STORYRIG_PIPER_PATH` optionally overrides the Piper executable path (default: `piper`).
- `STORYRIG_PIPER_VOICE_ID` optionally sets the voice ID shown in Studio (defaults to the model filename without extension).
- `STORYRIG_PIPER_LANGUAGE` optionally labels the voice in the catalog (default: `und`).

Piper currently supports WAV output in StoryRig. The configured model is exposed as one selectable voice; a request for a different voice is rejected instead of silently synthesizing with the wrong speaker. Per-cue speaking rate maps to Piper's length scale. Synthesis uses a private temporary output directory, a bounded process timeout, output-size validation, and WAV signature checks. Piper is a local system executable and voice model, not a Python package dependency. Check the model's license and redistribution terms before sharing generated assets.


## Multiple character-specific Piper voices

For stories with distinct speakers, configure several already-downloaded Piper models through `STORYRIG_PIPER_VOICES`. The value is a JSON object keyed by stable voice IDs; each entry requires a local `.onnx` model path and may include `language` and a Studio display `name`:

```json
{
  "maya": {
    "model": "C:/storyrig/voices/en_US-lessac-medium.onnx",
    "language": "en",
    "name": "Maya · warm"
  },
  "orin": {
    "model": "C:/storyrig/voices/en_GB-alan-medium.onnx",
    "language": "en",
    "name": "Orin · measured"
  }
}
```

Set `STORYRIG_TTS_PROVIDER=piper` and `STORYRIG_PIPER_VOICES` before starting the server. Each voice ID is routed to its own local model, appears in the existing voice catalog, and can be assigned through the existing speaker presets or cue-level override. Unknown IDs fail explicitly rather than falling back to another character's voice. The older single-model `STORYRIG_PIPER_MODEL` configuration remains supported when no registry is set. StoryRig does not download models; install them yourself, keep their model/config files together as required by Piper, and check each model's license before distribution.


## Production audio quality preflight

The final preparation stage verifies every referenced dialogue and production-audio file before the project reaches the approval gate. For WAV assets, it performs a read-only PCM signal inspection, bounded to the first 60 seconds or 1,000,000 frames per file, whichever comes first, and records full duration plus inspected duration, channel count, sample rate, peak level, RMS level, maximum absolute per-channel mean DC offset, and clipping ratio in the `check_audio` stage. It also detects when the WAV header declares more frames than the file actually contains and records a non-blocking truncation warning; this is distinct from the normal inspection limit applied to long files. A normalized DC offset of 0.05 or greater (5% of full scale) is flagged for review. The stage indicates when a longer file was only partially inspected. Near-silent, potentially clipped, or significantly DC-offset WAV files are reported as warnings for review in Studio; malformed or incomplete WAV headers are reported as unavailable diagnostics rather than failing production preparation. The check never changes source audio and does not bypass or block the existing human approval step. Compressed audio formats still receive path/existence validation but are not included in PCM signal metrics.


### Reviewing WAV diagnostics in Studio

After production preparation reaches the approval gate, Studio displays the `check_audio` results beneath the workflow status. The panel lists each inspected WAV file, its full and inspected duration, channel count, sample rate, peak, RMS, maximum absolute per-channel DC offset, clipped-sample ratio, whether inspection was partial, and an explicit `TRUNCATED WAV DATA` marker when the file ends before its declared frame count. Advisory warnings are shown as text and do not change the approval gate or source files. Older workflow records without signal metrics remain supported and simply show no diagnostics panel.


## Automatic camera framing

Automatic scene framing includes the full rotated bounds of loose props as well as the cast and attached props. Rotation is accounted for using the rectangle's axis-aligned world-space bounds, so a long prop held or placed diagonally is not clipped by a camera fitted to its unrotated dimensions. Manual camera settings remain an explicit override. The configured minimum zoom is a preferred floor rather than a hard limit: when the cast and props need a wider view, automatic framing can zoom out below it instead of cropping important subjects. The maximum zoom remains enforced, and manual camera settings remain unchanged.




## Dialogue scene coverage preflight

After dialogue authoring and speech synthesis, production preparation records scene-level coverage in the `author_dialogue` stage. A scene is covered when at least one timed dialogue cue overlaps its story-time interval. Studio reports the covered-scene count, the dialogue-cue count for each scene, and the IDs of scenes with no dialogue cues, so intentional quiet scenes can be distinguished from dialogue that may still need authoring. This is an advisory editorial aid: it does not invent lines, alter authored dialogue, or change the human approval gate.


### Dialogue cues outside scene intervals

The dialogue coverage preflight also identifies timed cues that do not overlap any scene interval. Studio lists their cue IDs as an advisory diagnostic so orphaned dialogue can be corrected during review. Cues that overlap a scene remain assigned even when they extend across a scene boundary; this check does not move, delete, or retime dialogue and does not affect the human approval gate.


## Accessible Studio actions

Dynamically generated controls in revision history, production-audio tracks, speaker presets, dialogue cues, and background synthesis jobs expose item-specific accessible names. Screen-reader users can distinguish which revision, track, speaker, cue, or job an Edit, Restore, Monitor, or Cancel action affects.



## Final MP4 quality report

After an approved production render completes, Studio carries the final MP4 quality report into the production workflow's `render_mp4` stage. The report summarizes sustained black-video and silent-audio segments, including segments continuing through the end of the media, the measured audio peak, likely clipping, and any advisory warnings. Segment time ranges are shown for review. These checks are advisory because black frames and silence may be intentional creative choices; decode and export validation remain separate, and the report never changes the approval gate or rewrites the rendered file. Older completed render jobs without a quality report remain supported.


## Automatic biome-specific scenery

The deterministic scene composer adds editable vector silhouettes based on the inferred scene biome. Forests receive layered tree canopies and trunks; deserts receive dune contours and cactus silhouettes; coastal scenes receive water bands, wave highlights, and shoreline rock; urban scenes receive building facades and windows; snowy scenes receive mountain ridges and snowcaps; caverns receive a ceiling profile, stalactites, and crystal accents; and grasslands receive rolling ground and grass strokes. These shapes are stored in the existing environment layer and use the normal Studio shape editor, timeline animation channels, and SVG renderer. They are deterministic starter scenery, not generated image assets, and can be edited or replaced before approval.

## Disposable dialogue voice audition

Dialogue Studio includes **Audition selected voice** beside the saved-cue synthesis and playback controls. Enter or select a line, choose a cue-level voice override or the speaker's default voice preset, and set its speaking rate to hear a sample before committing generated dialogue audio. The audition uses the same local speech provider and voice routing as normal synthesis.

The preview endpoint is `POST /api/v1/dialogue/voices/preview` and accepts the provider-neutral `SpeechSynthesisRequest` fields (`text`, `voice_id`, optional `speaking_rate`, and optional `output_format`). It streams the generated audio directly with private no-store headers. It does not create an audio file, update a dialogue cue, advance a dialogue revision, or change project approval status. Preview output is limited to 25 MiB per request.



## Applying saved scene templates

Open **Scene Template Designer** at `/scene-template-designer`, select a saved template, then choose a pending-approval project and a story scene with an existing saved composition. The designer shows the scene-composition version and asks for confirmation before applying.

Applying a template copies its environment layers, loose props, dimensions, and camera settings into the selected scene. StoryRig preserves the target scene ID and title and keeps its existing story-character definitions and rig/placement data. Other scenes are left unchanged. The operation uses optimistic version checking and is rejected for approved projects. If a project has no saved scene composition yet, use Scene Studio to auto-compose or save its scenes first.

The API endpoint is `POST /api/v1/director/projects/{story_id}/scenes/apply-template`. Its request includes `template_id`, `expected_template_version`, `scene_id`, `expected_version`, and `updated_by`.


## Full-story frame and dialogue preview

Studio's full-story timeline includes a dedicated 16:9 frame preview. Scrubbing or playing the story renders the selected scene at the global playhead, including static compositions that do not yet have animation clips. During playback, frame rendering is sampled at up to 10 frames per second while dialogue and production audio remain synchronized to the story clock.

Dialogue playback waits for browser audio metadata before reporting a duration or attempting playback. Malformed, empty, or unsupported audio is reported as an error instead of appearing as a misleading zero-second clip.
