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
      PYTHONPATH: ["src", process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    },
  },
);
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script, "Studio must expose its inline playback script");

function extractFunction(source, name) {
  const marker = source.includes(`async function ${name}(`)
    ? `async function ${name}(`
    : `function ${name}(`;
  const start = source.indexOf(marker);
  assert.notEqual(start, -1, `missing Studio function: ${name}`);
  const open = source.indexOf("{", start);
  let depth = 0;
  let quote = null;
  let escaped = false;
  let lineComment = false;
  let blockComment = false;

  for (let index = open; index < source.length; index += 1) {
    const char = source[index];
    const next = source[index + 1];
    if (lineComment) {
      if (char === "\n") lineComment = false;
      continue;
    }
    if (blockComment) {
      if (char === "*" && next === "/") {
        blockComment = false;
        index += 1;
      }
      continue;
    }
    if (quote) {
      if (escaped) escaped = false;
      else if (char === "\\") escaped = true;
      else if (char === quote) quote = null;
      continue;
    }
    if (char === "/" && next === "/") {
      lineComment = true;
      index += 1;
    } else if (char === "/" && next === "*") {
      blockComment = true;
      index += 1;
    } else if (char === "'" || char === '"' || char === "`") {
      quote = char;
    } else if (char === "{") {
      depth += 1;
    } else if (char === "}") {
      depth -= 1;
      if (depth === 0) return source.slice(start, index + 1);
    }
  }
  assert.fail(`unterminated Studio function: ${name}`);
}

class FakeAudio {
  constructor() {
    this.preload = "";
    this.src = "";
    this.volume = 1;
    this.currentTime = 0;
    this.readyState = 1;
    this.paused = true;
    this.dataset = {};
    this.playCalls = 0;
    this.pauseCalls = 0;
  }
  play() {
    this.playCalls += 1;
    this.paused = false;
    return Promise.resolve();
  }
  pause() {
    this.pauseCalls += 1;
    this.paused = true;
  }
}

function makeHarness(names) {
  const elements = new Map();
  const context = vm.createContext({
    Audio: FakeAudio,
    api: "/api/v1/director/projects",
    clearInterval() {},
    encodeURIComponent,
    performance: { now: () => 2500 },
    setInterval: () => 17,
    s: { p: { story_id: "story 1" } },
    storyPlaybackAudioPlayers: new Map(),
    storyTimelineData: null,
    $: (id) => {
      if (!elements.has(id)) {
        elements.set(id, {
          value: "0",
          textContent: "",
          disabled: false,
        });
      }
      return elements.get(id);
    },
  });
  const declarations = names.map((name) => extractFunction(script, name)).join("\n");
  vm.runInContext(declarations, context);
  return { context, elements };
}

test("story playback media maps dialogue and trimmed production audio to story time", () => {
  const { context } = makeHarness(["storyPlaybackMedia"]);
  context.storyTimelineData = {
    tracks: {
      dialogue: [
        {
          id: "line one",
          audio_file: "line.wav",
          start_seconds: 1,
          end_seconds: 3,
        },
      ],
      production_audio: [
        {
          id: "music",
          file: "mix.wav",
          start_seconds: 4,
          end_seconds: 9,
          source_start_seconds: 1.5,
          volume: 0.6,
        },
      ],
    },
  };

  const media = context.storyPlaybackMedia();
  assert.equal(media.length, 2);
  assert.equal(media[0].key, "dialogue:line one");
  assert.equal(media[0].start, 1);
  assert.equal(media[0].end, 3);
  assert.equal(media[0].url, "/api/v1/director/projects/story%201/dialogue/cues/line%20one/audio");
  assert.deepEqual(
    { key: media[1].key, start: media[1].start, end: media[1].end,
      sourceStart: media[1].sourceStart, volume: media[1].volume },
    { key: "audio:music", start: 4, end: 9, sourceStart: 1.5, volume: 0.6 },
  );
});

