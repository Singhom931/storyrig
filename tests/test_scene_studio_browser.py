# ruff: noqa: E501, I001
from __future__ import annotations

import pathlib

import pytest
from fastapi.testclient import TestClient

from storyrig.api.app import app
from storyrig.scene_studio import scene_studio_page


STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"


def _serve_scene_studio(page, html: str) -> None:
    page.route(
        "http://storyrig.test/scene-studio",
        lambda route: route.fulfill(status=200, content_type="text/html", body=html),
    )
    for asset_name in ("api.js", "scene-studio.js"):
        page.route(
            f"http://storyrig.test/static/{asset_name}",
            lambda route, _request, path=STATIC_DIR / asset_name: route.fulfill(
                path=str(path),
                content_type="text/javascript",
            ),
        )


def test_scene_studio_edits_previews_and_saves_character_placement() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = scene_studio_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.add_init_script(
                """
                window.sceneStudioRequests = [];
                window.savedScenePayload = null;
                window.savedLibraryPost = null;
                window.savedSceneTemplates = [{
                    definition: {
                        id: "market-template",
                        name: "Market template",
                        description: "Reusable outdoor market layout",
                        scene: {
                            id: "template_scene", title: "Market template",
                            width: 1280, height: 720,
                            background_color: "#E8F0D8", ground_color: "#4F6551",
                            ground_y: 570, camera_x: 15, camera_y: 510,
                            camera_zoom: 0.92, camera_mode: "manual",
                            camera_padding: 0.2, camera_min_zoom: 0.1, camera_max_zoom: 1.3,
                            environment_layers: [{
                                id: "market-backdrop",
                                shapes: [{
                                    kind: "rect", x: 0, y: 0, width: 1280,
                                    height: 570, fill: "#E8F0D8"
                                }]
                            }],
                            loose_props: [{
                                definition: {
                                    id: "market-lantern", name: "Lantern",
                                    width: 20, height: 36, color: "#D49A38",
                                    material: "metal"
                                },
                                position: {x: 700, y: 500}, z_index: 2
                            }],
                            characters: [
                                {
                                    definition: {id: "hero", name: "Template Hero"},
                                    rig: {character_id: "hero", marker: "template-rig"},
                                    position: {x: 440, y: 500}, facing: "left",
                                    mouth_open: 0.2, mouth_round: 0.1, mouth_width: 0.5,
                                    z_index: 30
                                },
                                {
                                    definition: {id: "unmatched-actor", name: "Market vendor"},
                                    rig: {character_id: "unmatched-actor"},
                                    position: {x: 800, y: 500}, z_index: 20
                                }
                            ]
                        }
                    },
                    version: 1,
                    updated_at: "2026-12-27T14:00:00+00:00"
                }];
                window.savedLibrary = [{
                    definition: {
                        id: "design-mara", name: "Mara", hair_style: "long",
                        hair_color: "#6A2C70", face_shape: "square",
                        clothing_style: "jacket", clothing_color: "#167C80"
                    },
                    version: 1,
                    updated_at: "2026-12-27T12:00:00+00:00"
                }];
                window.fetch = async (input, init = {}) => {
                    const url = new URL(String(input), "http://storyrig.test");
                    window.sceneStudioRequests.push({
                        path: url.pathname,
                        method: init.method || "GET",
                        body: init.body ? JSON.parse(init.body) : null
                    });
                    if (url.pathname === "/api/v1/assets" &&
                        (init.method || "GET") === "GET") {
                        return new Response(JSON.stringify({count: 1, assets: [{
                            id: "lantern_asset", name: "Lantern image", width: 240, height: 320,
                            tags: ["prop", "light"], media_type: "image/png",
                            license: {license_name: "CC0-1.0", attribution: "Test creator"}
                        }]}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/props" &&
                        (init.method || "GET") === "GET") {
                        return new Response(JSON.stringify({count: 1, props: [{
                            definition: {
                                id: "saved-market-lantern", name: "Saved market lantern",
                                width: 80, height: 120, color: "#D49A38",
                                material: "metal", asset_id: "lantern_asset"
                            },
                            version: 1, updated_at: "2026-12-27T12:00:00+00:00"
                        }]}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/scene-templates" &&
                        (init.method || "GET") === "GET") {
                        return new Response(JSON.stringify({
                            count: window.savedSceneTemplates.length,
                            templates: window.savedSceneTemplates
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/characters" &&
                        (init.method || "GET") === "GET") {
                        return new Response(JSON.stringify({
                            count: window.savedLibrary.length,
                            characters: window.savedLibrary
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/library/characters" && init.method === "POST") {
                        const definition = JSON.parse(init.body);
                        window.savedLibraryPost = definition;
                        const stored = {
                            definition,
                            version: 1,
                            updated_at: "2026-12-27T12:01:00+00:00"
                        };
                        window.savedLibrary.push(stored);
                        return new Response(JSON.stringify(stored), {
                            status: 201, headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url.pathname === "/api/v1/director/projects") {
                        return new Response(JSON.stringify({
                            count: 1, limit: 100, offset: 0,
                            projects: [{
                                story_id: "scene-demo",
                                brief: {title: "Scene demo"},
                                draft: {scenes: [
                                    {scene_id: "opening", title: "Opening"},
                                    {scene_id: "ending", title: "Ending"}
                                ]},
                                status: "approved", version: 2
                            }]
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/director/projects/scene-demo")) {
                        return new Response(JSON.stringify({project: {
                            story_id: "scene-demo",
                            brief: {title: "Scene demo"},
                            draft: {scenes: [
                                    {scene_id: "opening", title: "Opening"},
                                    {scene_id: "ending", title: "Ending"}
                                ]},
                            status: "approved", version: 2
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/director/projects/scene-demo/scenes") &&
                        (init.method || "GET") === "GET") {
                        return new Response(JSON.stringify({
                            version: 2,
                            scene_requests: {
                                opening: {
                                    id: "opening", title: "Opening", width: 1280, height: 720,
                                    ground_y: 620,
                                    characters: [{
                                        definition: {id: "hero", name: "Hero", hair_style: "story-hair"},
                                        rig: {character_id: "hero", marker: "story-rig"},
                                        position: {x: 180, y: 560}, z_index: 10
                                    }],
                                    charai_characters: [{
                                        id: "mara", name: "Mara", form: "skin",
                                        base_character: "kai", definition: {},
                                        x: 900, action: "hi()"
                                    }]
                                }
                            }
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/studio/scenes/starter") {
                        return new Response(JSON.stringify({scene: {
                            id: "studio_scene", title: "Starter", width: 1280, height: 720,
                            characters: [{
                                definition: {id: "starter-hero", name: "Starter Hero"},
                                position: {x: 200, y: 540}, z_index: 1
                            }]
                        }}), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname === "/api/v1/scenes/preview") {
                        return new Response(JSON.stringify({
                            scene_id: "opening",
                            svg: '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="1280" height="720" fill="#202b3a"/></svg>',
                            camera_viewport: {x: -320, y: 100, width: 1280, height: 720, zoom: 1}
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url.pathname.endsWith("/director/projects/scene-demo/scenes") &&
                        init.method === "PUT") {
                        window.savedScenePayload = JSON.parse(init.body);
                        return new Response(JSON.stringify({
                            version: 3,
                            scene_requests: window.savedScenePayload.scene_requests
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    return new Response(JSON.stringify({detail: "Unexpected request"}), {
                        status: 404, headers: {"Content-Type": "application/json"}
                    });
                };
                """
            )
            _serve_scene_studio(page, html)
            page.goto("http://storyrig.test/scene-studio")
            page.wait_for_function(
                "() => document.querySelector('#scene-prop-asset-choice option[value=lantern_asset]')"
            )
            page.locator("#scene-prop-asset-choice").select_option("lantern_asset")
            assert page.locator("#scene-prop-asset-id").input_value() == "lantern_asset"
            assert page.locator("#scene-prop-name").input_value() == "Lantern image"
            assert page.locator("#scene-prop-width").input_value() == "240"
            assert page.locator("#scene-prop-height").input_value() == "320"
            assert "CC0-1.0" in page.locator("#scene-prop-status").inner_text()
            page.wait_for_function(
                "() => document.querySelector('#scene-project option[value=scene-demo]')"
            )
            page.locator("#scene-project").select_option("scene-demo")
            page.wait_for_function(
                "() => document.querySelector('#scene-preview').naturalWidth === 1280"
            )
            assert page.locator("#scene-version").inner_text() == "Saved composition v2"
            assert page.locator("#character-placements legend").first.inner_text() == "Hero"
            assert page.locator('#character-placements [data-charai-index="0"] legend').inner_text() == "Mara"
            assert page.locator('#character-placements [data-charai-index="0"] input[data-charai-axis="x"]').input_value() == "900"
            assert page.locator('#character-placements [data-charai-index="0"] select').input_value() == "hi()"
            charai_x = page.locator('#character-placements [data-charai-index="0"] input[data-charai-axis="x"]')
            charai_x.fill("910")
            charai_x.press("Tab")
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )
            page.locator('#character-placements [data-charai-index="0"] select').select_option("walk()")
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )

            page.wait_for_function(
                "() => document.querySelector('#scene-template-choice option[value=market-template]')"
            )
            page.locator("#scene-template-choice").select_option("market-template")
            page.on("dialog", lambda dialog: dialog.accept())
            page.get_by_role("button", name="Apply layout to scene").click()
            page.wait_for_function(
                "() => document.querySelector('#scene-template-status').textContent.includes('Applied') && " +
                "document.querySelector('#scene-status').textContent.includes('preview ready')"
            )
            assert page.locator('#character-placements input[data-axis="x"]').input_value() == "440"
            assert page.locator('#character-placements input[data-axis="y"]').input_value() == "500"
            assert page.locator('#character-placements select[data-facing]').input_value() == "left"
            assert page.locator("#character-placements legend").first.inner_text() == "Hero"
            assert page.locator('#character-placements [data-charai-index="0"] legend').inner_text() == "Mara"
            applied_preview = page.evaluate(
                "window.sceneStudioRequests.filter((item) => item.path === '/api/v1/scenes/preview').at(-1)"
            )
            assert applied_preview["body"]["characters"][0]["definition"]["hair_style"] == "story-hair"
            assert applied_preview["body"]["characters"][0]["rig"]["marker"] == "story-rig"
            assert applied_preview["body"]["charai_characters"][0]["id"] == "mara"
            assert applied_preview["body"]["charai_characters"][0]["action"] == "walk()"

            page.wait_for_function(
                "() => document.querySelector('#scene-saved-props select option[value=saved-market-lantern]')"
            )
            page.locator("#scene-saved-props select").select_option("saved-market-lantern")
            page.locator("#scene-saved-props button").click()
            page.wait_for_function(
                "() => document.querySelector('#scene-saved-props [role=status]').textContent.includes('existing library definition was reused')"
            )
            page.wait_for_function(
                "() => document.querySelector('#character-library-choice option[value=design-mara]')"
            )
            page.locator("#character-library-target").select_option("0")
            page.locator("#character-library-choice").select_option("design-mara")
            page.get_by_role("button", name="Apply design").click()
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready') && " +
                "document.querySelector('#character-library-status').textContent.includes('Applied')"
            )
            assert page.locator("#character-placements legend").first.inner_text() == "Hero"
            page.get_by_role("button", name="Save selected character as new design").click()
            page.wait_for_function("() => window.savedLibraryPost !== null")
            assert page.evaluate("window.savedLibraryPost.name") == "Hero"
            assert page.evaluate("window.savedLibraryPost.id.startsWith('design_')")
            page.wait_for_function(
                "() => document.querySelector('#character-library-status').textContent.includes('Saved')"
            )

            page.locator("#scene-stage").scroll_into_view_if_needed()
            handle = page.locator("#scene-handles button").first
            handle_box = handle.bounding_box()
            stage_box = page.locator("#scene-stage").bounding_box()
            assert handle_box is not None and stage_box is not None
            page.mouse.move(
                handle_box["x"] + handle_box["width"] / 2,
                handle_box["y"] + handle_box["height"] / 2,
            )
            page.mouse.down()
            page.mouse.move(
                stage_box["x"] + stage_box["width"] / 2,
                stage_box["y"] + stage_box["height"] / 2,
                steps=4,
            )
            page.mouse.up()
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '320'"
            )
            assert page.locator('#character-placements input[data-axis="y"]').input_value() == "460"
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )

            handle = page.locator("#scene-handles button").first
            handle.focus()
            page.keyboard.press("ArrowRight")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '330'"
            )
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )
            assert page.evaluate(
                "document.activeElement.matches('#scene-handles button')"
            )
            page.keyboard.press("Shift+ArrowUp")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=y]').value === '410'"
            )
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )

            page.locator('#character-placements select[data-facing]').select_option("left")
            page.locator('input[data-expression="mouth_open"]').evaluate(
                "(node) => { node.value = '0.8'; "
                "node.dispatchEvent(new Event('input', {bubbles: true})); "
                "node.dispatchEvent(new Event('change', {bubbles: true})); }"
            )
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )

            # Keyboard movement must stay within the renderer's camera-world viewport.
            x_input = page.locator('#character-placements input[data-axis="x"]')
            x_input.fill("950")
            x_input.press("Tab")
            handle = page.locator("#scene-handles button").first
            handle.focus()
            page.keyboard.press("Shift+ArrowRight")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '960'"
            )
            x_input = page.locator('#character-placements input[data-axis="x"]')
            x_input.fill("-300")
            x_input.press("Tab")
            handle = page.locator("#scene-handles button").first
            handle.focus()
            page.keyboard.press("Shift+ArrowLeft")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '-320'"
            )

            # Restore the earlier placement before checking scene-switch persistence.
            x_input = page.locator('#character-placements input[data-axis="x"]')
            x_input.fill("330")
            x_input.press("Tab")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '330'"
            )

            page.locator("#scene-choice").select_option("ending")
            page.wait_for_function(
                "() => document.querySelector('#scene-preview').naturalWidth === 1280"
            )
            page.locator("#scene-choice").select_option("opening")
            page.wait_for_function(
                "() => document.querySelector('#character-placements input[data-axis=x]').value === '330'"
            )
            assert page.locator('#character-placements input[data-axis="y"]').input_value() == "410"
            assert page.locator('#character-placements select[data-facing]').input_value() == "left"
            assert page.locator('input[data-expression="mouth_open"]').input_value() == "0.8"
            page.locator("#scene-stage").scroll_into_view_if_needed()
            charai_handle = page.locator('#scene-handles button[data-charai-index="0"]')
            charai_handle_box = charai_handle.bounding_box()
            charai_stage_box = page.locator("#scene-stage").bounding_box()
            assert charai_handle_box is not None and charai_stage_box is not None
            page.mouse.move(
                charai_handle_box["x"] + charai_handle_box["width"] / 2,
                charai_handle_box["y"] + charai_handle_box["height"] / 2,
            )
            page.mouse.down()
            page.mouse.move(
                charai_stage_box["x"] + charai_stage_box["width"] * 0.75,
                charai_handle_box["y"] + charai_handle_box["height"] / 2,
                steps=4,
            )
            page.mouse.up()
            page.wait_for_function(
                "() => document.querySelector('#character-placements [data-charai-index=\"0\"] input[data-charai-axis=x]').value === '640'"
            )
            charai_handle = page.locator('#scene-handles button[data-charai-index="0"]')
            charai_handle.focus()
            page.keyboard.press("ArrowRight")
            page.wait_for_function(
                "() => document.querySelector('#character-placements [data-charai-index=\"0\"] input[data-charai-axis=x]').value === '650'"
            )
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )
            page.get_by_role("button", name="Render preview").click()
            page.wait_for_function(
                "() => document.querySelector('#scene-status').textContent.includes('preview ready')"
            )
            page.get_by_role("button", name="Save scene layouts").click()
            page.wait_for_function("() => window.savedScenePayload !== null")
            assert page.evaluate("window.savedScenePayload.expected_version") == 2
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].position.x"
            ) == 330
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].facing"
            ) == "left"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].mouth_open"
            ) == 0.8
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].definition.id"
            ) == "hero"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].definition.name"
            ) == "Hero"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].definition.hair_style"
            ) == "long"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].rig.marker"
            ) == "story-rig"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.environment_layers[0].id"
            ) == "market-backdrop"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.loose_props[0].definition.id"
            ) == "market-lantern"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.loose_props[1].definition.id"
            ) == "saved-market-lantern"
            assert page.evaluate(
                "window.sceneStudioRequests.filter((item) => item.path === '/api/v1/library/props' && item.method === 'POST').length"
            ) == 0
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters.length"
            ) == 1
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.charai_characters[0].x"
            ) == 650
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.charai_characters[0].action"
            ) == "walk()"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.charai_characters[0].name"
            ) == "Mara"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.camera_mode"
            ) == "manual"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.background_color"
            ) == "#E8F0D8"
            assert page.evaluate(
                "window.savedScenePayload.scene_requests.opening.characters[0].definition.hair_style"
            ) == "long"
            page.wait_for_function(
                "() => document.querySelector('#scene-version').textContent.includes('v3')"
            )
            assert "Saved 1 scene composition" in page.locator("#scene-status").inner_text()
        finally:
            browser.close()


def test_scene_studio_route_is_available_and_keeps_full_studio_separate() -> None:
    response = TestClient(app).get("/scene-studio")
    assert response.status_code == 200
    html = response.text
    assert 'href="/studio"' in html
    assert 'id="scene-save"' in html
    assert 'id="scene-reset"' in html
    assert 'id="scene-stage"' in html
    assert 'id="scene-handles"' in html
    assert 'id="character-library"' in html
    assert 'id="character-library-choice"' in html
    assert 'id="character-library-apply"' in html
    assert 'id="scene-asset-props"' in html
    assert 'id="scene-prop-asset-search"' in html
    assert 'id="scene-prop-asset-choice"' in html
    assert 'id="scene-prop-asset-search-button"' in html
    assert 'id="scene-prop-asset-id"' in html
    assert 'id="scene-prop-add"' in html
    assert 'src="/static/scene-studio.js"' in html
