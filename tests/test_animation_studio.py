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
    assert 'id="savePerformance"' in html
    assert 'id="savedPerformance"' in html
    assert 'id="applySaved"' in html
    assert 'id="timelineEditor"' in html
    assert 'id="action-catalog"' in html
    assert 'id="action-category"' in html
    assert 'id="manual-keyframes"' in html
    assert 'id="preview-manual"' in html
    assert 'id="keyframes"' in html
    assert 'id="saveTimeline"' in html
    assert 'id="story"' in html
    assert 'id="scene"' in html
    assert 'id="start"' in html
    assert "/api/v1/animation/preview" in html
    assert "/api/v1/animation/actions/preview" in html
    assert "/api/v1/library/charai-characters/actions" in html


def test_animation_api_registers_compile_and_preview_routes() -> None:
    paths = {route.path for route in router.routes}
    assert paths == {
        "/api/v1/animation/compile",
        "/api/v1/animation/preview",
        "/api/v1/animation/actions/preview",
        "/api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach",
        "/api/v1/animation/library",
        "/api/v1/animation/library/{performance_id}",
        "/api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach-saved/{performance_id}",
    }
