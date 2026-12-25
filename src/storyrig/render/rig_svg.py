from html import escape
from math import cos, radians, sin

from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.rig import (
    CharacterRig,
    RigPose,
    evaluate_rig,
    evaluate_sockets,
)


def render_rig_svg(
    definition: CharacterDefinition,
    rig: CharacterRig,
    pose: RigPose | None = None,
    *,
    canvas_width: int = 320,
    canvas_height: int = 360,
) -> str:
    """Render a rig as a deterministic, inspectable SVG preview."""
    if canvas_width <= 0 or canvas_height <= 0:
        raise ValueError("Canvas dimensions must be positive integers")
    if rig.character_id != definition.id:
        raise ValueError("Rig character_id must match the character definition")

    active_pose = pose or RigPose()
    segments = evaluate_rig(rig, active_pose)
    sockets = {socket.id: socket for socket in evaluate_sockets(rig, active_pose)}
    by_id = {segment.id: segment for segment in segments}
    torso = by_id["torso"]
    angle = radians(torso.angle_degrees)
    half_width = definition.torso_width / 2
    perpendicular = Vec2(x=-sin(angle) * half_width, y=cos(angle) * half_width)

    def point(x: float, y: float) -> tuple[float, float]:
        return canvas_width / 2 + x, canvas_height / 2 + y

    corners = [
        point(torso.start.x + perpendicular.x, torso.start.y + perpendicular.y),
        point(torso.start.x - perpendicular.x, torso.start.y - perpendicular.y),
        point(torso.end.x - perpendicular.x, torso.end.y - perpendicular.y),
        point(torso.end.x + perpendicular.x, torso.end.y + perpendicular.y),
    ]
    polygon = " ".join(f"{x:.3f},{y:.3f}" for x, y in corners)
    elements = [
        f'<polygon points="{polygon}" fill="#477DB8" '
        f'stroke="{definition.outline_color}" stroke-width="4" '
        'stroke-linejoin="round"/>'
    ]

    for segment in segments:
        if segment.id == "torso":
            continue
        start_x, start_y = point(segment.start.x, segment.start.y)
        end_x, end_y = point(segment.end.x, segment.end.y)
        elements.append(
            f'<line x1="{start_x:.3f}" y1="{start_y:.3f}" '
            f'x2="{end_x:.3f}" y2="{end_y:.3f}" '
            f'stroke="{segment.color}" stroke-width="{segment.thickness:.3f}" '
            'stroke-linecap="round"/>'
        )
        elements.append(
            f'<circle cx="{end_x:.3f}" cy="{end_y:.3f}" '
            f'r="{segment.thickness / 2:.3f}" '
            f'fill="{definition.skin_color}" '
            f'stroke="{definition.outline_color}" stroke-width="1.5"/>'
        )

    head = sockets["head"].position
    head_x, head_y = point(head.x, head.y)
    elements.append(
        f'<circle cx="{head_x:.3f}" cy="{head_y:.3f}" '
        f'r="{definition.head_radius}" fill="{definition.skin_color}" '
        f'stroke="{definition.outline_color}" stroke-width="4"/>'
    )

    title = escape(definition.name)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{canvas_width}" height="{canvas_height}" '
        f'viewBox="0 0 {canvas_width} {canvas_height}">\n'
        f'  <title>{title}</title>\n'
        f'  {"".join(elements)}\n'
        '</svg>'
    )
