# Prompt-to-CharAI animation

StoryRig can turn a natural-language movement prompt into a timed sequence of
validated CharAI actions for a saved human, animal, or creature character.

## API

- `POST /api/v1/animation/compile` compiles a timeline without rendering.
- `POST /api/v1/animation/preview` compiles and renders a bounded contact sheet
  using the vendored CharAI Node engine.
- `POST /api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach`
  appends the compiled actions to a saved CharAI actor already placed in a
  project scene.

Compile and preview request:

```json
{
  "character_id": "saved_character_id",
  "prompt": "The hero runs forward, jumps, then waves hello.",
  "duration_seconds": 9
}
```

The compiler looks up the saved CharAI character and uses its skin/puppet form
to constrain the action sequence. The response contains actor identity, the
interpreted semantic beats, and timed CharAI action calls.

## Current supported prompt vocabulary

Movement and gestures include walk, run, jump, wave/greet, clap, bow,
celebrate, think, look around, cry, fight/block, reach, pick up, push, fall,
shrug, and lie down/rest. Multiple beats are ordered by their appearance in
the prompt. Timing is distributed across the requested duration.

## Scene attachment

The Animation Studio workspace at `/animation-studio` lets users select a
saved CharAI actor, generate a preview, and optionally attach that performance
to a project scene by entering its story ID and scene ID. The attachment
request includes the current scene-composition version; stale writes are
rejected rather than overwriting concurrent edits. The generated action times
are offset by the requested scene start time and persisted in the existing
scene composition, so normal scene rendering and production export can use
them. The attachment endpoint currently starts the performance at scene time
zero from the Studio UI.

## Safety and limitations

- Prompts are data only. They are never evaluated as JavaScript or CharAI script.
- Only actions in the renderer's validated CharAI action allowlist are emitted.
- Animal and creature puppets receive puppet-compatible actions; human-only
  action modules are not sent to puppets.
- This compiler composes existing CharAI actions into a custom sequence. It
  does not yet invent new joint curves, facial poses, or species-specific gait
  mechanics. That requires a later prompt-to-pose layer and renderer
  integration.
- The endpoints do not overwrite a saved character definition.
- An actor must already be present in the selected scene's CharAI cast.


## Reusable performance library

Prompt-generated performances can now be saved independently of a character.
They retain their CharAI form, duration, interpreted beats, and validated
timestamped actions in the same persistent SQLite database used by StoryRig.

- `POST /api/v1/animation/library` compiles and saves a named performance.
  Supply the normal prompt fields plus `performance_id` and `name`.
- `GET /api/v1/animation/library` lists saved performances; optional `q`
  searches names and source prompts.
- `GET /api/v1/animation/library/{performance_id}` reads one saved version.
- `PUT /api/v1/animation/library/{performance_id}` replaces a saved performance name, duration, interpretation, and ordered timestamped action keyframes. Supply `expected_version`; stale edits return a conflict.
- `DELETE /api/v1/animation/library/{performance_id}` requires its
  `expected_version` to prevent stale deletion.
- `POST /api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach-saved/{performance_id}`
  applies a saved performance to a compatible actor already placed in the
  scene. It checks form compatibility, scene duration, action limits, and the
  current scene-composition version before saving.

A saved skin performance can be reused by other skin characters; a saved
puppet performance can be reused by animal or creature puppets. Puppet
definitions reject human-only action modules. Library updates use optimistic
version checks, and saving a duplicate ID returns a conflict rather than
silently replacing the existing performance. The Animation Studio timeline
editor loads a saved version, lets users add/remove keyframes and edit their
times and validated CharAI action calls, then saves the complete timeline as a
new version. Keyframe times must be unique, ordered, and within the performance
duration; the action allowlist and puppet compatibility rules still apply.