test("audio playback honors active windows, source trim offsets, volume and drift tolerance", () => {
  const { context } = makeHarness(["storyPlaybackPlayer", "storyPlaybackMedia", "syncStoryPlaybackAudio"]);
  context.storyTimelineData = {
    tracks: {
      dialogue: [],
      production_audio: [
        {
          id: "music",
          file: "mix.wav",
          start_seconds: 4,
          end_seconds: 9,
          source_start_seconds: 1.5,
          volume: 0.6,
        },
      ],
    },
  };

  context.syncStoryPlaybackAudio(3.99, true);
  const player = context.storyPlaybackAudioPlayers.get("audio:music");
  assert.ok(player);
  assert.equal(player.paused, true, "audio must stay paused before its story-time window");

  context.syncStoryPlaybackAudio(5.25, true);
  assert.equal(player.currentTime, 2.75, "trim offset plus elapsed story time determines source time");
  assert.equal(player.volume, 0.6);
  assert.equal(player.playCalls, 1);

  context.syncStoryPlaybackAudio(5.4, true);
  assert.equal(player.currentTime, 2.75, "sub-threshold drift must not trigger a seek");

  context.syncStoryPlaybackAudio(9, true);
  assert.equal(player.paused, true, "the audio end boundary is exclusive");
});

test("paused synchronization stops existing players without creating new media", () => {
  const { context } = makeHarness(["syncStoryPlaybackAudio"]);
  const player = new FakeAudio();
  player.paused = false;
  context.storyPlaybackAudioPlayers.set("audio:old", player);
  context.syncStoryPlaybackAudio(5, false);
  assert.equal(player.paused, true);
  assert.equal(context.storyPlaybackAudioPlayers.size, 1);
});

test("pause invalidates pending frame work and clears retry-blocked audio state", () => {
  const { context, elements } = makeHarness([
    "syncStoryPlaybackAudio",
    "pauseStoryPlayback",
  ]);
  const player = new FakeAudio();
  player.dataset.playBlocked = "1";
  player.dataset.playPending = "1";
  context.storyPlaybackAudioPlayers.set("audio:music", player);
  context.storyTimelineData = { duration_seconds: 12 };
  context.storySeekSequence = 41;
  context.storyPlaybackTimer = 9;
  let cleared = null;
  context.clearInterval = (timer) => { cleared = timer; };

  context.pauseStoryPlayback();

  assert.equal(context.storySeekSequence, 42);
  assert.equal(cleared, 9);
  assert.equal(context.storyPlaybackTimer, null);
  assert.equal(player.paused, true);
  assert.equal("playBlocked" in player.dataset, false);
  assert.equal("playPending" in player.dataset, false);
  assert.equal(elements.get("storyTimelinePause").disabled, true);
  assert.equal(elements.get("storyTimelinePlay").disabled, false);
});

test("playback clock advances independently while frame rendering is throttled", async () => {
  const { context } = makeHarness(["storyPlaybackTick"]);
  context.storyTimelineData = { duration_seconds: 12 };
  context.storyPlaybackTimer = 1;
  context.storyPlaybackAnchorTime = 2;
  context.storyPlaybackStartedAt = 500;
  context.storyPlaybackFrameBusy = true;
  context.storyPlaybackLastFrameAt = 0;
  const positions = [];
  const audioTimes = [];
  let frameCalls = 0;
  context.storyPlaybackSetPosition = (time) => positions.push(time);
  context.syncStoryPlaybackAudio = (time, playing) => audioTimes.push({ time, playing });
  context.seekStoryTimeline = async () => { frameCalls += 1; };

  context.storyPlaybackTick();

  assert.deepEqual(positions, [4]);
  assert.deepEqual(audioTimes, [{ time: 4, playing: true }]);
  assert.equal(frameCalls, 0, "a busy frame must not block the story clock or audio sync");

  context.storyPlaybackFrameBusy = false;
  context.storyPlaybackTick();
  assert.equal(frameCalls, 1);
  assert.equal(context.storyPlaybackFrameBusy, true);
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(context.storyPlaybackFrameBusy, false);
});


test("playback completion renders the final story frame after invalidating an in-flight frame", async () => {
  const { context, elements } = makeHarness(["storyPlaybackTick"]);
  context.storyTimelineData = { duration_seconds: 10 };
  context.storyPlaybackTimer = 7;
  context.storyPlaybackAnchorTime = 9;
  context.storyPlaybackStartedAt = 0;
  context.storyPlaybackFrameBusy = true;
  context.storyPlaybackLastFrameAt = 0;
  context.storyPlaybackTicking = false;
  context.storySeekSequence = 12;
  const calls = [];
  const audio = [];
  context.performance.now = () => 2500;
  const timelineTime = context.$("storyTimelineTime");
  context.storyPlaybackSetPosition = (time) => { timelineTime.value = String(time); };
  context.syncStoryPlaybackAudio = (time, playing) => audio.push({ time, playing });
  context.pauseStoryPlayback = () => {
    context.storySeekSequence += 1;
    context.storyPlaybackTimer = null;
    context.pauseCalled = true;
  };
  context.seekStoryTimeline = (time) => { calls.push(time); return Promise.resolve(); };

  context.storyPlaybackTick();

  assert.equal(context.pauseCalled, true);
  assert.equal(context.storySeekSequence, 13);
  assert.deepEqual(calls, [10]);
  assert.equal(timelineTime.value, "10");
  assert.deepEqual(audio, [{ time: 10, playing: true }]);
});

