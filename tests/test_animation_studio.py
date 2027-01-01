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
    assert 'id="choreography-template"' in html
    assert 'id="insert-choreography-template"' in html
    assert 'id="keyframes"' in html
    assert 'id="saveTimeline"' in html
    assert 'id="story"' in html
    assert 'id="scene"' in html
    assert 'id="start"' in html
    assert "/api/v1/animation/preview" in html
    assert "/api/v1/animation/actions/preview" in html
    assert "/api/v1/library/charai-characters/actions" in html
    assert "/api/v1/library/charai-characters/actions/templates" in html


def test_animation_api_registers_compile_and_preview_routes() -> None:
    paths = {route.path for route in router.routes}
    assert paths == {
        "/api/v1/animation/compile",
        "/api/v1/animation/preview",
        "/api/v1/animation/actions/preview",
        "/api/v1/animation/library/actions",
        "/api/v1/animation/library/resolve",
        "/api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach",
        "/api/v1/animation/library",
        "/api/v1/animation/library/{performance_id}",
        "/api/v1/animation/projects/{story_id}/scenes/{scene_id}/characters/{character_id}/attach-saved/{performance_id}",
    }


def test_animation_studio_manual_action_catalogue_previews_timeline() -> None:
    import pytest

    playwright_api = pytest.importorskip("playwright.sync_api")
    html = animation_studio_page().body.decode("utf-8")
    fixture = """
    <script>
    window.fetch = async (input, options = {}) => {
        const url = String(input);
        if (url === "/api/v1/library/charai-characters") {
            return new Response(JSON.stringify({
                count: 1,
                characters: [{definition: {id: "mara", name: "Mara", kind: "human"}}]
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/library/charai-characters/mara") {
            return new Response(JSON.stringify({
                definition: {id: "mara", name: "Mara", kind: "human", form: "skin"}
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/library/charai-characters/actions/templates?form=skin") {
            return new Response(JSON.stringify({
                count: 1, categories: ["social"],
                templates: [{
                    id: "greeting", name: "Greeting", category: "social",
                    description: "Wave, bow, and shake hands.", forms: ["skin"],
                    duration_seconds: 4,
                    actions: [
                        {time_seconds: 0, action: "hi()"},
                        {time_seconds: 1.1, action: "bow(deep=1.2)"},
                        {time_seconds: 2.3, action: "handshake()"}
                    ]
                }]
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/animation/library" && options.method === "POST") {
            return new Response(JSON.stringify({count: 0, performances: []}), {
                status: 201, headers: {"Content-Type": "application/json"}
            });
        }
        if (url === "/api/v1/animation/library") {
            const performances = window.__savedManualDefinition
                ? [{version: 1, definition: window.__savedManualDefinition}] : [];
            return new Response(JSON.stringify({count: performances.length, performances}), {
                status: 200, headers: {"Content-Type": "application/json"}
            });
        }
        if (url === "/api/v1/animation/library/actions" && options.method === "POST") {
            const request = JSON.parse(options.body);
            window.__manualSaveRequest = request;
            window.__savedManualDefinition = {
                id: request.performance_id, name: request.name, form: "skin",
                prompt: "Manually authored CharAI action timeline.",
                duration_seconds: request.duration_seconds,
                interpretation: ["bow", "wave"], actions: request.actions
            };
            return new Response(JSON.stringify({
                version: 1, definition: window.__savedManualDefinition
            }), {status: 201, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/animation/library/manual_greeting") {
            return new Response(JSON.stringify({
                version: 1,
                definition: {
                    id: "manual_greeting", name: "Manual greeting", form: "skin",
                    prompt: "Manually authored CharAI action timeline.",
                    duration_seconds: 6, interpretation: ["bow"],
                    actions: [{time_seconds: 1.5, action: "bow(deep=1.4)"}]
                }
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/library/charai-characters/actions") {
            return new Response(JSON.stringify({
                count: 2, categories: ["movement", "social"],
                actions: [
                    {
                        name: "bow", category: "social", channel: "body", kind: "module",
                        forms: ["skin", "puppet"],
                        parameters: [{name: "deep", type: "number", min: 0.5, max: 2}],
                        example: "bow(deep=1.4)"
                    },
                    {
                        name: "walk", category: "movement", channel: "body", kind: "builtin",
                        forms: ["skin", "puppet"],
                        parameters: [
                            {name: "to", type: "place", min: 0, max: 7680},
                            {name: "speed", type: "number", min: 0.5, max: 2},
                            {name: "gait", type: "enum", choices: ["stroll", "stride", "trot"]}
                        ],
                        example: "walk(to=900, speed=1.2, gait=stroll)"
                    }
                ]
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        if (url === "/api/v1/animation/actions/preview" && options.method === "POST") {
            const request = JSON.parse(options.body);
            window.__manualPreviewRequest = request;
            return new Response(JSON.stringify({
                character_id: "mara", character_name: "Mara",
                actions: request.actions, times: [0, 1, 2],
                frames: ["<svg xmlns='http://www.w3.org/2000/svg'/>",
                         "<svg xmlns='http://www.w3.org/2000/svg'/>",
                         "<svg xmlns='http://www.w3.org/2000/svg'/>"],
                engine: "CharAI", mode: "manual_action_timeline"
            }), {status: 200, headers: {"Content-Type": "application/json"}});
        }
        return new Response(JSON.stringify({detail: "Unexpected URL: " + url}), {
            status: 404, headers: {"Content-Type": "application/json"}
        });
    };
    </script>
    """
    html = html.replace("<script>", fixture + "<script>", 1)

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_content(html)
            page.locator("#action-catalog").get_by_text("bow · social").wait_for(
                state="visible", timeout=10000
            )
            page.locator("#actor").select_option("mara")
            page.locator("#choreography-template").select_option("greeting")
            page.locator("#insert-choreography-template").click()
            assert page.locator("#manual-keyframes tr").count() == 3
            assert "Greeting" in page.locator("#choreography-description").inner_text()
            page.locator("#clear-manual").click()
            walk_card = page.locator("#action-catalog .frame").filter(has_text="walk")
            walk_card.get_by_role("button", name="Customize").click()
            assert walk_card.locator("input[aria-label='to']").get_attribute("type") == "text"
            assert walk_card.locator("input[aria-label='speed']").get_attribute("type") == "number"
            assert walk_card.locator("select[aria-label='gait'] option").count() == 3
            page.locator("#manual-action-time").fill("1.5")
            card = page.locator("#action-catalog .frame").filter(has_text="bow")
            card.get_by_role("button", name="Customize").click()
            depth = card.locator(".action-customizer input[aria-label='deep']")
            depth.fill("3")
            card.get_by_role("button", name="Add customized action").click()
            assert "outside its allowed range" in page.locator("#manual-status").inner_text()
            assert page.locator("#manual-keyframes tr").count() == 0
            depth.fill("1.6")
            card.get_by_role("button", name="Add customized action").click()
            assert page.locator("#manual-keyframes tr").count() == 1
            assert "bow(deep=1.6)" in page.locator("#manual-keyframes").inner_text()
            page.locator("#preview-manual").click()
            page.get_by_text("Manual preview ready.", exact=False).wait_for(
                state="visible", timeout=10000
            )
            request = page.evaluate("window.__manualPreviewRequest")
            assert request["character_id"] == "mara"
            assert request["actions"] == [
                {"time_seconds": 1.5, "action": "bow(deep=1.6)"}
            ]
            assert page.locator("#frames img").count() == 3
            page.locator("#manual-performance-id").fill("manual_greeting")
            page.locator("#manual-performance-name").fill("Manual greeting")
            page.locator("#save-manual").click()
            page.get_by_text("Saved Manual greeting.", exact=False).wait_for(
                state="visible", timeout=10000
            )
            saved = page.evaluate("window.__manualSaveRequest")
            assert saved["performance_id"] == "manual_greeting"
            assert saved["actions"][0]["action"] == "bow(deep=1.6)"
            assert page.locator("#timelineEditor").is_visible()
            assert errors == []
        finally:
            browser.close()
