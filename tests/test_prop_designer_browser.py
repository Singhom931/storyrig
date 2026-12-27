# ruff: noqa: E501, I001
from __future__ import annotations

import pathlib

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.prop_designer import prop_designer_page


STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"


def test_prop_designer_route_and_browser_asset_are_registered() -> None:
    client = TestClient(app)
    response = client.get("/prop-designer")
    assert response.status_code == 200
    assert 'id="prop-form"' in response.text
    assert 'id="preview"' in response.text
    assert 'src="/static/prop-designer.js"' in response.text
    assert 'href="/character-designer"' in response.text
    assert 'href="/scene-studio"' in response.text
    assert 'href="/prop-designer"' in client.get("/").text
    assert client.get("/static/prop-designer.js").status_code in {200, 503}


def test_prop_designer_creates_updates_and_deletes_versioned_props() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = prop_designer_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.route(
                "http://storyrig.test/prop-designer",
                lambda route: route.fulfill(status=200, content_type="text/html", body=html),
            )
            for asset_name in ("api.js", "prop-designer.js"):
                page.route(
                    f"http://storyrig.test/static/{asset_name}",
                    lambda route, _request, path=STATIC_DIR / asset_name: route.fulfill(
                        path=str(path), content_type="text/javascript"
                    ),
                )
            page.add_init_script(
                """
                window.propRequests = [];
                window.propRecords = [{
                    definition: {
                        id: "lantern", name: "Lantern", width: 20, height: 40,
                        color: "#A87942", material: "metal", asset_id: "lantern_atlas",
                        sprite: {
                            region: {
                                source_width: 128, source_height: 64,
                                x: 0, y: 0, width: 32, height: 48
                            },
                            pivot_x: 0.5, pivot_y: 0.5
                        }
                    },
                    version: 1,
                    updated_at: "2026-12-27T12:00:00+00:00"
                }];
                window.fetch = async (input, init = {}) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    const method = init.method || "GET";
                    const body = init.body ? JSON.parse(init.body) : null;
                    window.propRequests.push({path: url.pathname, method, body});
                    if (url.pathname === "/api/v1/library/props" && method === "GET") {
                        const q = (url.searchParams.get("q") || "").toLowerCase();
                        const matches = window.propRecords.filter((item) =>
                            item.definition.name.toLowerCase().includes(q) ||
                            item.definition.id.toLowerCase().includes(q)
                        );
                        return new Response(JSON.stringify({
                            count: matches.length, props: matches
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/props/lantern" && method === "PUT") {
                        if (body.expected_version !== 1) {
                            return new Response(JSON.stringify({detail: "Version conflict"}), {status: 409});
                        }
                        const stored = {
                            definition: body.prop, version: 2,
                            updated_at: "2026-12-27T12:01:00+00:00"
                        };
                        window.propRecords[0] = stored;
                        return new Response(JSON.stringify(stored), {
                            status: 200, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/library/props" && method === "POST") {
                        const stored = {
                            definition: body, version: 1,
                            updated_at: "2026-12-27T12:02:00+00:00"
                        };
                        window.propRecords.push(stored);
                        return new Response(JSON.stringify(stored), {
                            status: 201, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/library/props/small_lantern" && method === "DELETE") {
                        if (body.expected_version !== 1) {
                            return new Response(JSON.stringify({detail: "Version conflict"}), {status: 409});
                        }
                        window.propRecords = window.propRecords.filter(
                            (item) => item.definition.id !== "small_lantern"
                        );
                        return new Response(null, {status: 204});
                    }
                    return new Response(JSON.stringify({detail: "Unexpected request"}), {status: 404});
                };
                """
            )
            page.goto("http://storyrig.test/prop-designer")
            page.wait_for_function(
                "() => document.querySelector('#prop-list button') !== null"
            )
            page.locator("#prop-list button").first.click()
            assert page.locator("#prop-id").is_editable() is False
            page.locator("#width").fill("25")
            assert page.locator("#preview-caption").inner_text().endswith("25 × 40")
            invalid_fields = page.evaluate(
                "() => Array.from(document.querySelector('#prop-form').elements) " +
                ".filter((field) => field.willValidate && !field.checkValidity()) " +
                ".map((field) => ({id: field.id, value: field.value, message: field.validationMessage}))"
            )
            assert invalid_fields == []
            page.get_by_role("button", name="Save changes").click()
            page.wait_for_function(
                "() => window.propRequests.some((item) => item.method === 'PUT')"
            )
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('Saved') || " +
                "document.querySelector('#status').textContent.includes('Could not save')"
            )
            assert page.locator("#status").inner_text().startswith("Saved"), (
                page.locator("#status").inner_text(),
                page.evaluate("window.propRequests"),
            )
            assert page.evaluate("window.propRecords[0].definition.width") == 25
            assert page.evaluate(
                "window.propRecords[0].definition.sprite.region.width"
            ) == 32
            update = page.evaluate(
                "window.propRequests.find((item) => item.method === 'PUT')"
            )
            assert update["body"]["expected_version"] == 1

            page.get_by_role("button", name="New prop").click()
            page.locator("#prop-id").fill("small_lantern")
            page.locator("#name").fill("Small lantern")
            page.locator("#asset-id").fill("lantern_atlas")
            page.locator("#sprite-json").fill(
                '{"region":{"source_width":128,"source_height":64,"x":0,"y":0,"width":32,"height":48}}'
            )
            page.get_by_role("button", name="Create prop").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 1')"
            )
            assert page.evaluate(
                "window.propRequests.some((item) => item.method === 'POST' && item.body.sprite.region.width === 32)"
            )

            page.on("dialog", lambda dialog: dialog.accept())
            page.get_by_role("button", name="Delete prop").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('Deleted')"
            )
            delete = page.evaluate(
                "window.propRequests.find((item) => item.method === 'DELETE')"
            )
            assert delete["body"]["expected_version"] == 1
            assert page.evaluate(
                "window.propRecords.every((item) => item.definition.id !== 'small_lantern')"
            )
        finally:
            browser.close()
