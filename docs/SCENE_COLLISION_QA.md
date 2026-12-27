# Scene collision diagnostics

The scene collision analyzer evaluates each character rig, including existing
IK constraints, and checks inter-character bone overlap using capsule geometry.
A segment's capsule radius is half its configured thickness. Findings identify
the actor/segment pair, centerline distance and penetration depth.

Authored contacts can be excluded with exact actor/segment pairs. Exclusions
are narrow: ignoring one hand-to-hand pair does not hide other intersections
between those characters. An actor and segment broad phase avoids most
unnecessary distance calculations, and results are sorted by deepest
penetration and capped to keep reports bounded.

This is a geometric diagnostic, not a physics engine. It does not move
characters, resolve collisions, infer intentional contact automatically, or
model props, soft bodies, cloth or deformation. Run it after choreography and
IK solving to flag likely inter-character intersections for correction or
human review.
