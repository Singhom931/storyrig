# Deterministic two-bone inverse kinematics

`solve_two_bone_ik` solves a planar two-segment chain against a world-space
target. It returns a new `RigPose` and explicit reachability diagnostics.

## Supported chain

The selected segments must be a direct parent-child pair. The child pivot
must coincide with the parent's endpoint. This matches the default humanoid
arm and leg chains. The target represents the endpoint of the second segment;
for an arm, use the wrist/hand attachment position as the target.

## Reachability

Targets inside the chain's reachable annulus are solved with the law of
cosines. Targets outside that annulus are clamped to the nearest reachable
distance. `reachable`, `clamped`, and `distance_error` expose the outcome.
Choose `bend_direction=1` or `-1` to select the elbow/knee side.

## Scope

This is deterministic planar two-bone IK. It does not yet solve multi-contact
constraints, collision avoidance, pole-vector animation, 3D limbs, or
whole-body balance. It preserves unrelated pose overrides and does not mutate
the input pose.
