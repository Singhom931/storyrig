# Character performance retargeting

A built-in action is authored once in StoryRig's rig-channel vocabulary and
retargeted to a target character at use time. This keeps the action library
small and reusable instead of storing one copy per character.

## API

`retarget_performance(performance, rig, facing="right", strict=False)`
returns a `RetargetReport` containing a validated independent performance
copy and explicit channel diagnostics.

- Right-facing characters preserve authored channel names and angle values.
- Left-facing characters swap paired `*_l` and `*_r` segment suffixes and
  negate angular values to mirror the local pose.
- Root translation remains in world coordinates and is not negated.
- Unknown rig channels are retained and reported by default.
- Strict mode raises an error when a joint channel is unsupported.

## Scope and quality boundary

This is deterministic channel retargeting, not full inverse kinematics or
proportion-aware motion warping. It does not claim to preserve hand/foot
contacts when target limb lengths differ. That requires the next constraint
solver layer and visual QA. A caller should inspect `unmapped_channels`
before rendering; production pipelines should use strict mode for authored
templates whose complete rig compatibility is expected.

Retargeted results are copies. The shared library template is never mutated.
