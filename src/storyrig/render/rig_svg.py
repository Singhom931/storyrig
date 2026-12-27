from html import escape
from math import cos, hypot, radians, sin

from storyrig.core.models import CharacterDefinition, Vec2
from storyrig.core.outfits import MaterialDefinition, OutfitDefinition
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
from storyrig.core.sprites import SpriteMapping


def _sprite_image(
    asset_id: str,
    sprite: SpriteMapping | None,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    default_pivot_x: float = 0,
    default_pivot_y: float = 0.5,
) -> str:
    """Render a full image or atlas crop into a destination rectangle."""
    if sprite is not None and not isinstance(sprite, SpriteMapping):
        sprite = SpriteMapping.model_validate(sprite)
    pivot_x = sprite.pivot_x if sprite else default_pivot_x
    pivot_y = sprite.pivot_y if sprite else default_pivot_y
    image_x = x - pivot_x * width
    image_y = y - pivot_y * height
    href = f"/api/v1/assets/{escape(asset_id, quote=True)}/file"
    if sprite and sprite.region:
        region = sprite.region
        return (
            f'<svg x="{image_x:.3f}" y="{image_y:.3f}" '
            f'width="{width:.3f}" height="{height:.3f}" '
            f'viewBox="{region.x} {region.y} {region.width} {region.height}" '
            'preserveAspectRatio="none">'
            f'<image x="0" y="0" width="{region.source_width}" '
            f'height="{region.source_height}" href="{href}"/>'
            "</svg>"
        )
    return (
        f'<image x="{image_x:.3f}" y="{image_y:.3f}" '
        f'width="{width:.3f}" height="{height:.3f}" '
        f'href="{href}" preserveAspectRatio="none"/>'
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
    outfit: OutfitDefinition | None = None,
    materials: dict[str, MaterialDefinition] | None = None,
    mouth_open: float = 0.0,
    mouth_round: float = 0.0,
    mouth_width: float = 0.7,
) -> str:
    """Render a rig with optional outfit materials, props, grips, and facial visemes."""
    if canvas_width <= 0 or canvas_height <= 0:
        raise ValueError("Canvas dimensions must be positive integers")
    if rig.character_id != definition.id:
        raise ValueError("Rig character_id must match the character definition")
    if not 0 <= mouth_open <= 1 or not 0 <= mouth_round <= 1:
        raise ValueError("Facial viseme values must be between zero and one")
    if not 0 <= mouth_width <= 1:
        raise ValueError("Mouth width must be between zero and one")

    active_pose = pose or RigPose()
    attachments = prop_attachments or []
    definitions = prop_definitions or {}
    grips = grip_poses or {}
    material_catalog = materials or {}
    torso_material = None
    segment_materials: dict[str, MaterialDefinition] = {}
    if outfit is not None:
        material_ids = set(outfit.segment_materials.values())
        if outfit.torso_material_id is not None:
            material_ids.add(outfit.torso_material_id)
        missing = sorted(material_ids - set(material_catalog))
        if missing:
            raise ValueError(f"Outfit references unknown materials: {missing}")
        if outfit.torso_material_id is not None:
            torso_material = material_catalog[outfit.torso_material_id]
        segment_materials = {
            segment_id: material_catalog[material_id]
            for segment_id, material_id in outfit.segment_materials.items()
        }

    segments = evaluate_rig(rig, active_pose)
    sockets = {socket.id: socket for socket in evaluate_sockets(rig, active_pose)}
    by_id = {segment.id: segment for segment in segments}
    rig_segments_by_id = {segment.id: segment for segment in rig.segments}
    torso = by_id["torso"]
    torso_sprite_asset_id = rig_segments_by_id["torso"].asset_id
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
    torso_fill = torso_material.color if torso_material else definition.clothing_color
    torso_outline = torso_material.outline_color if torso_material else definition.outline_color
    torso_stroke_width = 4 * torso_material.thickness_scale if torso_material else 4
    torso_asset_id = (torso_material.asset_id if torso_material else None) or (
        outfit.asset_id if outfit else None
    )
    texture_ids = {
        material.asset_id for material in segment_materials.values() if material.asset_id
    }
    if torso_asset_id:
        texture_ids.add(torso_asset_id)
    texture_ids.update(
        definitions[item.prop_id].asset_id
        for item in attachments
        if item.prop_id in definitions and definitions[item.prop_id].asset_id
    )
    definitions_svg = "".join(
        f'<pattern id="asset-{escape(asset_id, quote=True)}" '
        'patternUnits="userSpaceOnUse" width="64" height="64">'
        f'<image href="/api/v1/assets/{escape(asset_id, quote=True)}/file" '
        'width="64" height="64" preserveAspectRatio="xMidYMid slice"/>'
        "</pattern>"
        for asset_id in sorted(texture_ids)
    )
    if torso_asset_id:
        torso_fill = f"url(#asset-{torso_asset_id})"
    if torso_sprite_asset_id:
        torso_x, torso_y = point(torso.start.x, torso.start.y)
        torso_length = hypot(
            torso.end.x - torso.start.x,
            torso.end.y - torso.start.y,
        )
        elements = [
            f'<g data-rig-segment="torso" '
            f'data-asset-id="{escape(torso_sprite_asset_id, quote=True)}" '
            f'transform="translate({torso_x:.3f} {torso_y:.3f}) '
            f'rotate({torso.angle_degrees:.3f})">'
            + _sprite_image(
                torso_sprite_asset_id,
                rig_segments_by_id["torso"].sprite,
                x=0,
                y=0,
                width=torso_length,
                height=torso.thickness,
            )
            + "</g>"
        ]
    else:
        elements = [
            f'<polygon data-asset-id="{escape(torso_asset_id or "", quote=True)}" '
            f'points="{polygon}" fill="{torso_fill}" '
            f'stroke="{torso_outline}" stroke-width="{torso_stroke_width:.3f}" '
            'stroke-linejoin="round"/>'
        ]
        if outfit is None and torso_asset_id is None:
            torso_mid_x = sum(item[0] for item in corners) / 4
            torso_mid_y = sum(item[1] for item in corners) / 4
            if definition.clothing_style == "jacket":
                elements.append(
                    f'<path data-clothing="jacket" d="M{torso_mid_x:.3f} {torso_mid_y - definition.torso_height * 0.34:.3f} '  # noqa: E501
                    f'L{torso_mid_x:.3f} {torso_mid_y + definition.torso_height * 0.45:.3f}" '
                    f'stroke="{definition.clothing_accent_color}" stroke-width="2.5"/>'
                )
            elif definition.clothing_style == "coat":
                elements.append(
                    f'<path data-clothing="coat" d="M{torso_mid_x - definition.torso_width * 0.18:.3f} {torso_mid_y - definition.torso_height * 0.34:.3f} '  # noqa: E501
                    f"L{torso_mid_x:.3f} {torso_mid_y - definition.torso_height * 0.14:.3f} "
                    f'L{torso_mid_x + definition.torso_width * 0.18:.3f} {torso_mid_y - definition.torso_height * 0.34:.3f}" '  # noqa: E501
                    f'fill="{definition.clothing_accent_color}" stroke="{torso_outline}" stroke-width="1.5"/>'  # noqa: E501
                )
            elif definition.clothing_style == "robe":
                elements.append(
                    f'<path data-clothing="robe" d="M{torso_mid_x - definition.torso_width * 0.3:.3f} {torso_mid_y + definition.torso_height * 0.25:.3f} '  # noqa: E501
                    f"L{torso_mid_x:.3f} {torso_mid_y + definition.torso_height * 0.45:.3f} "
                    f'L{torso_mid_x + definition.torso_width * 0.3:.3f} {torso_mid_y + definition.torso_height * 0.25:.3f}" '  # noqa: E501
                    f'fill="{definition.clothing_accent_color}"/>'
                )

    for segment in segments:
        if segment.id == "torso":
            continue
        segment_definition = rig_segments_by_id[segment.id]
        start_x, start_y = point(segment.start.x, segment.start.y)
        end_x, end_y = point(segment.end.x, segment.end.y)
        material = segment_materials.get(segment.id)
        stroke = material.color if material else segment.color
        if material and material.asset_id:
            stroke = f"url(#asset-{material.asset_id})"
        thickness = segment.thickness * material.thickness_scale if material else segment.thickness
        if segment_definition.asset_id:
            sprite_length = hypot(
                segment.end.x - segment.start.x,
                segment.end.y - segment.start.y,
            )
            elements.append(
                f'<g data-rig-segment="{escape(segment.id, quote=True)}" '
                f'data-asset-id="{escape(segment_definition.asset_id, quote=True)}" '
                f'transform="translate({start_x:.3f} {start_y:.3f}) '
                f'rotate({segment.angle_degrees:.3f})">'
                + _sprite_image(
                    segment_definition.asset_id,
                    segment_definition.sprite,
                    x=0,
                    y=0,
                    width=sprite_length,
                    height=segment.thickness,
                )
                + "</g>"
            )
        else:
            elements.append(
                f'<line x1="{start_x:.3f}" y1="{start_y:.3f}" '
                f'x2="{end_x:.3f}" y2="{end_y:.3f}" '
                f'stroke="{stroke}" stroke-width="{thickness:.3f}" '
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
            f'data-asset-id="{escape(prop.asset_id or "", quote=True)}" '
            f'transform="translate({x:.3f} {y:.3f}) '
            f'rotate({transform.angle_degrees:.3f})">'
            f"<title>{escape(prop.name)}</title>"
            + (
                _sprite_image(
                    prop.asset_id,
                    prop.sprite,
                    x=0,
                    y=0,
                    width=prop.width,
                    height=prop.height,
                    default_pivot_x=0.5,
                    default_pivot_y=0.5,
                )
                if prop.asset_id
                else (
                    f'<rect x="{-prop.width / 2:.3f}" y="{-prop.height / 2:.3f}" '
                    f'width="{prop.width:.3f}" height="{prop.height:.3f}" '
                    f'rx="2" fill="{prop.color}" '
                    f'stroke="{definition.outline_color}" stroke-width="2"/>'
                )
            )
            + "</g>"
        )

    head = sockets["head"].position
    head_x, head_y = point(head.x, head.y)
    face_rx = definition.head_radius * (0.88 if definition.face_shape == "oval" else 1.0)
    face_ry = definition.head_radius * (1.08 if definition.face_shape == "oval" else 1.0)
    if definition.face_shape == "square":
        face_shape = (
            f"M{head_x - face_rx:.3f} {head_y - face_ry * 0.55:.3f} "
            f"Q{head_x - face_rx:.3f} {head_y - face_ry:.3f} {head_x:.3f} {head_y - face_ry:.3f} "
            f"Q{head_x + face_rx:.3f} {head_y - face_ry:.3f} {head_x + face_rx:.3f} {head_y - face_ry * 0.55:.3f} "  # noqa: E501
            f"L{head_x + face_rx * 0.82:.3f} {head_y + face_ry * 0.72:.3f} "
            f"Q{head_x:.3f} {head_y + face_ry * 1.15:.3f} {head_x - face_rx * 0.82:.3f} {head_y + face_ry * 0.72:.3f} Z"  # noqa: E501
        )
        elements.append(
            f'<path data-face-shape="square" d="{face_shape}" fill="{definition.skin_color}" '
            f'stroke="{definition.outline_color}" stroke-width="4" stroke-linejoin="round"/>'
        )
    else:
        elements.append(
            f'<ellipse data-face-shape="{definition.face_shape}" cx="{head_x:.3f}" cy="{head_y:.3f}" '  # noqa: E501
            f'rx="{face_rx:.3f}" ry="{face_ry:.3f}" fill="{definition.skin_color}" '
            f'stroke="{definition.outline_color}" stroke-width="4"/>'
        )
    hair_y = head_y - face_ry * 0.82
    hair = definition.hair_style
    if hair == "curly":
        curls = " ".join(
            f'<circle cx="{head_x + offset * definition.head_radius * 0.22:.3f}" cy="{hair_y + (offset % 2) * 2:.3f}" r="{definition.head_radius * 0.3:.3f}"/>'  # noqa: E501
            for offset in (-3, -2, -1, 0, 1, 2, 3)
        )
        elements.append(
            f'<g data-hair="curly" fill="{definition.hair_color}" stroke="{definition.outline_color}" stroke-width="1">{curls}</g>'  # noqa: E501
        )
    elif hair != "bald":
        if hair == "long":
            hair_path = (
                f"M{head_x - face_rx * 0.86:.3f} {hair_y:.3f} "
                f"Q{head_x:.3f} {hair_y - face_ry * 0.5:.3f} {head_x + face_rx * 0.86:.3f} {hair_y:.3f} "  # noqa: E501
                f"L{head_x + face_rx * 0.94:.3f} {head_y + face_ry * 0.65:.3f} "
                f"L{head_x + face_rx * 0.67:.3f} {head_y + face_ry * 0.65:.3f} "
                f"L{head_x + face_rx * 0.6:.3f} {hair_y + face_ry * 0.2:.3f} "
                f"Q{head_x:.3f} {hair_y - face_ry * 0.15:.3f} {head_x - face_rx * 0.6:.3f} {hair_y + face_ry * 0.2:.3f} "  # noqa: E501
                f"L{head_x - face_rx * 0.67:.3f} {head_y + face_ry * 0.65:.3f} "
                f"L{head_x - face_rx * 0.94:.3f} {head_y + face_ry * 0.65:.3f} Z"
            )
        else:
            sweep = (
                f" C{head_x + face_rx * 0.35:.3f} {hair_y - face_ry * 0.55:.3f} "
                f"{head_x + face_rx * 0.7:.3f} {hair_y - face_ry * 0.05:.3f} "
                f"{head_x + face_rx * 0.9:.3f} {hair_y + face_ry * 0.2:.3f}"
                if hair == "swept"
                else ""
            )
            hair_path = (
                f"M{head_x - face_rx:.3f} {hair_y + face_ry * 0.15:.3f} "
                f"Q{head_x - face_rx * 0.8:.3f} {hair_y - face_ry * 0.55:.3f} {head_x:.3f} {hair_y - face_ry * 0.1:.3f}"  # noqa: E501
                f"{sweep} L{head_x + face_rx * 0.75:.3f} {hair_y + face_ry * 0.38:.3f} "
                f"L{head_x - face_rx * 0.72:.3f} {hair_y + face_ry * 0.3:.3f} Z"
            )
        elements.append(
            f'<path data-hair="{hair}" d="{hair_path}" fill="{definition.hair_color}" '
            f'stroke="{definition.outline_color}" stroke-width="2" stroke-linejoin="round"/>'
        )
        if hair == "bun":
            elements.append(
                f'<circle data-hair="bun" cx="{head_x:.3f}" cy="{hair_y - face_ry * 0.35:.3f}" '
                f'r="{face_rx * 0.24:.3f}" fill="{definition.hair_color}" '
                f'stroke="{definition.outline_color}" stroke-width="2"/>'
            )
    eye_y = head_y - definition.head_radius * 0.12
    eye_offset = definition.head_radius * 0.34
    eye_radius = max(1.5, definition.head_radius * 0.075)
    for eye_x in (head_x - eye_offset, head_x + eye_offset):
        elements.append(
            f'<circle data-face="eye" cx="{eye_x:.3f}" cy="{eye_y:.3f}" '
            f'r="{eye_radius:.3f}" fill="{definition.eye_color}"/>'
        )
    mouth_y = head_y + definition.head_radius * 0.38
    mouth_rx = definition.head_radius * (0.16 + mouth_width * 0.22)
    mouth_rx *= 1.0 - mouth_round * 0.42
    mouth_ry = max(0.8, definition.head_radius * (0.025 + mouth_open * 0.28))
    elements.append(
        f'<ellipse data-face="mouth" data-mouth-open="{mouth_open:.3f}" '
        f'data-mouth-round="{mouth_round:.3f}" cx="{head_x:.3f}" '
        f'cy="{mouth_y:.3f}" rx="{mouth_rx:.3f}" ry="{mouth_ry:.3f}" '
        f'fill="{definition.outline_color}"/>'
    )

    title = escape(definition.name)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{canvas_width}" height="{canvas_height}" '
        f'data-asset-id="{escape(definition.asset_id or "", quote=True)}" '
        f'viewBox="0 0 {canvas_width} {canvas_height}">\n'
        f"  <title>{title}</title>\n"
        f"  <defs>{definitions_svg}</defs>\n"
        f"  {''.join(elements)}\n"
        "</svg>"
    )
