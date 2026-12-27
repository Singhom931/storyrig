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
