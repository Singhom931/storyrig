from __future__ import annotations

import base64
import io
import math
import re
import struct
import wave

import pytest

from storyrig.studio import studio_page


def _extract_function(script: str, name: str) -> str:
    marker = f"async function {name}("
    if marker not in script:
        marker = f"function {name}("
    start = script.index(marker)
    opening = script.index("{", start)
    depth = 0
    quote = None
    escaped = False
    line_comment = False
    block_comment = False
    for index in range(opening, len(script)):
        char = script[index]
        following = script[index + 1] if index + 1 < len(script) else ""
        if line_comment:
            if char == "\n":
                line_comment = False
            continue
        if block_comment:
            if char == "*" and following == "/":
                block_comment = False
            continue
        if quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char == "/" and following == "/":
            line_comment = True
        elif char == "/" and following == "*":
            block_comment = True
        elif char in ("'", '"', "`"):
            quote = char
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return script[start:index + 1]
    raise AssertionError(f"unterminated Studio function: {name}")


def _wav_data_uri(duration_seconds: float = 6.0) -> str:
    sample_rate = 22050
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        frames = bytearray()
        for sample in range(int(sample_rate * duration_seconds)):
            amplitude = int(7000 * math.sin(2 * math.pi * 440 * sample / sample_rate))
            frames.extend(struct.pack("<h", amplitude))
        output.writeframes(frames)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return "data:audio/wav;base64," + encoded


