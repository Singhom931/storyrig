from __future__ import annotations

# Ruff's import sorter misclassifies pathlib in this browser-test environment.
# ruff: noqa: I001

import pathlib

import pytest

from storyrig.project_browser import project_browser_page


STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"


def _serve_project_browser(page, html: str) -> None:
    page.route(
        "http://storyrig.test/projects",
        lambda route: route.fulfill(
            status=200,
            content_type="text/html",
            body=html,
        ),
    )
    for asset_name in ("api.js", "project-browser.js"):
        asset_path = STATIC_DIR / asset_name
        page.route(
            f"http://storyrig.test/static/{asset_name}",
            lambda route, _request, path=asset_path: route.fulfill(
                path=str(path),
                content_type="text/javascript",
            ),
        )


def test_project_browser_search_pagination_and_detail_are_safe_in_browser() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = project_browser_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.add_init_script(
                """
                window.storyRigRequests = [];
                window.fetch = async (input, init) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    window.storyRigRequests.push(url.pathname + url.search);
                    if (url.pathname.endsWith("/story%2Funsafe")) {
                        return new Response(JSON.stringify({project: {
                            story_id: "story/unsafe",
                            status: "pending_approval",
                            version: 7,
                            brief: { premise: "<img src=x onerror=alert(1)>" },
                            draft: { dialogue: ["<script>bad()</script>"] }
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    const offset = Number(url.searchParams.get("offset") || 0);
                    const ids = offset === 12
                        ? ["last-project"]
                        : ["story/unsafe", ...Array.from({length: 11}, (_, i) => "project-" + i)];
                    return new Response(JSON.stringify({
                        count: 13,
                        limit: 12,
                        offset,
                        projects: ids.map(story_id => ({
                            story_id,
                            status: "pending_approval",
                            version: 1,
                            updated_at: "2026-12-26T12:00:00Z"
                        }))
                    }), {status: 200, headers: {"Content-Type": "application/json"}});
                };
                """
            )
            _serve_project_browser(page, html)
            page.goto("http://storyrig.test/projects")
            page.get_by_role("status").wait_for()
            page.wait_for_function(
                "() => document.querySelectorAll('#projects article').length === 12"
            )
            assert page.locator("#status").inner_text() == "13 projects found."
            assert page.locator("#projects article").count() == 12

            page.get_by_role("button", name="Next").click()
            page.wait_for_function(
                "() => document.querySelector('#projects').textContent.includes('last-project')"
            )
            assert page.locator("#projects article").count() == 1
            assert "offset=12" in page.evaluate("window.storyRigRequests.at(-1)")

            page.get_by_role("button", name="Previous").click()
            page.wait_for_function(
                "() => document.querySelectorAll('#projects article').length === 12"
            )
            page.locator("#query").fill("lantern quest")
            page.locator("#project-status").select_option("pending_approval")
            page.get_by_role("button", name="Search").click()
            page.wait_for_function(
                "() => window.storyRigRequests.some(request => "
                "request.includes('q=lantern+quest') && "
                "request.includes('status=pending_approval'))"
            )

            page.get_by_role("button", name="Inspect project").first.click()
            page.wait_for_function(
                "() => document.querySelector('#detail-json').textContent.includes("
                "'onerror=alert(1)')"
            )
            assert page.locator("#detail").is_visible()
            assert page.locator("#detail img").count() == 0
            assert page.locator("#detail script").count() == 0
            assert (
                page.locator("#detail-json")
                .inner_text()
                .find("<script>bad()</script>")
                >= 0
            )
            page.get_by_role("button", name="Close details").click()
            assert page.locator("#detail").is_hidden()
        finally:
            browser.close()


def test_project_browser_ignores_stale_detail_responses_and_reports_errors() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = project_browser_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.add_init_script(
                """
                window.resolveSlowProject = null;
                window.fetch = async (input) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    if (url.pathname.endsWith("/slow-project")) {
                        return new Promise(resolve => {
                            window.resolveSlowProject = () => resolve(new Response(
                                JSON.stringify({project: {
                                    story_id: "slow-project",
                                    status: "pending_approval",
                                    version: 1,
                                    brief: {premise: "Late response"},
                                    draft: {}
                                }}),
                                {status: 200, headers: {"Content-Type": "application/json"}}
                            ));
                        });
                    }
                    if (url.pathname.endsWith("/missing-project")) {
                        return new Response(
                            JSON.stringify({detail: "Project not found."}),
                            {status: 404, headers: {"Content-Type": "application/json"}}
                        );
                    }
                    return new Response(JSON.stringify({
                        count: 2,
                        limit: 12,
                        offset: 0,
                        projects: [
                            {story_id: "slow-project", status: "pending_approval", version: 1},
                            {story_id: "missing-project", status: "pending_approval", version: 1}
                        ]
                    }), {status: 200, headers: {"Content-Type": "application/json"}});
                };
                """
            )
            _serve_project_browser(page, html)
            page.goto("http://storyrig.test/projects")
            page.wait_for_function(
                "() => document.querySelectorAll('#projects article').length === 2"
            )

            buttons = page.get_by_role("button", name="Inspect project")
            buttons.nth(0).click()
            page.wait_for_function("() => typeof window.resolveSlowProject === 'function'")
            buttons.nth(1).click()
            page.wait_for_function(
                "() => document.querySelector('#detail-meta').textContent.includes("
                "'Project not found.')"
            )
            page.evaluate("window.resolveSlowProject()")
            page.wait_for_timeout(50)
            assert page.locator("#detail-title").inner_text() == "missing-project"
            assert "Project not found." in page.locator("#detail-meta").inner_text()
            assert "Late response" not in page.locator("#detail-json").inner_text()

            buttons.nth(0).click()
            page.wait_for_function("() => typeof window.resolveSlowProject === 'function'")
            page.get_by_role("button", name="Close details").click()
            page.evaluate("window.resolveSlowProject()")
            page.wait_for_timeout(50)
            assert page.locator("#detail").is_hidden()
        finally:
            browser.close()


