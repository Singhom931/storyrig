# Socket-contact inverse kinematics

`solve_socket_contact` extends two-bone IK to solve the position of a named
attachment socket rather than assuming that the endpoint of the second segment
is the end effector.

## How it works

The solver evaluates the socket in the initial pose, transforms its offset from
the second segment's pivot into that segment's local frame, and treats that
offset as the effective second link. The law of cosines then determines the
two segment angles needed to place the socket at the requested world-space
target. This supports sockets attached to the second segment or any descendant,
including a hand socket attached beyond the forearm.

## Safety and limits

- The chain must be a direct parent-child pair with the child pivot at the
  parent's endpoint.
- The socket must be attached to the second segment or one of its descendants.
- Descendant local transforms and unrelated pose overrides are preserved.
- Unreachable targets are clamped and reported through `reachable`,
  `clamped`, and `distance_error`.

This is a deterministic planar, single-effector solve. It does not yet solve
multiple simultaneous contacts, collision avoidance, physical forces, or
whole-body balance. For a two-character handoff, evaluate the target actor's
socket first, then solve the driven actor's socket against that world position.
