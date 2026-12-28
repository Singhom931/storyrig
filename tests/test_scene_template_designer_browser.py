# ruff: noqa: E501, I001
from __future__ import annotations

import pathlib

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.scene_template_designer import scene_template_designer_page


STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"


def test_scene_template_designer_route_and_browser_asset_are_registered() -> None:
    client = TestClient(app)
    response = client.get("/scene-template-designer")
    assert response.status_code == 200
    assert 'id="template-form"' in response.text
    assert 'id="preview-image"' in response.text
    assert 'id="apply-project"' in response.text
    assert 'id="apply-template-button"' in response.text
    assert 'src="/static/scene-template-designer.js"' in response.text
    assert 'href="/prop-designer"' in response.text
    directory = client.get("/").text
    assert 'href="/scene-template-designer"' in directory
    assert directory.count('href="/prop-designer"') == 1
    assert client.get("/static/scene-template-designer.js").status_code in {200, 503}


def test_scene_template_designer_previews_creates_updates_and_deletes_templates() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = scene_template_designer_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.route(
                "http://storyrig.test/scene-template-designer",
                lambda route: route.fulfill(status=200, content_type="text/html", body=html),
            )
            for asset_name in ("api.js", "scene-template-designer.js"):
                page.route(
                    f"http://storyrig.test/static/{asset_name}",
                    lambda route, _request, path=STATIC_DIR / asset_name: route.fulfill(
                        path=str(path), content_type="text/javascript"
                    ),
                )
            page.add_init_script(
                """
                window.templateRequests = [];
                window.characterRecords = [{
                    definition: {
                        id: "library_mara", name: "Mara",
                        skin_color: "#D9A47C", hair_style: "long",
                        hair_color: "#2B1B16", clothing_color: "#6B4E9B"
                    },
                    version: 3, updated_at: "2026-12-27T14:04:00+00:00"
                }];
                window.propRecords = [{
                    definition: {
                        id: "library_crate", name: "Wooden crate",
                        width: 100, height: 80, color: "#8A5A32", material: "wood"
                    },
                    version: 2, updated_at: "2026-12-27T14:03:00+00:00"
                }];

                window.templateRecords = [{
                    definition: {
                        id: "market", name: "Market", description: "Outdoor market set",
                        scene: {
                            id: "market_scene", title: "Market", width: 1280, height: 720,
                            background_color: "#DCE8F2", ground_color: "#53616D",
                            camera_zoom: 0.88, camera_mode: "auto",
                            camera_x: 12, camera_y: 530, ground_y: 560, camera_padding: 0.2,
                            environment_layers: [{
                                id: "backdrop", z_index: -5, parallax_factor: 0.5,
                                shapes: [{
                                    kind: "rect", x: 0, y: 0, width: 1280, height: 720,
                                    fill: "#DCE8F2"
                                }]
                            }],
                            loose_props: [], characters: []
                        }
                    },
                    version: 1,
                    updated_at: "2026-12-27T14:00:00+00:00"
                }];
                window.fetch = async (input, init = {}) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    const method = init.method || "GET";
                    const body = init.body ? JSON.parse(init.body) : null;
                    window.templateRequests.push({path: url.pathname, method, body});
                    if (url.pathname === "/api/v1/director/projects" && method === "GET") {
                        return new Response(JSON.stringify({
                            count: 2, projects: [{
                                story_id: "story_one",
                                brief: {},
                                draft: {scenes: [{scene_id: "scene_one", title: "Story scene"}]},
                                status: "pending_approval", version: 1,
                                created_at: "2026-12-27T14:00:00+00:00",
                                updated_at: "2026-12-27T14:00:00+00:00",
                                approved_by: null, approved_at: null
                            }, {
                                story_id: "imported-story",
                                brief: {title: "Imported story"},
                                draft: {scenes: [{scene_id: "opening", title: "Opening scene"}]},
                                status: "approved", version: 3
                            }]
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/director/projects/story_one/scenes" && method === "GET") {
                        return new Response(JSON.stringify({
                            version: 2,
                            scene_requests: {
                                scene_one: {
                                    id: "scene_one", title: "Story scene", width: 1280, height: 720,
                                    characters: [{
                                        definition: {id: "maya", name: "Maya"},
                                        position: {x: 100, y: 500}, z_index: 1
                                    }]
                                }
                            }
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/director/projects/story_one/scenes/apply-template" && method === "POST") {
                        return new Response(JSON.stringify({
                            story_id: "story_one", scene_id: "scene_one",
                            template_id: body.template_id, version: 3,
                            preserved_character_count: 1,
                            approval_status: "pending_approval"
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/characters" && method === "GET") {
                        const q = (url.searchParams.get("q") || "").toLowerCase();
                        const matches = window.characterRecords.filter((item) =>
                            item.definition.name.toLowerCase().includes(q) ||
                            item.definition.id.toLowerCase().includes(q)
                        );
                        return new Response(JSON.stringify({count: matches.length, characters: matches}), {
                            status: 200, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/studio/scenes/starter" && method === "GET") {
                        const rig = {
                            definition: {id: "hero", name: "Hero"},
                            rig: {segments: [{id: "torso"}, {id: "head"}]},
                            ik_constraints: [{id: "left_hand", root_segment_id: "upper_arm_l"}],
                            position: {x: 420, y: 560},
                            z_index: 10
                        };
                        return new Response(JSON.stringify({scene: {
                            id: "studio_scene", title: "A new story scene",
                            width: 1280, height: 720, ground_y: 620,
                            characters: [rig]
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/props" && method === "GET") {
                        const q = (url.searchParams.get("q") || "").toLowerCase();
                        const matches = window.propRecords.filter((item) =>
                            item.definition.name.toLowerCase().includes(q) ||
                            item.definition.id.toLowerCase().includes(q)
                        );
                        return new Response(JSON.stringify({count: matches.length, props: matches}), {
                            status: 200, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/director/projects" && method === "GET") {
                        return new Response(JSON.stringify({
                            count: 1, limit: 100, offset: 0,
                            projects: [{
                                story_id: "imported-story",
                                brief: {title: "Imported story"},
                                draft: {scenes: [{scene_id: "opening", title: "Opening scene"}]},
                                status: "approved", version: 3
                            }]
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/director/projects/imported-story" && method === "GET") {
                        return new Response(JSON.stringify({project: {
                            story_id: "imported-story",
                            brief: {title: "Imported story"},
                            draft: {scenes: [{scene_id: "opening", title: "Opening scene"}]},
                            status: "approved", version: 3
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/director/projects/imported-story/scenes" && method === "GET") {
                        return new Response(JSON.stringify({
                            version: 2,
                            scene_requests: {
                                opening: {
                                    id: "opening", title: "Opening scene",
                                    width: 1280, height: 720,
                                    background_color: "#E8F0D8", ground_color: "#4F6551",
                                    camera_x: 22, camera_y: 510, camera_zoom: 0.92,
                                    camera_mode: "manual", camera_padding: 0.2,
                                    environment_layers: [{id: "saved-backdrop", shapes: []}],
                                    loose_props: [], characters: []
                                }
                            }
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/scene-templates" && method === "GET") {
                        const q = (url.searchParams.get("q") || "").toLowerCase();
                        const matches = window.templateRecords.filter((item) =>
                            item.definition.name.toLowerCase().includes(q) ||
                            item.definition.id.toLowerCase().includes(q) ||
                            item.definition.description.toLowerCase().includes(q)
                        );
                        return new Response(JSON.stringify({
                            count: matches.length, templates: matches
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/scenes/preview" && method === "POST") {
                        return new Response(JSON.stringify({
                            scene_id: body.id,
                            svg: '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="1280" height="720" fill="' + body.background_color + '"/></svg>',
                            camera_viewport: {x: 0, y: 0, width: body.width, height: body.height, zoom: body.camera_zoom}
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/scene-templates/market" && method === "PUT") {
                        if (body.expected_version !== 1) {
                            return new Response(JSON.stringify({detail: "Version conflict"}), {status: 409});
                        }
                        const stored = {
                            definition: body.template, version: 2,
                            updated_at: "2026-12-27T14:01:00+00:00"
                        };
                        window.templateRecords[0] = stored;
                        return new Response(JSON.stringify(stored), {
                            status: 200, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/library/scene-templates" && method === "POST") {
                        const stored = {
                            definition: body, version: 1,
                            updated_at: "2026-12-27T14:02:00+00:00"
                        };
                        window.templateRecords.push(stored);
                        return new Response(JSON.stringify(stored), {
                            status: 201, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/library/scene-templates/new_market" && method === "DELETE") {
                        if (body.expected_version !== 1) {
                            return new Response(JSON.stringify({detail: "Version conflict"}), {status: 409});
                        }
                        window.templateRecords = window.templateRecords.filter(
                            (item) => item.definition.id !== "new_market"
                        );
                        return new Response(null, {status: 204});
                    }
                    return new Response(JSON.stringify({detail: "Unexpected request"}), {status: 404});
                };
                """
            )
            page.goto("http://storyrig.test/scene-template-designer")
            page.wait_for_function(
                "() => document.querySelector('#template-list button') !== null"
            )
            page.locator("#template-list button").first.click()
            page.wait_for_function(
                "() => document.querySelector('#prop-library-select option[value=library_crate]') !== null"
            )
            page.wait_for_function(
                "() => document.querySelector('#character-library-select option[value=library_mara]') !== null"
            )
            page.locator("#character-library-select").select_option("library_mara")
            page.get_by_role("button", name="Add to scene").last.click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('Added Mara')"
            )
            added_characters = __import__("json").loads(page.locator("#characters").input_value())
            assert len(added_characters) == 1
            assert added_characters[0]["definition"]["name"] == "Mara"
            assert added_characters[0]["definition"]["id"].startswith("library_mara_")
            assert added_characters[0]["rig"]["segments"][0]["id"] == "torso"
            assert added_characters[0]["ik_constraints"][0]["id"] == "left_hand"
            page.locator("#prop-library-select").select_option("library_crate")
            page.locator("#prop-library-add").click()
            added_props = page.locator("#loose-props").input_value()
            assert len(__import__("json").loads(added_props)) == 1
            assert __import__("json").loads(added_props)[0]["definition"]["name"] == "Wooden crate"
            assert __import__("json").loads(added_props)[0]["definition"]["id"].startswith("library_crate_")

            assert page.locator("#template-id").is_editable() is False
            page.locator("#background-color").fill("#E8F0D8")
            page.get_by_role("button", name="Render preview").click()
            page.wait_for_function(
                "() => !document.querySelector('#preview-image').hidden && " +
                "document.querySelector('#preview-image').src.startsWith('blob:')"
            )
            assert "market_scene" in page.locator("#preview-meta").inner_text()
            preview_request = page.evaluate(
                "window.templateRequests.find((item) => item.path === '/api/v1/scenes/preview')"
            )
            assert preview_request["body"]["background_color"].upper() == "#E8F0D8"

            page.get_by_role("button", name="Save changes").click()
            page.wait_for_function(
                "() => window.templateRequests.some((item) => item.path === '/api/v1/library/scene-templates/market' && item.method === 'PUT')"
            )
            saved_prop_scene = page.evaluate(
                "window.templateRecords[0].definition.scene.loose_props[0]"
            )
            assert saved_prop_scene["definition"]["name"] == "Wooden crate"

            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 2')"
            )
            assert page.evaluate("window.templateRecords[0].definition.scene.camera_x") == 12
            assert page.evaluate("window.templateRecords[0].definition.scene.ground_y") == 560
            assert page.evaluate(
                "window.templateRecords[0].definition.scene.environment_layers[0].id"
            ) == "backdrop"

            page.locator("#apply-project").select_option("story_one")
            page.wait_for_function(
                "() => document.querySelector('#apply-scene option[value=scene_one]') !== null"
            )
            page.locator("#apply-scene").select_option("scene_one")
            page.on("dialog", lambda dialog: dialog.accept())
            page.get_by_role("button", name="Apply selected template").click()
            page.wait_for_function(
                "() => document.querySelector('#apply-status').textContent.includes('Preserved 1 story character')"
            )
            application_request = page.evaluate(
                "window.templateRequests.find((item) => item.path.endsWith('/scenes/apply-template'))"
            )
            assert application_request["body"]["template_id"] == "market"
            assert application_request["body"]["expected_template_version"] == 2
            assert application_request["body"]["scene_id"] == "scene_one"
            assert application_request["body"]["expected_version"] == 2
            assert application_request["body"]["expected_project_version"] == 1

            page.get_by_role("button", name="New template").click()
            page.locator("#template-id").fill("new_market")
            page.locator("#template-name").fill("New market")
            page.locator("#description").fill("New outdoor scene")
            page.locator("#scene-id").fill("new_market_scene")
            page.locator("#scene-title").fill("New market")
            page.locator("#environment-layers").fill(
                '[{"id":"sky","shapes":[{"kind":"rect","width":1280,"height":720,"fill":"#DCE8F2"}]}]'
            )
            page.get_by_role("button", name="Render preview").click()
            page.wait_for_function(
                "() => !document.querySelector('#preview-image').hidden"
            )
            page.get_by_role("button", name="Create template").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 1')"
            )
            assert page.evaluate(
                "window.templateRecords.some((item) => item.definition.id === 'new_market' && item.definition.scene.environment_layers[0].id === 'sky')"
            )

            page.get_by_role("button", name="Delete template").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('Deleted')"
            )
            delete = page.evaluate(
                "window.templateRequests.find((item) => item.method === 'DELETE')"
            )
            assert delete["body"]["expected_version"] == 1
            assert page.evaluate(
                "window.templateRecords.every((item) => item.definition.id !== 'new_market')"
            )

            page.locator("#import-project").select_option("imported-story")
            page.wait_for_function(
                "() => document.querySelector('#import-scene option[value=opening]') !== null"
            )
            page.locator("#import-scene").select_option("opening")
            page.get_by_role("button", name="Load project scene into editor").click()
            page.wait_for_function(
                "() => document.querySelector('#template-id').value === 'project_imported-story_opening'"
            )
            assert page.locator("#scene-title").input_value() == "Opening scene"
            assert page.locator("#background-color").input_value().upper() == "#E8F0D8"
            assert "saved-backdrop" in page.locator("#environment-layers").input_value()
            assert "source project is unchanged" in page.locator("#status").inner_text()
            page.get_by_role("button", name="Save as reusable template").click()
            page.wait_for_function(
                "() => document.querySelector('#status').textContent.includes('version 1')"
            )
            assert page.evaluate(
                "window.templateRecords.some((item) => item.definition.id === 'project_imported-story_opening' && item.definition.scene.environment_layers[0].id === 'saved-backdrop')"
            )
        finally:
            browser.close()
