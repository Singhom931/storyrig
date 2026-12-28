from __future__ import annotations

from fastapi.testclient import TestClient

from storyrig.api.app import app


def test_charai_studio_serves_pinned_engine_and_character_libraries() -> None:
    client = TestClient(app)
    page = client.get("/charai-studio")
    assert page.status_code == 200
    assert "/static/charai-engine.js" in page.text
    assert "/static/charai-library-humans.js" in page.text
    assert "/static/charai-library-puppets.js" in page.text
    assert "/static/charai-actions.js" in page.text
    assert "Made with CharAI by riponcm: https://github.com/riponcm/CharAI" in page.text

    engine = client.get("/static/charai-engine.js")
    assert engine.status_code == 200
    assert len(engine.content) > 1_000_000
    assert "Char.mount" in engine.text

    for asset in (
        "charai-library-humans.js",
        "charai-library-puppets.js",
        "charai-actions.js",
    ):
        response = client.get(f"/static/{asset}")
        assert response.status_code == 200
        assert "CharAI" in response.text


def test_charai_library_defaults_original_designs_to_user_created_license() -> None:
    from storyrig.core.charai_library import CharAICharacterDefinition

    definition = CharAICharacterDefinition(
        id="custom_cat",
        name="Custom Cat",
        kind="creature",
        form="puppet",
        definition={"name": "custom_cat", "body": {"length": 80}},
    )
    assert definition.license_name == "User-created"


