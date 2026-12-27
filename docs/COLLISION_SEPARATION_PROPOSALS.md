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
