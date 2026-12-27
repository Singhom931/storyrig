# Per-frame collision diagnostics

Scene frame sampling can optionally include geometric collision findings for
the exact evaluated character poses at that timestamp:

`SceneFrameRequest(include_collision_report=True)`.

The returned `collision_report` uses the same schema and semantics as
`analyze_scene_collisions`: inter-character segment capsule intersections,
actor/segment identities, penetration depth, and a bounded findings list.
The analysis runs after timeline channels, character position/facing, and IK
constraints have been applied to the frame scene.

The option defaults to false, so existing frame rendering and response payloads
remain unchanged and do not pay the collision-analysis cost. This remains a
diagnostic rather than an automatic collision solver; intentional contact pairs
can be filtered by calling the lower-level analyzer directly with
`ignored_pairs`.
