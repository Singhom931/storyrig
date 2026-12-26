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


def test_studio_audio_sync_uses_real_chromium_audio_element() -> None:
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
        browser = playwright.chromium.launch()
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
