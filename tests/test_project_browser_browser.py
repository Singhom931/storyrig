from __future__ import annotations

import pytest

from storyrig.project_browser import project_browser_page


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
                window.fetch = async (input) => {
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
            page.route(
                "http://storyrig.test/projects",
                lambda route: route.fulfill(
                    status=200,
                    content_type="text/html",
                    body=html,
                ),
            )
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
