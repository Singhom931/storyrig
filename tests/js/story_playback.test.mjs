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
    this.playMutedStates = [];
  }
  play() {
    this.playCalls += 1;
    this.playMutedStates.push(this.muted);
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


function makeStorySeekHarness() {
  const elements = new Map();
  const stage = {
    imageAlt: null,
    imageSrc: null,
    replaceChildren(image) {
      this.imageAlt = image.alt;
      this.imageSrc = image.src;
    },
  };
  const calls = [];
  const pending = [];
  const context = vm.createContext({
    Blob: class FakeBlob {
      constructor(parts) { this.value = parts.join(""); }
    },
    URL: {
      createObjectURL: (blob) => "blob:" + blob.value,
      revokeObjectURL: () => {},
    },
    document: { createElement: () => ({ alt: "", src: "" }) },
    storyPlaybackTimer: null,
    storyPlaybackTicking: false,
    storySeekSequence: 0,
    storyCameraState: null,
    storyCameraTime: null,
    storyCameraSceneId: null,
    scenePreviewUrl: null,
    sceneState: null,
    selectedProjectSceneId: null,
    storyTimelineData: {
      duration_seconds: 13,
      preview_timeline: { id: "preview", duration_seconds: 13 },
      scenes: [
        { scene_id: "scene-a", title: "Scene A", start_seconds: 0, end_seconds: 8, duration_seconds: 8 },
        { scene_id: "scene-b", title: "Scene B", start_seconds: 8, end_seconds: 13, duration_seconds: 5 },
      ],
    },
    selectProjectScene: async (sceneId) => {
      context.selectedProjectSceneId = sceneId;
      context.sceneState = { id: sceneId, title: sceneId };
    },
    readScene: () => ({ ...context.sceneState }),
    call: (_url, options) => {
      const request = JSON.parse(options.body);
      const response = deferred();
      calls.push(request);
      pending.push(response);
      return response.promise;
    },
    drawCameraOverview: () => {},
    updateStoryTimelinePlayhead: () => {},
    $: (id) => {
      if (id === "sceneStage") return stage;
      if (!elements.has(id)) elements.set(id, { value: "", textContent: "" });
      return elements.get(id);
    },
  });
  vm.runInContext(extractFunction(script, "seekStoryTimeline"), context);
  return { context, calls, pending, stage, elements };
}

test("full-story preview resets camera at an exact scene cut and carries it within the new scene", async () => {
  const harness = makeStorySeekHarness();

  const beforeCut = harness.context.seekStoryTimeline(7.99);
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(harness.calls[0].time_seconds, 7.99);
  assert.equal(harness.calls[0].previous_time_seconds, -1);
  assert.equal(harness.calls[0].previous_camera, null);
  harness.pending[0].resolve({
    svg: "frame before cut",
    camera_state: { x: 120, y: 80, zoom: 1.2 },
    camera_viewport: { x: 0, y: 0, width: 800, height: 450 },
    character_positions: [],
    loose_prop_positions: [],
  });
  await beforeCut;
  assert.equal(harness.context.storyCameraSceneId, "scene-a");
  assert.equal(harness.context.storyCameraTime, 7.99);

  const atCut = harness.context.seekStoryTimeline(8);
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(harness.calls[1].time_seconds, 8);
  assert.equal(harness.calls[1].previous_time_seconds, -1);
  assert.equal(harness.calls[1].previous_camera, null);
  harness.pending[1].resolve({
    svg: "first frame after cut",
    camera_state: { x: 900, y: 120, zoom: 0.8 },
    camera_viewport: { x: 500, y: 0, width: 800, height: 450 },
    character_positions: [],
    loose_prop_positions: [],
  });
  await atCut;
  assert.equal(harness.context.storyCameraSceneId, "scene-b");
  assert.equal(harness.context.storyCameraTime, 8);
  assert.equal(harness.stage.imageSrc, "blob:first frame after cut");

  const withinNewScene = harness.context.seekStoryTimeline(8.5);
  assert.equal(harness.calls[2].time_seconds, 8.5);
  assert.equal(harness.calls[2].previous_time_seconds, 8);
  assert.deepEqual(
    JSON.parse(JSON.stringify(harness.calls[2].previous_camera)),
    { x: 900, y: 120, zoom: 0.8 },
  );
  harness.pending[2].resolve({
    svg: "second frame after cut",
    camera_state: { x: 940, y: 125, zoom: 0.82 },
    camera_viewport: { x: 540, y: 5, width: 780, height: 438 },
    character_positions: [],
    loose_prop_positions: [],
  });
  await withinNewScene;
  assert.equal(harness.context.storyCameraTime, 8.5);
  assert.equal(harness.stage.imageSrc, "blob:second frame after cut");
});

test("late frame from the previous scene cannot restore its camera after a cut", async () => {
  const harness = makeStorySeekHarness();

  const previousSceneRequest = harness.context.seekStoryTimeline(7.9);
  await new Promise((resolve) => setImmediate(resolve));
  const nextSceneRequest = harness.context.seekStoryTimeline(8);
  await new Promise((resolve) => setImmediate(resolve));
  harness.pending[1].resolve({
    svg: "new scene frame",
    camera_state: { x: 900, y: 100, zoom: 0.9 },
    camera_viewport: { x: 500, y: 0, width: 800, height: 450 },
    character_positions: [],
    loose_prop_positions: [],
  });
  await nextSceneRequest;

  harness.pending[0].resolve({
    svg: "stale previous scene frame",
    camera_state: { x: 100, y: 50, zoom: 1.4 },
    camera_viewport: { x: 0, y: 0, width: 800, height: 450 },
    character_positions: [],
    loose_prop_positions: [],
  });
  await previousSceneRequest;

  assert.equal(harness.context.storyCameraSceneId, "scene-b");
  assert.equal(harness.context.storyCameraTime, 8);
  assert.equal(harness.context.storyCameraState.x, 900);
  assert.equal(harness.stage.imageSrc, "blob:new scene frame");
});


test("environment positions clamp rectangles, images, and ellipses to scene bounds", () => {
  const { context } = makeHarness(["clampEnvironmentPosition"]);
  context.sceneState = { width: 100, height: 80 };

  const rectangle = { kind: "rect", width: 30, height: 20 };
  assert.deepEqual(
    { ...context.clampEnvironmentPosition(rectangle, false, -12, 120) },
    { x: 0, y: 60 },
  );
  assert.deepEqual(
    { ...context.clampEnvironmentPosition(rectangle, false, 95, 75) },
    { x: 70, y: 60 },
  );

  const image = { width: 45, height: 35 };
  assert.deepEqual(
    { ...context.clampEnvironmentPosition(image, true, 90, -8) },
    { x: 55, y: 0 },
  );

  const ellipse = { kind: "ellipse", radius_x: 12, radius_y: 9 };
  assert.deepEqual(
    { ...context.clampEnvironmentPosition(ellipse, false, -50, 200) },
    { x: 12, y: 71 },
  );
  assert.deepEqual(
    { ...context.clampEnvironmentPosition(ellipse, false, 120, -20) },
    { x: 88, y: 9 },
  );
});


test("environment resize dimensions stay inside rectangle, image, and ellipse bounds", () => {
  const { context } = makeHarness(["clampEnvironmentSize"]);
  context.sceneState = { width: 100, height: 80 };

  const rectangle = { kind: "rect", x: 20, y: 15, width: 30, height: 20 };
  assert.deepEqual(
    { ...context.clampEnvironmentSize(rectangle, false, 120, 90) },
    { width: 80, height: 65 },
  );
  assert.deepEqual(
    { ...context.clampEnvironmentSize(rectangle, false, -4, 0) },
    { width: 1, height: 1 },
  );

  const image = { x: 5, y: 10, width: 20, height: 20 };
  assert.deepEqual(
    { ...context.clampEnvironmentSize(image, true, 200, 200) },
    { width: 95, height: 70 },
  );

  const ellipse = { kind: "ellipse", x: 40, y: 30, radius_x: 10, radius_y: 8 };
  assert.deepEqual(
    { ...context.clampEnvironmentSize(ellipse, false, 60, 60) },
    { width: 40, height: 30 },
  );
});


test("numeric environment edits clamp rectangles, images, and ellipses to scene bounds", () => {
  const { context } = makeHarness(["clampEnvironmentGeometry", "clampEnvironmentPosition", "clampEnvironmentSize"]);
  context.sceneState = { width: 100, height: 80 };

  const rectangle = { kind: "rect", x: 10, y: 10, width: 20, height: 20 };
  assert.deepEqual(
    { ...context.clampEnvironmentGeometry(rectangle, false, -10, 90, 200, 30) },
    { x: 0, y: 50, width: 100, height: 30 },
  );

  const image = { kind: "image", x: 0, y: 0, width: 20, height: 20 };
  assert.deepEqual(
    { ...context.clampEnvironmentGeometry(image, true, 80, 70, 50, 50) },
    { x: 50, y: 30, width: 50, height: 50 },
  );

  const ellipse = { kind: "ellipse", x: 50, y: 40, radius_x: 10, radius_y: 10 };
  assert.deepEqual(
    { ...context.clampEnvironmentGeometry(ellipse, false, 5, 90, 80, 60) },
    { x: 50, y: 40, width: 50, height: 40 },
  );
});


test("dialogue preview fetches saved audio, validates metadata, and releases its blob URL", async () => {
  const listeners = new Map();
  const revoked = [];
  const audio = {
    paused: true,
    hidden: true,
    duration: 1.25,
    src: "",
    currentTime: 0,
    removeAttribute(name) {
      if (name === "src") this.src = "";
    },
    load() {
      if (this.src) queueMicrotask(() => listeners.get("loadedmetadata")?.());
    },
    addEventListener(name, callback) {
      listeners.set(name, callback);
    },
    removeEventListener(name) {
      listeners.delete(name);
    },
    pause() {
      this.paused = true;
    },
    play() {
      this.paused = false;
      return Promise.resolve();
    },
  };
  const calls = [];
  const context = vm.createContext({
    URL: {
      createObjectURL: () => "blob:storyrig-preview",
      revokeObjectURL: (url) => revoked.push(url),
    },
    encodeURIComponent,
    fetch: async (url, options) => {
      calls.push({ url, options });
      return {
        ok: true,
        status: 200,
        headers: { get: (name) => name === "content-type" ? "audio/wav" : null },
        blob: async () => ({ size: 128 }),
      };
    },
    selectedDialogueCue: () => ({
      id: "line-1",
      audio_file: "dialogue/line-1.wav",
    }),
    dialogueProjectUrl: (suffix) => "/api/v1/director/projects/story-1/dialogue" + suffix,
    dialogueSay: (message, error = false) => {
      context.previewStatus = message;
      context.previewError = error;
    },
    dialogueVersion: 4,
    dialoguePreviewRequest: 0,
    dialoguePreviewObjectUrl: null,
    $: (id) => {
      assert.equal(id, "dialogueAudio");
      return audio;
    },
  });
  vm.runInContext(
    [
      extractFunction(script, "previewDialogueCue"),
      extractFunction(script, "clearDialoguePreview"),
    ].join("\n"),
    context,
  );

  await context.previewDialogueCue();
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url,
    "/api/v1/director/projects/story-1/dialogue/cues/line-1/audio?v=4");
  assert.equal(calls[0].options.cache, "no-store");
  assert.equal(audio.src, "blob:storyrig-preview");
  assert.equal(audio.hidden, false);
  assert.equal(audio.paused, false);
  assert.match(context.previewStatus, /Playing saved audio · 1.25s/);

  context.clearDialoguePreview();
  assert.equal(audio.src, "");
  assert.equal(audio.hidden, true);
  assert.deepEqual(revoked, ["blob:storyrig-preview"]);
});


