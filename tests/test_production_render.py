from __future__ import annotations

import pytest

from storyrig.core.director import (
    DirectorSceneDraft,
    StoryDraft,
    approve_story_draft,
)
from storyrig.core.production import compile_production_manifest
from storyrig.render.production import build_production_render_requests
from storyrig.render.scene_svg import ScenePreviewRequest


def make_manifest():
    draft = StoryDraft(
        story_id="render_short",
        title="Render short",
        scenes=[
            DirectorSceneDraft(
                scene_id="opening",
                title="Opening",
                summary="The story begins.",
                dramatic_purpose="Introduce the setting.",
                duration_seconds=4,
                character_ids=["hero"],
            ),
            DirectorSceneDraft(
                scene_id="ending",
                title="Ending",
                summary="The story ends.",
                dramatic_purpose="Resolve the story.",
                duration_seconds=6,
                character_ids=["hero"],
            ),
        ],
    )
    approved = approve_story_draft(
        draft, approved_by="test-editor", confirmation=True
    )
    return compile_production_manifest(approved)


def compositions():
    return {
        scene_id: ScenePreviewRequest(
            id=scene_id,
            title=scene_id.title(),
            width=320,
            height=180,
        )
        for scene_id in ("opening", "ending")
    }


def test_builds_render_requests_in_manifest_order_with_local_durations():
    manifest = make_manifest()

    requests = build_production_render_requests(
        manifest, compositions(), fps=12
    )

    assert [request.scene.id for request in requests] == ["opening", "ending"]
    assert [request.timeline.duration_seconds for request in requests] == [4, 6]
    assert [request.fps for request in requests] == [12, 12]


def test_requires_a_composition_for_every_manifest_scene():
    manifest = make_manifest()
    supplied = compositions()
    supplied.pop("ending")

    with pytest.raises(ValueError, match="Missing scene compositions: ending"):
        build_production_render_requests(manifest, supplied)


def test_rejects_unexpected_scene_compositions():
    manifest = make_manifest()
    supplied = compositions()
    supplied["bonus"] = supplied.pop("ending")

    with pytest.raises(ValueError, match="Unknown scene compositions: bonus"):
        build_production_render_requests(manifest, supplied)


def test_composition_id_must_match_its_manifest_key():
    manifest = make_manifest()
    supplied = compositions()
    supplied["opening"] = ScenePreviewRequest(
        id="wrong_id", title="Wrong", width=320, height=180
    )

    with pytest.raises(ValueError, match="must match"):
        build_production_render_requests(manifest, supplied)


def test_render_frame_limit_is_validated_per_scene():
    manifest = make_manifest()

    with pytest.raises(ValueError, match="exceeding max_frames=2"):
        build_production_render_requests(
            manifest, compositions(), fps=24, max_frames_per_scene=2
        )
