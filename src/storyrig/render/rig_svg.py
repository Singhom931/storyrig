from html import escape
from math import cos, radians, sin

from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.props import (
    GripPose,
    PropAttachment,
    PropDefinition,
    evaluate_prop_attachment,
)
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
    prop_attachments: list[PropAttachment] | None = None,
    prop_definitions: dict[str, PropDefinition] | None = None,
    grip_poses: dict[str, GripPose] | None = None,
) -> str:
    """Render a rig, its attached props, and optional socket-driven hand grips."""
    if canvas_width <= 0 or canvas_height <= 0:
        raise ValueError("Canvas dimensions must be positive integers")
    if rig.character_id != definition.id:
        raise ValueError("Rig character_id must match the character definition")

    active_pose = pose or RigPose()
    attachments = prop_attachments or []
    definitions = prop_definitions or {}
    grips = grip_poses or {}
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

    # Finger strokes are a compact visual proxy until hands become full rig subtrees.
    for socket_id, grip in sorted(grips.items()):
        if socket_id not in sockets:
            raise ValueError(f"Grip pose references unknown socket '{socket_id}'")
        if socket_id not in {"left_hand", "right_hand"}:
            continue
        socket = sockets[socket_id]
        direction = radians(socket.angle_degrees + grip.wrist_angle_degrees)
        curl = grip.finger_curl
        hand_x, hand_y = socket.position.x, socket.position.y
        for finger_index in range(3):
            spread = (finger_index - 1) * 4.0
            start_local = Vec2(x=2.0, y=spread)
            end_local = Vec2(x=7.0 - 4.0 * curl, y=spread + 3.0 * curl)
            start_rotated = Vec2(
                x=start_local.x * cos(direction) - start_local.y * sin(direction),
                y=start_local.x * sin(direction) + start_local.y * cos(direction),
            )
            end_rotated = Vec2(
                x=end_local.x * cos(direction) - end_local.y * sin(direction),
                y=end_local.x * sin(direction) + end_local.y * cos(direction),
            )
            x1, y1 = point(hand_x + start_rotated.x, hand_y + start_rotated.y)
            x2, y2 = point(hand_x + end_rotated.x, hand_y + end_rotated.y)
            elements.append(
                f'<line data-grip="{escape(grip.id, quote=True)}" '
                f'x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
                f'stroke="{definition.skin_color}" stroke-width="2.2" '
                'stroke-linecap="round"/>'
            )

    for attachment in attachments:
        if attachment.prop_id not in definitions:
            raise ValueError(f"No prop definition supplied for '{attachment.prop_id}'")
        grip = grips.get(attachment.socket_id)
        transform = evaluate_prop_attachment(rig, attachment, active_pose, grip)
        prop = definitions[attachment.prop_id]
        x, y = point(transform.position.x, transform.position.y)
        elements.append(
            f'<g data-prop-id="{escape(prop.id, quote=True)}" '
            f'transform="translate({x:.3f} {y:.3f}) '
            f'rotate({transform.angle_degrees:.3f})">'
            f'<title>{escape(prop.name)}</title>'
            f'<rect x="{-prop.width / 2:.3f}" y="{-prop.height / 2:.3f}" '
            f'width="{prop.width:.3f}" height="{prop.height:.3f}" '
            f'rx="2" fill="{prop.color}" '
            f'stroke="{definition.outline_color}" stroke-width="2"/>'
            '</g>'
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