test("dialogue preview reports an invalid or empty audio response", async () => {
  const audio = {
    paused: true,
    hidden: true,
    src: "",
    removeAttribute() { this.src = ""; },
    load() {},
    pause() { this.paused = true; },
  };
  const context = vm.createContext({
    URL: { createObjectURL: () => "blob:unused", revokeObjectURL() {} },
    encodeURIComponent,
    fetch: async () => ({
      ok: true,
      status: 200,
      headers: { get: () => "application/json" },
      blob: async () => ({ size: 0 }),
    }),
    selectedDialogueCue: () => ({ id: "line-1", audio_file: "dialogue/line.wav" }),
    dialogueProjectUrl: (suffix) => "/dialogue" + suffix,
    dialogueSay: (message, error = false) => {
      context.previewStatus = message;
      context.previewError = error;
    },
    dialogueVersion: 1,
    dialoguePreviewRequest: 0,
    dialoguePreviewObjectUrl: null,
    $: () => audio,
  });
  vm.runInContext(extractFunction(script, "previewDialogueCue"), context);
  await context.previewDialogueCue();
  assert.equal(context.previewError, true);
  assert.equal(audio.hidden, true);
  assert.equal(audio.src, "");
  assert.match(context.previewStatus, /audio content type/);
});

function makeTimelineFrameHarness() {
  const elements = new Map();
  const stage = {
    imageSrc: null,
    imageAlt: null,
    replaceChildren(image) {
      this.imageSrc = image.src;
      this.imageAlt = image.alt;
    },
  };
  const pending = [];
  const context = vm.createContext({
    Blob: class FakeBlob {
      constructor(parts) { this.value = parts.join(""); }
    },
    URL: {
      createObjectURL: (blob) => "blob:" + blob.value,
      revokeObjectURL: () => {},
    },
    document: { createElement: () => ({ alt: "", src: "" }) },
    timelineFrameRequest: 0,
    timelineBusy: false,
    lastTimelineSampleTime: -1,
    studioCameraState: null,
    studioCameraSceneId: null,
    scenePreviewUrl: null,
    timelinePayload: () => ({ id: "timeline" }),
    readScene: () => ({ id: "scene" }),
    call: (_url, options) => {
      const request = JSON.parse(options.body);
      const response = deferred();
      pending.push({ request, response });
      return response.promise;
    },
    drawCameraOverview: () => {},
    $: (id) => {
      if (id === "sceneStage") return stage;
      if (!elements.has(id)) elements.set(id, { value: "", textContent: "" });
      return elements.get(id);
    },
  });
  vm.runInContext(extractFunction(script, "renderTimelineFrame"), context);
  return { context, pending, stage };
}

