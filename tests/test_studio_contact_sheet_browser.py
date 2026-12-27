from __future__ import annotations

import re
import sys

import pytest

from storyrig.studio import studio_page


@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
@pytest.mark.parametrize("status_code", [200, 422])
def test_studio_contact_sheet_preview_handles_success_and_api_errors(
    browser_name: str, status_code: int
) -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its timeline script"
    script = script_match.group(1)
    start = script.index("async function renderTimelineContactSheet(){")
    end = script.index("\nasync function renderTimelineFrame(time){", start)
    render_function = script[start:end]
    expected_status = "Rendered 8 timeline samples." if status_code == 200 else "Invalid scene"
    harness = (
        "<!doctype html><html><body>"
        "<button id='timelineContactSheet'>Render contact sheet</button>"
        "<span id='timelineContactSheetStatus'></span>"
        "<div id='timelineContactSheetResult' hidden><img id='timelineContactSheetImage'></div>"
        "<script>let contactSheetUrl=null,contactSheetRequest=0;"
        "function $(id){return document.getElementById(id)}"
        "function readScene(){return {id:'browser-scene',width:320,height:180}}"
        "function timelinePayload(){return {id:'browser-timeline',duration_seconds:2,events:[]}}"
        + render_function
        + "window.fetch=async function(url,options){window.requestUrl=url;"
        "window.requestBody=JSON.parse(options.body);"
        + f"if({status_code}===200){{return new Response("
        "new Uint8Array([137,80,78,71]),"
        "{status:200,headers:{'Content-Type':'image/png',"
        "'X-StoryRig-Sample-Count':'8'}})}"
        + "return new Response(JSON.stringify({detail:'Invalid scene'}),"
        "{status:422,headers:{'Content-Type':'application/json'}})};"
        "document.getElementById('timelineContactSheet').onclick=renderTimelineContactSheet;"
        "</script></body></html>"
    )

    with playwright_api.sync_playwright() as playwright:
        try:
            browser = getattr(playwright, browser_name).launch()
        except playwright_api.Error as error:
            if (
                browser_name == "firefox"
                and sys.platform == "win32"
                and "spawn UNKNOWN" in str(error)
            ):
                pytest.skip("Firefox cannot spawn in this Windows environment.")
            raise
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#timelineContactSheet")
            page.wait_for_function(
                "() => document.getElementById('timelineContactSheetStatus').textContent.includes("
                + repr(expected_status)
                + ") && !document.getElementById('timelineContactSheet').disabled",
                timeout=5000,
            )
            result = page.evaluate(
                "({url:window.requestUrl,body:window.requestBody,"
                "status:document.getElementById('timelineContactSheetStatus').textContent,"
                "visible:!document.getElementById('timelineContactSheetResult').hidden,"
                "alt:document.getElementById('timelineContactSheetImage').alt})"
            )
            assert result["url"] == "/api/v1/scenes/contact-sheet.png"
            assert result["body"]["scene"]["id"] == "browser-scene"
            assert result["body"]["timeline"]["id"] == "browser-timeline"
            assert result["body"]["sample_count"] == 8
            if status_code == 200:
                assert result["visible"] is True
                assert result["alt"] == (
                    "Contact sheet with 8 sampled frames from the current scene timeline"
                )
            else:
                assert result["visible"] is False
                assert result["status"] == "Invalid scene"
        finally:
            browser.close()
