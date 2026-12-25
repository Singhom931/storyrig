from html import escape

from storyrig.core.models import CharacterDefinition, CharacterState


def render_character_svg(definition: CharacterDefinition, state: CharacterState,
                         *, canvas_width: int = 320, canvas_height: int = 360) -> str:
    x, y = state.position.x, state.position.y
    head_y = -definition.torso_height / 2 - definition.head_radius - 5
    top, bottom = -definition.torso_height / 2, definition.torso_height / 2
    half = definition.torso_width / 2
    name = escape(definition.name)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{canvas_width}" height="{canvas_height}" viewBox="0 0 {canvas_width} {canvas_height}">
  <g transform="translate({canvas_width / 2 + x} {canvas_height / 2 + y})" stroke="{definition.outline_color}" stroke-width="4" stroke-linejoin="round">
    <circle cx="0" cy="{head_y}" r="{definition.head_radius}" fill="{definition.skin_color}"/>
    <path d="M {-half} {top} L {half} {top} L {half * .78} {bottom} L {-half * .78} {bottom} Z" fill="#477DB8"/>
    <path d="M {-half * .8} {bottom} L {-half * .55} {bottom + 58} M {half * .8} {bottom} L {half * .55} {bottom + 58}" fill="none"/>
    <path d="M {-half} {top + 8} L {-half - 22} {top + 42} M {half} {top + 8} L {half + 22} {top + 42}" fill="none"/>
  </g><title>{name}</title>
</svg>'''
