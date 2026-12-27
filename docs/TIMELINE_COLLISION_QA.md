# Timeline-wide collision diagnostics

`analyze_timeline_collisions` evaluates inter-character collision diagnostics
at an explicit ordered list of timeline timestamps. Each sample is rendered
through the normal scene-frame evaluation path, so actor-scoped position and
joint channels, facing, IK constraints, and active choreography contact
exemptions are applied consistently with frame rendering.

The caller supplies sample times. They may be render-frame timestamps or a
coarser QA schedule; StoryRig does not silently choose a sampling rate. Times
must be strictly increasing and within the timeline duration. The report
summarizes frames checked, frames containing collisions, total findings,
maximum penetration, and a bounded list of timestamped segment collisions.

This is a sampled diagnostic, not a continuous-time guarantee: collisions
between supplied timestamps may be missed. Increase sampling density around
fast motion or use the actual render frame schedule for frame-accurate QA.
The analyzer does not resolve collisions or change authored motion.
