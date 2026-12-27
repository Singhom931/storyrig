# ruff: noqa: E501, I001
from __future__ import annotations

import pathlib

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.character_designer import character_designer_page


STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"


def test_character_designer_route_and_browser_asset_are_registered() -> None:
    client = TestClient(app)
    response = client.get("/character-designer")
    assert response.status_code == 200
    assert 'id="design-form"' in response.text
    assert 'id="preview"' in response.text
    assert 'src="/static/character-designer.js"' in response.text
    assert client.get("/static/character-designer.js").status_code in {200, 503}


def test_character_designer_creates_and_version_updates_library_designs() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = character_designer_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.route(
                "http://storyrig.test/character-designer",
                lambda route: route.fulfill(status=200, content_type="text/html", body=html),
            )
            for asset_name in ("api.js", "character-designer.js"):
                page.route(
                    f"http://storyrig.test/static/{asset_name}",
                    lambda route, _request, path=STATIC_DIR / asset_name: route.fulfill(
                        path=str(path), content_type="text/javascript"
                    ),
                )
            page.add_init_script(
                """
                window.characterRequests = [];
                window.characterRecords = [{
                    definition: {
                        id: "mara", name: "Mara", head_radius: 24, face_shape: "round",
                        torso_width: 42, torso_height: 58, skin_color: "#E8B98A",
                        outline_color: "#20242B", hair_style: "long", hair_color: "#6A2C70",
                        eye_color: "#20242B", clothing_style: "jacket",
                        clothing_color: "#167C80", clothing_accent_color: "#F0C75E",
                        shape: "geometric"
                    },
                    version: 1,
                    updated_at: "2026-12-27T12:00:00+00:00"
                }];
                window.fetch = async (input, init = {}) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    const method = init.method || "GET";
                    window.characterRequests.push({
                        path: url.pathname, method, body: init.body ? JSON.parse(init.body) : null
                    });
                    if (url.pathname === "/api/v1/library/characters" && method === "GET") {
                        const q = (url.searchParams.get("q") || "").toLowerCase();
                        const matches = window.characterRecords.filter((item) =>
                            item.definition.name.toLowerCase().includes(q) ||
                            item.definition.id.toLowerCase().includes(q)
                        );
                        return new Response(JSON.stringify({
                            count: matches.length, characters: matches
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/characters/mara" && method === "PUT") {
                        const body = JSON.parse(init.body);
                        if (body.expected_version !== 1) {
                            return new Response(JSON.stringify({detail: "Version conflict"}), {status: 409});
                        }
                        const stored = {
                            definition: body.character, version: 2,
                            updated_at: "2026-12-27T12:01:00+00:00"
                        };
                        window.characterRecords[0] = stored;
                        return new Response(JSON.stringify(stored), {
                            status: 200, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/library/characters" && method === "POST") {
                        const definition = JSON.parse(init.body);
                        const stored = {
                            definition, version: 1,
                            updated_at: "2026-12-27T12:02:00+00:00"
                        };
                        window.characterRecords.push(stored);
                        return new Response(JSON.stringify(stored), {
                            status: 201, headers: {"Content-Type": "application/json"}
                        });
                    }
                    return new Response(JSON.stringify({detail: "Unexpected request"}), {status: 404});
                };
                """
            )
            page.goto("http://storyrig.test/character-designer")
            page.wait_for_function(
                "() => document.querySelector('#design-list button') !== null"
            )
            page.locator("#design-list button").first.click()
            assert page.locator("#design-id").input_value() == "mara"
            assert page.locator("#design-id").is_editable() is False
            page.locator("#name").fill("Mara Updated")
            page.locator("#hair-color").fill("#123456")
            assert page.locator("#preview-hair").get_attribute("fill") == "#123456"
            page.get_by_role("button", name="Save changes").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 2')"
            )
            assert page.evaluate("window.characterRecords[0].definition.name") == "Mara Updated"
            assert page.evaluate("window.characterRecords[0].definition.hair_color") == "#123456"
            update = page.evaluate(
                "window.characterRequests.find((item) => item.method === 'PUT')"
            )
            assert update["body"]["expected_version"] == 1
            page.locator("#name").fill("Unsaved draft")
            page.get_by_role("button", name="Reset fields").click()
            assert page.locator("#name").input_value() == "Mara Updated"
            page.locator("#name").fill("Conflicting edit")
            page.get_by_role("button", name="Save changes").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('changed elsewhere')"
            )

            page.get_by_role("button", name="New design").click()
            page.locator("#design-id").fill("new_hero")
            page.locator("#name").fill("New Hero")
            page.get_by_role("button", name="Create design").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 1')"
            )
            assert page.evaluate(
                "window.characterRequests.some((item) => item.method === 'POST' && item.body.id === 'new_hero')"
            )
            assert page.locator("#preview-caption").inner_text().startswith("New Hero")
        finally:
            browser.close()