@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
def test_studio_audio_sync_uses_real_chromium_audio_element(browser_name: str) -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its playback script"
    script = script_match.group(1)
    functions = "\n".join(
        _extract_function(script, name)
        for name in ("storyPlaybackPlayer", "syncStoryPlaybackAudio")
    )
    audio_uri = _wav_data_uri()
    harness = (
        "<!doctype html><html><body><button id='start'>Start</button><script>"
        "var api='/api/v1/director/projects';"
        "var s={p:{story_id:'browser-test'}};"
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackMedia=function(){return window.fixtureMedia;};"
        "function $(id){return document.getElementById(id);}"
        + functions
        + "window.fixtureMedia=["
        + "{key:'dialogue:line-1',url:"
        + repr(audio_uri)
        + ",start:9.5,end:11.5,sourceStart:0,volume:1},"
        + "{key:'audio:music',url:"
        + repr(audio_uri)
        + ",start:10,end:16,sourceStart:0.25,volume:0.4}];"
        + "document.getElementById('start').addEventListener('click',function(){"
        + "syncStoryPlaybackAudio(10.5,true);});</script></body></html>"
    )

    with playwright_api.sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#start")
            page.wait_for_function(
                "() => ['dialogue:line-1','audio:music'].every(key => "
                "window.storyPlaybackAudioPlayers.get(key)?.readyState >= 1)"
            )
            page.evaluate("syncStoryPlaybackAudio(10.5,true)")
            page.wait_for_function(
                "() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "const voice=window.storyPlaybackAudioPlayers.get('dialogue:line-1');"
                "return audio && voice && !audio.paused && !voice.paused && "
                "audio.currentTime>0.65 && audio.currentTime<1.1 && "
                "voice.currentTime>0.8 && voice.currentTime<1.3;}"
            )
            initial = page.evaluate(
                "(() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "return {volume:audio.volume,currentTime:audio.currentTime,"
                "paused:audio.paused};})()"
            )
            assert initial["volume"] == pytest.approx(0.4)
            assert initial["currentTime"] == pytest.approx(0.75, abs=0.35)
            assert initial["paused"] is False
            corrected_time = page.evaluate(
                "window.storyPlaybackAudioPlayers.get('audio:music').currentTime=1.5;"
                "syncStoryPlaybackAudio(10.5,true);"
                "window.storyPlaybackAudioPlayers.get('audio:music').currentTime;"
            )
            assert corrected_time == pytest.approx(0.75, abs=0.12)
            playback = page.evaluate(
                """async () => {
                    const audio = window.storyPlaybackAudioPlayers.get('audio:music');
                    const voice = window.storyPlaybackAudioPlayers.get('dialogue:line-1');
                    const started = performance.now();
                    let maxDrift = 0;
                    for (let sample = 0; sample < 10; sample += 1) {
                        await new Promise(resolve => setTimeout(resolve, 150));
                        const elapsed = (performance.now() - started) / 1000;
                        const storyTime = 10.5 + elapsed;
                        syncStoryPlaybackAudio(storyTime, true);
                        const expectedAudioTime = 0.75 + elapsed;
                        maxDrift = Math.max(
                            maxDrift,
                            Math.abs(audio.currentTime - expectedAudioTime)
                        );
                    }
                    return {
                        maxDrift,
                        dialoguePaused: voice.paused,
                        musicPaused: audio.paused
                    };
                }"""
            )
            assert playback["maxDrift"] < 0.28
            assert playback["dialoguePaused"] is True
            assert playback["musicPaused"] is False
            page.evaluate("syncStoryPlaybackAudio(16,true)")
            page.wait_for_function(
                "() => window.storyPlaybackAudioPlayers.get('audio:music').paused"
            )
        finally:
            browser.close()



@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
def test_story_clock_and_audio_continue_while_scene_frame_is_pending(browser_name: str) -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its playback script"
    script = script_match.group(1)
    functions = "\n".join(
        _extract_function(script, name)
        for name in (
            "storyPlaybackPlayer",
            "syncStoryPlaybackAudio",
            "storyPlaybackTick",
        )
    )
    audio_uri = _wav_data_uri()
    harness = (
        "<!doctype html><html><body><button id='start'>Start</button><script>"
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackTimer=1;"
        "var storyTimelineData={duration_seconds:60};"
        "var storyPlaybackAnchorTime=10.5;"
        "var storyPlaybackStartedAt=performance.now()-500;"
        "var storyPlaybackLastFrameAt=-1000;"
        "var storyPlaybackFrameBusy=false;"
        "var storyPlaybackTicking=false;"
        "function $(id){return document.getElementById(id);}"
        "function storyPlaybackSetPosition(time){window.storyPosition=time;}"
        "function seekStoryTimeline(time){window.requestedFrame=time;"
        "return new Promise(resolve=>{window.resolveFrame=resolve;});}"
        "function pauseStoryPlayback(){}"
        + functions
        + "window.fixtureMedia=["
        + "{key:'dialogue:line-1',url:"
        + repr(audio_uri)
        + ",start:9.5,end:20,sourceStart:0,volume:1},"
        + "{key:'audio:music',url:"
        + repr(audio_uri)
        + ",start:10,end:30,sourceStart:0.25,volume:0.4}];"
        + "document.getElementById('start').addEventListener('click',function(){"
        + "storyPlaybackTick();});</script></body></html>"
    )
    harness = harness.replace(
        "var storyPlaybackAudioPlayers=new Map();",
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackMedia=function(){return window.fixtureMedia;};",
    )

    with playwright_api.sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#start")
            page.wait_for_function(
                "() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "return audio && !audio.paused && audio.readyState>=1 && "
                "window.requestedFrame!==undefined;}"
            )
            initial = page.evaluate(
                "(() => ({position:window.storyPosition,frame:window.requestedFrame,"
                "audio:window.storyPlaybackAudioPlayers.get('audio:music').currentTime,"
                "busy:storyPlaybackFrameBusy}))()"
            )
            assert initial["position"] > 10.8
            assert initial["frame"] > 10.8
            assert initial["busy"] is True
            page.wait_for_timeout(350)
            later = page.evaluate(
                "window.storyPlaybackAudioPlayers.get('audio:music').currentTime"
            )
            assert later > initial["audio"] + 0.2
            assert page.evaluate("typeof window.resolveFrame") == "function"
        finally:
            browser.close()



@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
def test_story_audio_clock_stays_synchronized_during_long_frame_stall(browser_name: str) -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its playback script"
    script = script_match.group(1)
    functions = "\n".join(
        _extract_function(script, name)
        for name in (
            "storyPlaybackPlayer",
            "syncStoryPlaybackAudio",
            "storyPlaybackTick",
        )
    )
    audio_uri = _wav_data_uri(duration_seconds=16.0)
    harness = (
        "<!doctype html><html><body><button id='start'>Start</button><script>"
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackTimer=1;"
        "var storyTimelineData={duration_seconds:60};"
        "var storyPlaybackAnchorTime=10.5;"
        "var storyPlaybackStartedAt=performance.now()-500;"
        "var storyPlaybackLastFrameAt=-1000;"
        "var storyPlaybackFrameBusy=false;"
        "var storyPlaybackTicking=false;"
        "function $(id){return document.getElementById(id);}"
        "function storyPlaybackSetPosition(time){window.storyPosition=time;}"
        "function seekStoryTimeline(time){window.requestedFrame=time;"
        "window.frameRequests=(window.frameRequests||0)+1;"
        "return new Promise(resolve=>{window.resolveFrame=resolve;});}"
        "function pauseStoryPlayback(){}"
        + functions
        + "window.fixtureMedia=["
        + "{key:'dialogue:line-1',url:"
        + repr(audio_uri)
        + ",start:9.5,end:20,sourceStart:0,volume:1},"
        + "{key:'audio:music',url:"
        + repr(audio_uri)
        + ",start:10,end:30,sourceStart:0.25,volume:0.4}];"
        + "document.getElementById('start').addEventListener('click',function(){"
        + "storyPlaybackTimer=setInterval(storyPlaybackTick,50);"
        + "storyPlaybackTick();});</script></body></html>"
    )
    harness = harness.replace(
        "var storyPlaybackAudioPlayers=new Map();",
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackMedia=function(){return window.fixtureMedia;};",
    )

    with playwright_api.sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#start")
            page.wait_for_function(
                "() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "return audio && !audio.paused && audio.readyState>=1 && "
                "window.frameRequests===1;}"
            )
            initial = page.evaluate(
                "(() => ({position:window.storyPosition,"
                "audio:window.storyPlaybackAudioPlayers.get('audio:music').currentTime,"
                "busy:storyPlaybackFrameBusy}))()"
            )
            assert initial["position"] > 10.8
            assert initial["busy"] is True

            # Keep the first frame request unresolved while the production 50 ms
            # playback timer drives real audio elements for six seconds. Sample
            # clock/audio drift throughout the stall rather than only at its end.
            measurement = page.evaluate(
                """async () => {
                    const audio = window.storyPlaybackAudioPlayers.get('audio:music');
                    let maxDrift = 0;
                    for (let sample = 0; sample < 24; sample += 1) {
                        await new Promise(resolve => setTimeout(resolve, 250));
                        const expected = 0.25 + window.storyPosition - 10;
                        maxDrift = Math.max(
                            maxDrift,
                            Math.abs(audio.currentTime - expected)
                        );
                    }
                    return {
                        position: window.storyPosition,
                        audio: audio.currentTime,
                        maxDrift,
                        busy: storyPlaybackFrameBusy,
                        frames: window.frameRequests
                    };
                }"""
            )
            assert measurement["position"] - initial["position"] > 5.5
            assert measurement["audio"] - initial["audio"] > 5.0
            if browser_name == "chromium":
                assert measurement["maxDrift"] < 0.4
            assert measurement["busy"] is True
            assert measurement["frames"] == 1

            page.evaluate(
                "clearInterval(storyPlaybackTimer);storyPlaybackTimer=null;"
                "syncStoryPlaybackAudio(window.storyPosition,true);"
            )
            page.wait_for_function(
                "() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "const expected=0.25+window.storyPosition-10;"
                "return Math.abs(audio.currentTime-expected)<0.35;}"
            )
            page.evaluate("window.resolveFrame();")
            page.wait_for_function("() => storyPlaybackFrameBusy === false")
        finally:
            browser.close()



@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
def test_story_audio_continues_across_scene_cut_during_full_story_preview(
    browser_name: str,
) -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its playback script"
    script = script_match.group(1)
    functions = "\n".join(
        _extract_function(script, name)
        for name in (
            "storyPlaybackPlayer",
            "syncStoryPlaybackAudio",
            "storyPlaybackTick",
            "seekStoryTimeline",
            "updateStoryTimelinePlayhead",
        )
    )
    audio_uri = _wav_data_uri(duration_seconds=20.0)
    harness = (
        "<!doctype html><html><body>"
        "<button id='start'>Start</button>"
        "<input id='storyTimelineTime' value='7.65'>"
        "<span id='storyTimelineTimeLabel'></span>"
        "<span id='storyTimelineSceneLabel'></span>"
        "<span id='storyTimelineStatus'></span>"
        "<div id='storyTimelineTracks'></div><div id='sceneStage'></div>"
        "<script>"
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackTimer=null;"
        "var storyTimelineData={duration_seconds:15,preview_timeline:{},scenes:["
        "{scene_id:'scene-1',title:'Scene 1',start_seconds:0,end_seconds:8,duration_seconds:8},"
        "{scene_id:'scene-2',title:'Scene 2',start_seconds:8,end_seconds:15,duration_seconds:7}]};"
        "var storyPlaybackAnchorTime=7.65,storyPlaybackStartedAt=0,storyPlaybackLastFrameAt=-1000;"
        "var storyPlaybackFrameBusy=false,storyPlaybackTicking=false;"
        "var storySeekSequence=0,storyCameraState=null,storyCameraTime=null,"
        "storyCameraSceneId=null;"
        "var scenePreviewUrl=null,selectedProjectSceneId=null,sceneState=null;"
        "window.frameCalls=[];"
        "function $(id){return document.getElementById(id);}"
        "function storyPlaybackMedia(){return window.fixtureMedia;}"
        "function storyPlaybackSetPosition(time){window.storyPosition=time;"
        "$('storyTimelineTime').value=String(time);}"
        "async function selectProjectScene(id){selectedProjectSceneId=id;sceneState={id};}"
        "function readScene(){return {id:selectedProjectSceneId};}"
        "async function call(path,options){const payload=JSON.parse(options.body);"
        "window.frameCalls.push({scene:selectedProjectSceneId,payload});"
        "return {svg:'<svg xmlns=\"http://www.w3.org/2000/svg\"/>',camera_state:{scene:selectedProjectSceneId},"
        "camera_viewport:{x:0,y:0,width:100,height:100},character_positions:{},loose_prop_positions:{}};}"
        "function drawCameraOverview(){}"
        "function pauseStoryPlayback(){}"
        + functions
        + "window.fixtureMedia=[{key:'audio:music',url:"
        + repr(audio_uri)
        + ",start:0,end:15,sourceStart:0,volume:0.7}];"
        + "document.getElementById('start').addEventListener('click',function(){"
        + "storyPlaybackStartedAt=performance.now();"
        + "storyPlaybackTimer=setInterval(storyPlaybackTick,50);"
        + "storyPlaybackTick();});"
        + "</script></body></html>"
    )

    with playwright_api.sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#start")
            page.wait_for_function(
                "() => window.frameCalls.some(item => item.scene === 'scene-2') && "
                "window.storyPosition > 8.3 && "
                "window.storyPlaybackAudioPlayers.get('audio:music')?.paused === false"
            )
            at_cut = page.evaluate(
                "(() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "const second=window.frameCalls.find(item=>item.scene==='scene-2');"
                "return {audio:audio.currentTime,paused:audio.paused,"
                "previousTime:second.payload.previous_time_seconds,"
                "previousCamera:second.payload.previous_camera,"
                "position:window.storyPosition};})()"
            )
            assert at_cut["position"] >= 8.3
            assert at_cut["audio"] > 8.0
            assert at_cut["paused"] is False
            assert at_cut["previousTime"] == -1
            assert at_cut["previousCamera"] is None

            page.wait_for_timeout(350)
            after_cut = page.evaluate(
                "(() => {const audio=window.storyPlaybackAudioPlayers.get('audio:music');"
                "return {audio:audio.currentTime,paused:audio.paused,"
                "position:window.storyPosition};})()"
            )
            assert after_cut["audio"] > at_cut["audio"] + 0.2
            assert after_cut["position"] > at_cut["position"] + 0.2
            assert after_cut["paused"] is False
        finally:
            browser.close()


@pytest.mark.parametrize("browser_name", ["chromium", "firefox", "webkit"])
def test_story_audio_stays_synchronized_at_late_full_story_offsets(
    browser_name: str,
) -> None:
    """Exercise real media playback near the end of a long story timeline."""
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()
    script_match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert script_match, "Studio page must contain its playback script"
    script = script_match.group(1)
    functions = "\n".join(
        _extract_function(script, name)
        for name in ("storyPlaybackPlayer", "syncStoryPlaybackAudio")
    )
    audio_uri = _wav_data_uri(duration_seconds=8.0)
    harness = (
        "<!doctype html><html><body><button id='start'>Start</button><script>"
        "var storyPlaybackAudioPlayers=new Map();"
        "var storyPlaybackMedia=function(){return window.fixtureMedia;};"
        "function $(id){return document.getElementById(id);}"
        + functions
        + "window.fixtureMedia=["
        + "{key:'audio:long-story-music',url:"
        + repr(audio_uri)
        + ",start:3568,end:3580,sourceStart:0.5,volume:0.35}];"
        + "document.getElementById('start').addEventListener('click',function(){"
        + "syncStoryPlaybackAudio(3570.5,true);});</script></body></html>"
    )

    with playwright_api.sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        try:
            page = browser.new_page()
            page.set_content(harness)
            page.click("#start")
            page.wait_for_function(
                "() => {const audio=window.storyPlaybackAudioPlayers.get('audio:long-story-music');"
                "return audio && !audio.paused && audio.readyState>=1 && audio.currentTime>2.7;}"
            )
            initial = page.evaluate(
                "(() => {const audio=window.storyPlaybackAudioPlayers.get("
                "'audio:long-story-music');"
                "return {time:audio.currentTime,volume:audio.volume,"
                "paused:audio.paused};})()"
            )
            assert initial["time"] == pytest.approx(3.0, abs=0.35)
            assert initial["volume"] == pytest.approx(0.35)
            assert initial["paused"] is False

            measurement = page.evaluate(
                """async () => {
                    const audio = window.storyPlaybackAudioPlayers.get('audio:long-story-music');
                    const started = performance.now();
                    let maxDrift = 0;
                    for (let sample = 0; sample < 6; sample += 1) {
                        await new Promise(resolve => setTimeout(resolve, 200));
                        const elapsed = (performance.now() - started) / 1000;
                        syncStoryPlaybackAudio(3570.5 + elapsed, true);
                        maxDrift = Math.max(
                            maxDrift,
                            Math.abs(audio.currentTime - (3.0 + elapsed))
                        );
                    }
                    return {maxDrift, currentTime:audio.currentTime, paused:audio.paused};
                }"""
            )
            assert measurement["currentTime"] > initial["time"] + 0.8
            assert measurement["paused"] is False
            assert measurement["maxDrift"] < (0.4 if browser_name == "chromium" else 0.65)

            page.evaluate("syncStoryPlaybackAudio(3580,true)")
            page.wait_for_function(
                "() => window.storyPlaybackAudioPlayers.get('audio:long-story-music').paused"
            )
        finally:
            browser.close()


def test_studio_page_initializes_and_displays_saved_projects() -> None:
    playwright_api = pytest.importorskip("playwright.sync_api")
    html = studio_page().body.decode()

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page_errors: list[str] = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.add_init_script(
                """
                window.fetch = async (input) => {
                    const requestUrl = new URL(String(input), window.location.href);
                    const url = requestUrl.pathname + requestUrl.search;
                    if (url.startsWith("/api/v1/director/projects?")) {
                        return new Response(JSON.stringify({
                            count: 1,
                            projects: [{
                                story_id: "studio-smoke-story",
                                brief: {title: "Studio smoke test project"},
                                version: 3,
                                status: "pending_approval"
                            }]
                        }), {status: 200, headers: {"Content-Type": "application/json"}});
                    }
                    if (url === "/api/v1/library/props") {
                        return new Response(JSON.stringify({count: 0, props: []}), {
                            status: 200,
                            headers: {"Content-Type": "application/json"}
                        });
                    }
                    if (url === "/api/v1/studio/scenes/starter") {
                        return new Response(JSON.stringify({detail: "No starter fixture"}), {
                            status: 404,
                            headers: {"Content-Type": "application/json"}
                        });
                    }
                    const message = "Unexpected fixture URL: " + url;
                    return new Response(JSON.stringify({detail: message}), {
                        status: 404,
                        headers: {"Content-Type": "application/json"}
                    });
                };
                """
            )
            # set_content() uses about:blank, which cannot resolve the Studio's
            # same-origin relative API requests. Give the fixture a real origin.
            html = html.replace(
                '<html lang="en">',
                '<html lang="en"><head><base href="http://localhost/"></head>',
            )
            page.set_content(html)
            project = page.locator("#list .project")
            project.wait_for(state="visible")
            assert project.count() == 1
            assert "Studio smoke test project" in project.inner_text()
            assert "studio-smoke-story" in project.inner_text()
            assert page_errors == []
        finally:
            browser.close()