test("latest timeline frame wins when render requests resolve out of order", async () => {
  const harness = makeTimelineFrameHarness();
  const first = harness.context.renderTimelineFrame(0.25);
  const second = harness.context.renderTimelineFrame(1.5);
  assert.equal(harness.pending.length, 2);
  harness.pending[1].response.resolve({ svg: "latest frame", camera_state: { x: 10 } });
  await second;
  assert.equal(harness.stage.imageSrc, "blob:latest frame");
  harness.pending[0].response.resolve({ svg: "stale frame", camera_state: { x: 2 } });
  await first;
  assert.equal(harness.stage.imageSrc, "blob:latest frame");
  assert.equal(harness.context.lastTimelineSampleTime, 1.5);
  assert.equal(harness.context.timelineBusy, false);
});


test("story playback primes every scheduled audio clip during the Play gesture", () => {
  const { context } = makeHarness([
    "storyPlaybackMedia",
    "storyPlaybackPlayer",
    "primeStoryPlaybackAudio",
    "startStoryPlayback",
  ]);
  context.storyTimelineData = {
    duration_seconds: 20,
    tracks: {
      dialogue: [
        {
          id: "later-line",
          audio_file: "later.wav",
          start_seconds: 8,
          end_seconds: 11,
        },
      ],
      production_audio: [
        {
          id: "later-music",
          file: "music.wav",
          start_seconds: 12,
          end_seconds: 18,
          volume: 0.5,
        },
      ],
    },
  };
  context.storyPlaybackTimer = null;
  context.storyPlaybackSetPosition = () => {};
  context.storyPlaybackTick = () => {};
  context.performance.now = () => 1000;
  context.setInterval = () => 17;

  context.startStoryPlayback();

  assert.equal(context.storyPlaybackAudioPlayers.size, 2);
  for (const player of context.storyPlaybackAudioPlayers.values()) {
    assert.equal(player.playCalls, 1, "each future clip must be primed from the click handler");
    assert.deepEqual(player.playMutedStates, [true], "priming must be silent");
    assert.equal(player.paused, true, "priming must not start future audio early");
    assert.equal(player.muted, false, "normal playback must restore its audible state");
    assert.equal(player.dataset.playPrimed, "1");
  }
});


