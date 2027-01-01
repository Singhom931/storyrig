# Built-in action performance library

StoryRig includes a small curated set of deterministic performances that can
be reused by scene plans and higher-level directing agents:

- `idle_breathing`: subtle looping body movement.
- `wave_right`: anticipation, two wrist beats and recovery.
- `nod_yes`: a compact affirmative nod with a soft overshoot.
- `shrug_question`: symmetric shoulder/arm lift, hold and recovery.
- `celebrate`: raised arms and a light body bounce.
- `point_right`: prepare, extend, hold and recover.

The library is intentionally data-driven. Each action is an
`ActionPerformance` built from the existing `AnimationTrack` and
`PerformancePhase` primitives. No model inference or renderer initialization
is needed to retrieve or sample a template.

## API

- `list_action_performances()` returns IDs, names, durations, loop flags and tags.
- `get_action_performance(id)` returns an independent deep copy, so a caller
  can customize a performance without mutating the shared library.
- `sample_performance(performance, time_seconds)` evaluates its channels.

## Coordinate and rig conventions

Channels use existing rig segment IDs, for example
`joint.upper_arm_r`, `joint.forearm_r`, `joint.torso` and `root.y`.
The templates are deliberately conservative starting points, not universal
motion capture. Character proportions, facing direction, style and action
context will need retargeting and visual QA before production use.

## Performance strategy

Prefer these templates for common actions and parameterize/retarget them per
character. Reserve generative models for genuinely novel motion or art assets.
That keeps repeated scenes cheap, reproducible and consistent while leaving
the renderer deterministic.


## Story action fallback and on-demand performance reuse

The story director should prefer a validated CharAI action call when one exists.
Bare names from model output are normalized to calls (for example, `nod` to
`nod()`). Actions that need structured ownership, such as pickup, release, and
handover, are compiled through StoryRig's typed prop-interaction fields instead
of being left as untracked renderer side effects.

When a CharAI call is unavailable or incomplete, the director maps the semantic
beat to a registered native StoryRig motion where possible. This preserves
important story beats without weakening the CharAI safe-action validator.

For reusable CharAI performances, the prompt compiler composes supported action
primitives into a bounded timeline. The API endpoint
`POST /api/v1/animation/library/resolve` compiles a prompt on first use, validates
the resulting action sequence, and stores it in the versioned SQLite performance
library. Repeating the same normalized prompt for the same character form and
duration returns the stored version instead of compiling another copy. The
existing preview and attach-saved endpoints can then be used to review and reuse
that performance.

The on-demand resolver first composes installed safe primitives. If the prompt
is outside the deterministic compiler, it can ask the explicitly configured
StoryRig director provider to compose a new sequence from the installed safe
CharAI action catalogue. The result is validated against the action DSL and
character form before it is persisted. This does not execute arbitrary renderer
code or invent new CharAI engine primitives. Truly novel movements that need new
rig channels still require a native performance implementation, visual preview,
validation, and then saving to the reusable library.
