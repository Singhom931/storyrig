from html import escape

from storyrig.core.models import CharacterDefinition, CharacterState


def render_character_svg(
    definition: CharacterDefinition,
    state: CharacterState,
    *,
    canvas_width: int = 320,
    canvas_height: int = 360,
) -> str:
    if canvas_width <= 0 or canvas_height <= 0:
        raise ValueError("Canvas dimensions must be positive integers")

    x, y = state.position.x, state.position.y
    head_y = -definition.torso_height / 2 - definition.head_radius - 5
    top = -definition.torso_height / 2
    bottom = definition.torso_height / 2
    half = definition.torso_width / 2
    name = escape(definition.name)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{canvas_width}" height="{canvas_height}" '
        f'viewBox="0 0 {canvas_width} {canvas_height}">\n'
        '  <g\n'
        f'    transform="translate({canvas_width / 2 + x} {canvas_height / 2 + y})"\n'
        f'    stroke="{definition.outline_color}" stroke-width="4" '
        'stroke-linejoin="round">\n'
        f'    <circle cx="0" cy="{head_y}" r="{definition.head_radius}" '
        f'fill="{definition.skin_color}"/>\n'
        f'    <path d="M {-half} {top} L {half} {top} '
        f'L {half * 0.78} {bottom} L {-half * 0.78} {bottom} Z" '
        'fill="#477DB8"/>\n'
        f'    <path d="M {-half * 0.8} {bottom} L {-half * 0.55} {bottom + 58} '
        f'M {half * 0.8} {bottom} L {half * 0.55} {bottom + 58}" '
        'fill="none"/>\n'
        f'    <path d="M {-half} {top + 8} L {-half - 22} {top + 42} '
        f'M {half} {top + 8} L {half + 22} {top + 42}" fill="none"/>\n'
        f'  </g><title>{name}</title>\n'
        '</svg>'
    )
