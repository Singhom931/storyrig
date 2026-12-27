# Interaction choreography

StoryRig can coordinate reusable performances for multiple actors on one
shared timeline. Each participant references an existing `ActionPerformance`
and may start at a different timeline offset. Named socket-to-socket contact
windows describe when an interaction is intended to occur.

## Example use

A handoff can be authored as two performances (giver and receiver) plus a
`prop_contact` window connecting the giver's `right_hand` socket to the
receiver's `left_hand` socket. Sampling at a single timeline time returns
both actor channel samples and the currently active shared contact IDs.

## Determinism

- All participants are sampled from the same clamped choreography clock.
- Participant offsets are translated into local performance time.
- Contact windows use global choreography time.
- Marker events are namespaced by actor ID.
- The source performances are not mutated.

## Important boundary

This is synchronized performance composition and contact metadata, not a
physical or inverse-kinematics solver. It does not yet move sockets together,
preserve hand grips under different body proportions, or simulate collision
response. Those require a separate deterministic constraint-solving layer
and visual regression tests. The contact records provide stable inputs for
that future solver rather than pretending that contact has already been
physically enforced.
