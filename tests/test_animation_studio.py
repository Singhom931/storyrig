from __future__ import annotations

from storyrig.animation_studio import animation_studio_page
from storyrig.api.animation import router


def test_animation_studio_exposes_saved_character_prompt_and_preview_controls() -> None:
    page = animation_studio_page()
    html = page.body.decode("utf-8")
    assert 'id="actor"' in html
    assert 'id="prompt"' in html
    assert 'id="duration"' in html
    assert 'id="preview"' in html
    assert 'id="attach"' in html
    assert 'id="story"' in html
    assert 'id="scene"' in html
    assert "/api/v1/animation/preview" in html


def test_animation_api_registers_compile_and_preview_routes() -> None:
    paths = {route.path for route in router.routes}
    assert paths == {\n        "/api/v1/animation/compile",\n        "/api/v1/animation/preview",\n        "/api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach",\n    }
