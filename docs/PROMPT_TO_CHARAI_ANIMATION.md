# Prompt-to-CharAI animation

StoryRig can turn a natural-language movement prompt into a timed sequence of
validated CharAI actions for a saved human, animal, or creature character.

## API

`POST /api/v1/animation/compile` compiles a timeline without rendering.\n\n`POST /api/v1/animation/preview` compiles and renders a bounded contact sheet using the vendored CharAI Node engine.

```json
{
  "character_id": "saved_character_id",
  "prompt": "The hero runs forward, jumps, then waves hello.",
  "duration_seconds": 9
}
```

The compiler looks up the saved CharAI character and uses its skin/puppet form
to constrain the action sequence. The response contains actor identity, the
interpreted semantic beats, and timed CharAI action calls ready to preview or
attach to a scene.

## Current supported prompt vocabulary

Movement and gestures include walk, run, jump, wave/greet, clap, bow,
celebrate, think, look around, cry, fight/block, reach, pick up, push, fall,
shrug, and lie down/rest. Multiple beats are ordered by their appearance in
the prompt. Timing is distributed across the requested duration.

## Safety and limitations

- Prompts are data only. They are never evaluated as JavaScript or CharAI script.
- Only actions in the renderer's validated CharAI action allowlist are emitted.
- Animal and creature puppets receive puppet-compatible actions; human-only
  action modules are not sent to puppets.
- The first compiler composes existing CharAI actions into a custom sequence.
  It does not yet invent new joint curves, facial poses, or species-specific
  gait mechanics. That requires a later prompt-to-pose layer and renderer
  integration.
- The endpoint compiles a preview-ready sequence; it does not overwrite a
  saved character or silently modify a production scene.

## Next integration

The next Studio layer should let users select a saved CharAI actor, enter a
prompt, preview the compiled timeline through the CharAI renderer, adjust beat
timing, and save the performance as a reusable animation asset.
