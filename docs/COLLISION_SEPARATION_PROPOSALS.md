# Collision separation proposals

`suggest_collision_separation` converts a scene collision report into
bounded, non-applied root translation suggestions. For each colliding actor
pair it uses the actors' root-position direction and the deepest reported
segment penetration. Both movable actors share the suggested displacement; if
only one is movable, that actor receives the full pair displacement.

Suggestions from multiple actor pairs are accumulated and each actor's final
offset is clamped to the configured maximum. Callers can restrict movement to
an explicit set of actor IDs. The returned proposal records how many reported
segment collisions were considered and whether the source report was
truncated.

These suggestions are intentionally conservative and coarse. They do not
solve articulated limb intersections, preserve a particular hand contact,
account for props or secondary motion, or guarantee a collision-free result.
They do not mutate the scene. A caller should apply a proposal to a copy,
re-run frame/timeline collision QA, and retain or reject the adjustment based
on the resulting report. For scenes with choreography, use the frame's
choreography-aware report as the proposal input so named contact exemptions
are respected.

## Applying a proposal safely

`apply_collision_separation_proposal` applies the suggested root offsets to a
new `ScenePreviewRequest` copy. The original scene remains unchanged, and
unknown or duplicate actor offsets are rejected. The resulting candidate is
not assumed to be valid: run `analyze_scene_collisions` again and compare the
new report before accepting it. This root-only operation does not recompute
the authored animation or solve limb-level constraints.

## Validating a correction

`evaluate_collision_separation` applies a proposal to a copied scene and
runs collision QA again. It accepts the candidate only when both the total
collision count and maximum penetration are no worse, with at least one of
those metrics strictly improved. If either metric worsens, or the proposal is
a no-op, the result returns the original scene and `accepted=False`.

The helper can receive a precomputed `before_report` and the same exact
`ignored_pairs` used by the caller's contact-aware analysis. It reuses those
exclusions for the after-report as well. This is a conservative single-step
gate, not an iterative optimizer: it does not guarantee collision freedom,
preserve every animation constraint, or search alternate offsets.


## Correcting collisions across a timeline

`suggest_timeline_collision_separation` analyzes an explicit ordered sample
schedule and aggregates the deepest observed penetration for each colliding
actor/segment pair. It produces a bounded root-offset proposal from those
multi-frame findings; it does not assume that a correction safe in one frame
will be safe throughout the sequence.

Always pass that proposal to `evaluate_timeline_collision_separation` with
the same timeline, sample schedule, choreography, and collision tolerance.
The evaluator applies the offsets to a copied base scene, re-renders every
sampled frame, and accepts only if the total collision count and maximum
penetration are both non-increasing and at least one improves. It returns the
original scene on rejection. The schedule is explicit and bounded by the
timeline collision analyzer's 10,000-sample limit.

This is still a conservative root-translation correction, not a continuous
physics solver. It cannot guarantee that unsampled in-between frames are
collision-free, and actor-position channels that override base placement can
make a root-only correction ineffective. Increase sampling density for
production validation and retain authored contact exclusions through the
same choreography input.

## Preserving authored choreography contacts

When timeline correction evaluation receives an `InteractionChoreography`,
it also measures every active socket-to-socket contact at the requested sample
times. Actor root position, facing, animation channels, and configured/director
IK are resolved through the same character-state evaluation helper used by
scene rendering.

A candidate is rejected if it increases the distance of any active contact at
any sampled time (within the configurable `contact_tolerance`). This is an
additional acceptance gate; it does not solve contact IK or guarantee
continuous contact between samples. Use a sufficiently dense sample schedule
and run the coupled contact IK solver when the pose itself needs correction.