def test_project_browser_renders_saved_scene_previews_safely() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = project_browser_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.add_init_script(
                """
                window.scenePreviewPayload = null;
                window.revokedPreviewUrls = [];
                const revokeObjectURL = URL.revokeObjectURL.bind(URL);
                URL.revokeObjectURL = (url) => {
                    window.revokedPreviewUrls.push(url);
                    revokeObjectURL(url);
                };
                window.fetch = async (input, init = {}) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    if (url.pathname.endsWith("/director/projects")) {
                        return new Response(JSON.stringify({
                            count: 1, limit: 12, offset: 0,
                            projects: [{story_id: "demo", status: "pending_approval", version: 1}]
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/director/projects/demo")) {
                        return new Response(JSON.stringify({project: {
                            story_id: "demo",
                            brief: {title: "Demo story"},
                            draft: {scenes: [
                                {scene_id: "intro", title: "Intro <script>unsafe()</script>"},
                                {scene_id: "outro", title: "Outro"}
                            ]},
                            status: "approved", version: 1
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/studio/scenes/starter")) {
                        return new Response(JSON.stringify({scene: {
                            id: "starter", title: "Starter scene",
                            width: 1280, height: 720, characters: [], environment_layers: [],
                            loose_props: [], camera_mode: "auto"
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/director/projects/demo/scenes")) {
                        return new Response(JSON.stringify({
                            version: 3,
                            scene_requests: {
                                intro: {
                                    id: "intro",
                                    title: "Intro <script>unsafe()</script>",
                                    width: 1280,
                                    height: 720,
                                    characters: [{id: "hero"}],
                                    environment_layers: []
                                }
                            }
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/scenes/preview")) {
                        window.scenePreviewPayload = JSON.parse(init.body);
                        return new Response(JSON.stringify({
                            scene_id: "intro",
                            svg: '<svg xmlns="http://www.w3.org/2000/svg" ' +
                                'width="1280" height="720">' +
                                '<rect width="1280" height="720" ' +
                                'fill="#202b3a"/></svg>',
                            camera_viewport: {x: 0, y: 0, width: 1280, height: 720, zoom: 1}
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    return new Response(JSON.stringify({detail: "Unexpected request"}), {
                        status: 404, headers: {"Content-Type": "application/json"}
                    });
                };
                """
            )
            _serve_project_browser(page, html)
            page.goto("http://storyrig.test/projects")
            page.wait_for_function(
                "() => document.querySelectorAll('#projects article').length === 1"
            )
            page.get_by_role("button", name="Inspect scenes").click()
            page.wait_for_function(
                "() => document.querySelectorAll('#scene-list article').length === 2"
            )
            assert page.locator("#scene-inspector").is_visible()
            assert (
                page.locator("#scene-list h4").first.inner_text()
                == "Intro <script>unsafe()</script>"
            )
            assert page.locator("#scene-list h4").nth(1).inner_text() == "Outro"
            assert "starter previews for layouts not saved yet" in (
                page.locator("#scene-status").inner_text()
            )
            assert page.locator("#scene-list script").count() == 0
            assert "1280 × 720" in page.locator("#scene-list").inner_text()

            page.get_by_role("button", name="Preview scene").first.click()
            page.wait_for_function(
                "() => document.querySelector('#scene-list img').complete && "
                "document.querySelector('#scene-list img').naturalWidth === 1280"
            )
            image = page.locator("#scene-list img").first
            assert image.is_visible()
            assert image.get_attribute("alt") == "Preview of Intro <script>unsafe()</script>"
            assert image.evaluate("(node) => node.src.startsWith('blob:')")
            assert page.evaluate("window.scenePreviewPayload.id") == "intro"
            assert page.get_by_role("button", name="Refresh preview").is_visible()

            page.get_by_role("button", name="Close details").click()
            assert page.locator("#scene-inspector").is_hidden()
            assert page.evaluate("window.revokedPreviewUrls.length") == 1
        finally:
            browser.close()