function makeSceneSelectionHarness(starterForScene, previewScene) {
  const elements = new Map();
  const stage = {
    imageAlt: null,
    imageSrc: null,
    textContent: "",
    replaceChildren(image) {
      this.imageAlt = image.alt;
      this.imageSrc = image.src;
      this.textContent = "";
    },
  };
  const context = vm.createContext({
    Blob: class FakeBlob {
      constructor(parts) { this.value = parts.join(""); }
    },
    URL: {
      createObjectURL: (blob) => "blob:" + blob.value,
      revokeObjectURL: () => {},
    },
    document: { createElement: () => ({ alt: "", src: "" }) },
    sceneSelectionSequence: 0,
    scenePreviewUrl: null,
    sceneState: null,
    selectedProjectSceneId: null,
    savedSceneRequests: {},
    s: {
      p: {
        draft: {
          scenes: [
            { scene_id: "scene-a", title: "Scene A" },
            { scene_id: "scene-b", title: "Scene B" },
          ],
        },
      },
    },
    projectScenes: () => context.s.p.draft.scenes,
    readScene: () => ({ ...context.sceneState }),
    writeScene: () => {},
    populateSceneControls: () => {},
    starterForProjectScene: starterForScene,
    call: previewScene,
    drawCameraOverview: () => {},
    updateProjectSceneLabel: () => {},
    $: (id) => {
      if (id === "sceneStage") return stage;
      if (!elements.has(id)) elements.set(id, { value: "", textContent: "" });
      return elements.get(id);
    },
  });
  vm.runInContext(
    [
      extractFunction(script, "renderScenePreview"),
      extractFunction(script, "selectProjectScene"),
    ].join("\n"),
    context,
  );
  return { context, stage, elements };
}

function deferred() {
  let resolve;
  let reject;
  const promise = new Promise((res, rej) => { resolve = res; reject = rej; });
  return { promise, resolve, reject };
}

test("latest scene selection wins when starter layouts resolve out of order", async () => {
  const pending = new Map();
  const harness = makeSceneSelectionHarness(
    (item) => {
      const request = deferred();
      pending.set(item.scene_id, request);
      return request.promise;
    },
    async (_url, options) => ({ svg: "frame:" + JSON.parse(options.body).id }),
  );

  const first = harness.context.selectProjectScene("scene-a");
  const second = harness.context.selectProjectScene("scene-b");
  pending.get("scene-b").resolve({ id: "scene-b", title: "Scene B layout" });
  await second;
  pending.get("scene-a").resolve({ id: "scene-a", title: "Scene A layout" });
  await first;

  assert.equal(harness.context.selectedProjectSceneId, "scene-b");
  assert.equal(harness.context.sceneState.id, "scene-b");
  assert.equal(harness.stage.imageSrc, "blob:frame:scene-b");
  assert.equal(harness.elements.get("projectSceneSelect").value, "scene-b");
});

test("late scene preview cannot overwrite the latest selected scene", async () => {
  const previews = new Map();
  const harness = makeSceneSelectionHarness(
    async (item) => ({ id: item.scene_id, title: item.title }),
    (_url, options) => {
      const sceneId = JSON.parse(options.body).id;
      const request = deferred();
      previews.set(sceneId, request);
      return request.promise;
    },
  );

  const first = harness.context.selectProjectScene("scene-a");
  await new Promise((resolve) => setImmediate(resolve));
  assert.ok(previews.has("scene-a"));

  const second = harness.context.selectProjectScene("scene-b");
  await new Promise((resolve) => setImmediate(resolve));
  assert.ok(previews.has("scene-b"));

  previews.get("scene-b").resolve({ svg: "frame B" });
  await second;
  assert.equal(harness.stage.imageSrc, "blob:frame B");

  previews.get("scene-a").resolve({ svg: "frame A" });
  await first;
  assert.equal(harness.context.selectedProjectSceneId, "scene-b");
  assert.equal(harness.context.sceneState.id, "scene-b");
  assert.equal(harness.stage.imageSrc, "blob:frame B");
  assert.equal(harness.elements.get("projectSceneSelect").value, "scene-b");
});