def test_charai_studio_renders_human_and_animal_with_real_engine() -> None:
    from pathlib import Path

    import pytest

    playwright_api = pytest.importorskip("playwright.sync_api")
    from storyrig.charai_studio import charai_studio_page

    html = charai_studio_page().body.decode()
    fixture = """
    <script>
    window.fetch = async (input, options) => {
        const url = String(input);
        if (url === "/api/v1/library/charai-characters" && options?.method === "POST") {
            window.__savedCharaiPayload = JSON.parse(options.body);
            return new Response(JSON.stringify({version: 1}), {
                status: 200, headers: {"Content-Type": "application/json"}
            });
        }
        if (url === "/api/v1/library/charai-characters") {
            return new Response(JSON.stringify({count: 0, characters: []}), {
                status: 200, headers: {"Content-Type": "application/json"}
            });
        }
        if (url === "/api/v1/ai/generate") {
            const request = JSON.parse(options.body);
            window.__charaiGenerationSchema = request.output_schema;
            window.__charaiSystemPrompt = request.system_prompt;
            const key = Object.keys(window.CharSkins).sort()[0];
            const output = JSON.parse(JSON.stringify(window.CharSkins[key]));
            output.face = {
                ...(output.face || {}),
                eyes: {
                    ...((output.face || {}).eyes || {}),
                    color: "violet", w: 0.18, h: 0.30, slit: 0.55,
                },
                jaw: 0.68,
                nose: 20,
                brow: {t: 10, c: "#34204f", tilt: -0.15},
                freckles: true,
            };
            output.hair = {...(output.hair || {}), style: "braid", color: "#34204f", length: 1.8};
            output.body = {
                ...(output.body || {}),
                height: 1.92, weight: 0.42, muscle: 0.55,
                arms: 1.12, shoulders: 1.08, hands: 1.06,
            };
            return new Response(JSON.stringify({output}), {
                status: 200, headers: {"Content-Type": "application/json"}
            });
        }
        return new Response(JSON.stringify({detail: "Unexpected URL: " + url}), {
            status: 404, headers: {"Content-Type": "application/json"}
        });
    };
    </script>
    """
    html = html.replace("<script>\n(() => {", fixture + "<script>\n(() => {")
    static_dir = Path(__file__).resolve().parents[1] / "src" / "storyrig" / "static"
    for asset in (
        "charai-engine.js",
        "charai-library-humans.js",
        "charai-library-puppets.js",
        "charai-actions.js",
    ):
        source = (static_dir / asset).read_text(encoding="utf-8")
        html = html.replace(
            f'<script src="/static/{asset}"></script>',
            "<script>\n" + source + "\n</script>",
        )

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page_errors: list[str] = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.set_content(html)
            page.locator("#stage svg").wait_for(state="visible", timeout=15000)
            assert page.locator("#stage svg").count() == 1
            assert page.locator("#catalog").input_value() == "alice"
            has_classic_options = page.evaluate(
                "() => Array.from(document.querySelectorAll('#catalog option'))"
                ".some(option => option.textContent.includes('(classic)'))"
            )
            assert has_classic_options
            catalogue = page.evaluate("""() => ({
                skins: Object.keys(window.CharSkins || {}).length,
                puppets: Object.keys(window.CharPuppets || {}).length,
                actions: Object.keys(window.CharActions || {}).length,
            })""")
            assert catalogue == {"skins": 224, "puppets": 46, "actions": 70}

            for skin_name in ("angel", "medusa", "mermaid", "ogre", "vampire", "zombie"):
                page.locator("#catalog").select_option(skin_name)
                assert skin_name in page.locator("#preview-meta").inner_text()
                assert page.locator("#stage svg").count() == 1
                assert page.locator("#status").get_attribute("data-kind") == "success"

            page.locator("#catalog").select_option("ghost")
            starter_svg = page.locator("#stage svg").evaluate("(svg) => svg.outerHTML")
            page.locator("#prompt").fill(
                "A mysterious ghost explorer with asymmetrical eyes and layered violet robes."
            )
            page.locator("#design-id").fill("generated_ghost")
            page.locator("#generate-character").click()
            page.get_by_text("Generated a new creature design.", exact=False).wait_for(
                state="visible", timeout=15000
            )
            assert page.locator("#stage svg").count() == 1
            generated_svg = page.locator("#stage svg").evaluate("(svg) => svg.outerHTML")
            assert generated_svg != starter_svg
            assert "#34204f" in generated_svg.lower()
            schema = page.evaluate("window.__charaiGenerationSchema")
            assert schema["additionalProperties"] is True
            assert schema["properties"]["face"]["additionalProperties"] is True
            assert schema["properties"]["hair"]["additionalProperties"] is True
            system_prompt = page.evaluate("window.__charaiSystemPrompt")
            assert "body.arms" in system_prompt
            assert "face.beast" in system_prompt
            assert "face.kind" in system_prompt
            assert "wear.arms" in system_prompt
            generated = page.locator("#definition").input_value()
            assert '"slit": 0.55' in generated
            assert '"nose": 20' in generated
            assert '"arms": 1.12' in generated
            assert '"style": "braid"' in generated

            page.locator('[data-form="puppet"]').click()
            puppet_names = (
                "dog", "axolotl", "bird", "snake",
                "dragon", "phoenix", "trex", "unicorn",
            )
            for puppet_name in puppet_names:
                page.locator("#catalog").select_option(puppet_name)
                assert puppet_name in page.locator("#preview-meta").inner_text()
                assert page.locator("#stage svg").count() == 1
                assert page.locator("#status").get_attribute("data-kind") == "success"
            puppet_definition = page.locator("#definition").input_value()
            assert "body" in puppet_definition

            page.locator('[data-form="skin"]').click()
            page.locator("#catalog").select_option("mannequin")
            page.locator("#save").click()
            page.get_by_text(
                "Saved Mannequin to the reusable StoryRig character library", exact=False
            ).wait_for(
                state="visible", timeout=15000
            )
            saved_payload = page.evaluate("window.__savedCharaiPayload")
            assert saved_payload["license_name"] == "Apache-2.0"
            assert saved_payload["attribution"] == ""
            assert page_errors == []
        finally:
            browser.close()


def test_creator_exposes_saved_cast_selection_and_role_assignment() -> None:
    page = TestClient(app).get("/create")
    assert page.status_code == 200
    assert 'id="savedCastList"' in page.text
    assert 'id="castPolicy"' in page.text
    assert "selectedSavedCast" in page.text
    assert "/character-designer" in page.text