test("dialogue preview starts playback synchronously inside the preview click handler", () => {
  const audio = {
    hidden: true,
    src: "",
    paused: true,
    playCalls: 0,
    pauseCalls: 0,
    pause() { this.pauseCalls += 1; this.paused = true; },
    play() {
      this.playCalls += 1;
      this.paused = false;
      return Promise.resolve();
    },
  };
  const messages = [];
  const context = vm.createContext({
    URL: { revokeObjectURL() {} },
    dialoguePreviewRequest: 0,
    dialoguePreviewObjectUrl: null,
    dialogueVersion: 3,
    selectedDialogueCue: () => ({ id: "fox line/1", audio_file: "dialogue/fox.wav" }),
    dialogueSay: (message) => messages.push(message),
    dialogueProjectUrl: (suffix) => "/api/v1/projects/fox/dialogue" + suffix,
    encodeURIComponent,
    $: (id) => {
      assert.equal(id, "dialogueAudio");
      return audio;
    },
  });
  vm.runInContext(extractFunction(script, "previewDialogueCue"), context);

  context.previewDialogueCue();

  assert.equal(audio.playCalls, 1, "play() must be called before returning to the event loop");
  assert.equal(audio.src, "/api/v1/projects/fox/dialogue/cues/fox%20line%2F1/audio?v=3");
  assert.equal(audio.hidden, false);
  assert.equal(audio.paused, false);
  assert.match(messages[0], /Starting saved audio preview/);
});
