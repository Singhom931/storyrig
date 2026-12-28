import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import path from "node:path";
import test from "node:test";
import vm from "node:vm";

const html = execFileSync(
  "python",
  ["-c", "from storyrig.studio import studio_page; import sys; sys.stdout.write(studio_page().body.decode())"],
  {
    encoding: "utf8",
    env: {
      ...process.env,
      PYTHONIOENCODING: "utf-8",
      PYTHONPATH: ["src", process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    },
  },
);
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script, "Studio must expose its inline playback script");

function extractFunction(source, name) {
  const marker = `function ${name}(`;
  const start = source.indexOf(marker);
  assert.notEqual(start, -1, `missing Studio function: ${name}`);
  const open = source.indexOf("{", start);
  let depth = 0;
  let quote = null;
  let escaped = false;
  for (let index = open; index < source.length; index += 1) {
    const char = source[index];
    if (quote) {
      if (escaped) escaped = false;
      else if (char === "\\\\") escaped = true;
      else if (char === quote) quote = null;
      continue;
    }
    if (char === "'" || char === '"' || char === "`") quote = char;
    else if (char === "{") depth += 1;
    else if (char === "}") {
      depth -= 1;
      if (depth === 0) return source.slice(start, index + 1);
    }
  }
  assert.fail(`unterminated Studio function: ${name}`);
}

test("long-session audio drift stays bounded and is periodically corrected", () => {
  let clockMs = 0;
  let corrections = 0;
  class ClockedAudio {
    constructor() {
      this.preload = "";
      this.src = "";
      this.volume = 1;
      this.readyState = 1;
      this.paused = true;
      this.dataset = {};
      this.rate = 1.001;
      this.baseTime = 0;
      this.baseClock = clockMs;
    }
    get currentTime() {
      if (this.paused) return this.baseTime;
      return this.baseTime + ((clockMs - this.baseClock) / 1000) * this.rate;
    }
    set currentTime(value) {
      this.baseTime = value;
      this.baseClock = clockMs;
      corrections += 1;
    }
    play() {
      if (this.paused) {
        this.baseTime = this.currentTime;
        this.baseClock = clockMs;
        this.paused = false;
      }
      return Promise.resolve();
    }
    pause() {
      this.baseTime = this.currentTime;
      this.baseClock = clockMs;
      this.paused = true;
    }
  }

  const context = vm.createContext({
    Audio: ClockedAudio,
    api: "/api/v1/director/projects",
    encodeURIComponent,
    s: { p: { story_id: "long-session" } },
    storyPlaybackAudioPlayers: new Map(),
    storyTimelineData: {
      duration_seconds: 1800,
      tracks: {
        dialogue: [],
        production_audio: [{
          id: "music-bed",
          file: "music.wav",
          start_seconds: 0,
          end_seconds: null,
          source_start_seconds: 0,
          volume: 0.7,
        }],
      },
    },
    $: () => ({ textContent: "" }),
  });
  vm.runInContext(
    [
      extractFunction(script, "storyPlaybackPlayer"),
      extractFunction(script, "storyPlaybackMedia"),
      extractFunction(script, "syncStoryPlaybackAudio"),
    ].join("\\n"),
    context,
  );

  const durationSeconds = 30 * 60;
  let maximumObservedDrift = 0;
  for (let elapsed = 0; elapsed <= durationSeconds; elapsed += 0.05) {
    clockMs = elapsed * 1000;
    context.syncStoryPlaybackAudio(elapsed, true);
    const player = context.storyPlaybackAudioPlayers.get("audio:music-bed");
    assert.ok(player && !player.paused, "the music bed should remain active");
    maximumObservedDrift = Math.max(
      maximumObservedDrift,
      Math.abs(player.currentTime - elapsed),
    );
  }

  assert.ok(corrections > 1, "drift correction should run repeatedly during a long session");
  assert.ok(
    maximumObservedDrift <= 0.31,
    `observed drift ${maximumObservedDrift.toFixed(3)}s exceeded the 280ms correction tolerance plus tick interval`,
  );
});
