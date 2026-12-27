# Choreography-aware collision diagnostics

A sampled scene frame can now accept an optional
`InteractionChoreography` alongside `include_collision_report=True`.
For each authored socket-to-socket contact active at the frame timestamp,
StoryRig maps the named sockets to their owning rig segments and excludes
that exact actor/segment pair from collision findings.

Only the contact's named segments are exempt, and only during the declared
contact interval. Other segment pairs remain fully checked. Unknown actors or
socket names fail clearly rather than silently suppressing unrelated geometry.
Contacts are not inferred from proximity, and this remains a QA exclusion
mechanism—not a physical contact solver or automatic collision correction.

Without a choreography object, collision QA behaves exactly as before.
