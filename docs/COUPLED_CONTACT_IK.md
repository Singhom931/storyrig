# Coupled contact inverse kinematics

`solve_coupled_contact_set` solves both participants in each active
choreography contact. Rather than fixing one actor as an anchor, it computes
the midpoint between the two initial socket positions and solves both
effectors toward that shared target.

## Supported behavior

- Both participants move to satisfy a contact.
- Multiple independent contacts can be solved in one pass, including both
  hands of two characters.
- Contact windows follow the shared choreography timeline.
- Input poses are copied, and each contact reports reachability, clamping,
  final socket separation, and convergence.

## Constraint safety

Multiple active contacts must use independent IK root chains per actor.
Duplicate roots and ancestor-overlapping roots are rejected because changing
an ancestor would move the pivot of another solved chain. Unreachable
midpoints are clamped by socket-contact IK and remain visible in diagnostics.

This is deterministic positional IK, not rigid-body physics. It does not
model forces, friction, collision response, balance, or prop dynamics.
