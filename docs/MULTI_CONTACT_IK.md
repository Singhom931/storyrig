# Multi-contact inverse kinematics

`solve_active_contact_set` composes multiple active choreography contact
windows into one deterministic solve. Each contact binding selects which
actor is driven and which two-bone chain should move its named socket toward
the other participant's socket.

## Supported composition

- Multiple independent limbs on one driven actor can satisfy separate contacts
  in the same frame.
- Contact activation follows the shared choreography timeline.
- The other participant acts as a stable anchor for each solve.
- All caller-owned poses are copied; per-contact reachability and endpoint
  error are returned.

## Determinism and constraints

This is a single-pass solver, not a global physics or optimization system.
To avoid order-dependent cyclic constraints, an actor cannot be both driven
and an anchor in the same active set. A driven chain can satisfy only one
active contact at a time. For example, one performer can reach two fixed
partners with left and right hands, but a mutually constrained two-actor
handshake requires a future iterative or coupled solver.

Unreachable targets remain clamped by the underlying socket-contact IK and
are reported through each result's `reachable`, `clamped`, and
`distance_error` fields.
