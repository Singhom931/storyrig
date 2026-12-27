import assert from "node:assert/strict";
import test from "node:test";
import { StoryRigApi, StoryRigApiError } from "../dist/api.js";

function response(payload, status = 200, statusText = "OK") {
  return {
    ok: status >= 200 && status < 300,
    status,
    statusText,
    json: async () => payload,
  };
}

test("lists projects using the public director query contract", async () => {
  let requested;
  const api = new StoryRigApi("/api/v1/", async (url, init) => {
    requested = { url, init };
    return response({ count: 1, limit: 10, offset: 0, projects: [] });
  });
  const result = await api.listProjects({
    limit: 10,
    offset: 0,
    status: "pending_approval",
    query: "lantern quest",
  });
  assert.equal(result.count, 1);
  assert.equal(
    requested.url,
    "/api/v1/director/projects?limit=10&offset=0&status=pending_approval&q=lantern+quest",
  );
  assert.equal(requested.init.method, undefined);
});

test("lists reusable character designs with an encoded search query", async () => {
  let requestedUrl;
  const saved = {
    definition: { id: "design-mara", name: "Mara" },
    version: 2,
    updated_at: "2026-12-27T12:00:00+00:00",
  };
  const api = new StoryRigApi("/api/v1", async (url) => {
    requestedUrl = url;
    return response({ count: 1, characters: [saved] });
  });
  const result = await api.listLibraryCharacters("Mara Singh");
  assert.equal(requestedUrl, "/api/v1/library/characters?q=Mara+Singh");
  assert.deepEqual(result.characters, [saved]);
});

test("saves a reusable character design through the library API", async () => {
  let request;
  const definition = { id: "design-mara", name: "Mara", hair_style: "long" };
  const saved = { definition, version: 1, updated_at: "2026-12-27T12:00:00+00:00" };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = { url, init };
    return response(saved, 201, "Created");
  });
  assert.deepEqual(await api.createLibraryCharacter(definition), saved);
  assert.equal(request.url, "/api/v1/library/characters");
  assert.equal(request.init.method, "POST");
  assert.deepEqual(JSON.parse(request.init.body), definition);
});

test("updates reusable character designs with optimistic version checks", async () => {
  let request;
  const definition = { id: "design-mara", name: "Mara", hair_style: "long" };
  const saved = {
    definition,
    version: 3,
    updated_at: "2026-12-27T12:30:00+00:00",
  };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = { url, init };
    return response(saved);
  });
  assert.deepEqual(
    await api.updateLibraryCharacter("design/mara", definition, 2),
    saved,
  );
  assert.equal(request.url, "/api/v1/library/characters/design%2Fmara");
  assert.equal(request.init.method, "PUT");
  assert.deepEqual(JSON.parse(request.init.body), {
    character: definition,
    expected_version: 2,
  });
});

test("lists and creates reusable props through the typed library client", async () => {
  const definition = {
    id: "lantern", name: "Lantern", width: 20, height: 40,
    color: "#A87942", material: "metal", asset_id: "lantern_asset",
    sprite: { region: { source_width: 128, source_height: 64, x: 0, y: 0, width: 32, height: 48 } }
  };
  const saved = {
    definition, version: 1, updated_at: "2026-12-27T12:00:00+00:00",
  };
  const requests = [];
  const api = new StoryRigApi("/api/v1", async (url, init = {}) => {
    requests.push({url, init});
    return url.includes("?")
      ? response({count: 1, props: [saved]})
      : response(saved, 201, "Created");
  });
  assert.deepEqual((await api.listLibraryProps("Lantern")).props, [saved]);
  assert.deepEqual(await api.createLibraryProp(definition), saved);
  assert.equal(requests[0].url, "/api/v1/library/props?q=Lantern");
  assert.equal(requests[1].init.method, "POST");
  assert.deepEqual(JSON.parse(requests[1].init.body), definition);
});

test("updates and deletes reusable props with expected versions", async () => {
  let updateRequest;
  let deleteRequest;
  const definition = {
    id: "lantern", name: "Lantern", width: 22, height: 40,
    color: "#A87942", material: "metal",
  };
  const saved = {
    definition, version: 2, updated_at: "2026-12-27T12:01:00+00:00",
  };
  const api = new StoryRigApi("/api/v1", async (url, init = {}) => {
    if (init.method === "PUT") {
      updateRequest = {url, init};
      return response(saved);
    }
    if (init.method === "DELETE") {
      deleteRequest = {url, init};
      return new Response(null, {status: 204});
    }
    throw new Error("Unexpected request");
  });
  assert.deepEqual(
    await api.updateLibraryProp("prop/lantern", definition, 1),
    saved,
  );
  await api.deleteLibraryProp("prop/lantern", 2);
  assert.equal(updateRequest.url, "/api/v1/library/props/prop%2Flantern");
  assert.deepEqual(JSON.parse(updateRequest.init.body), {
    prop: definition, expected_version: 1,
  });
  assert.equal(deleteRequest.init.method, "DELETE");
  assert.deepEqual(JSON.parse(deleteRequest.init.body), {expected_version: 2});
});

test("lists and creates reusable scene templates", async () => {
  const definition = {
    id: "market", name: "Market", description: "Outdoor set",
    scene: {
      id: "market_scene", title: "Market", width: 1280, height: 720,
      background_color: "#DCE8F2", ground_color: "#53616D",
      camera_zoom: 0.88, camera_mode: "auto",
      environment_layers: [], loose_props: [], characters: [],
    },
  };
  const saved = {
    definition, version: 1, updated_at: "2026-12-27T13:00:00+00:00",
  };
  const requests = [];
  const api = new StoryRigApi("/api/v1", async (url, init = {}) => {
    requests.push({url, init});
    return url.includes("?")
      ? response({count: 1, templates: [saved]})
      : response(saved, 201, "Created");
  });
  assert.deepEqual((await api.listSceneTemplates("Outdoor")).templates, [saved]);
  assert.deepEqual(await api.createSceneTemplate(definition), saved);
  assert.equal(requests[0].url, "/api/v1/library/scene-templates?q=Outdoor");
  assert.equal(requests[1].init.method, "POST");
  assert.deepEqual(JSON.parse(requests[1].init.body), definition);
});

test("updates and deletes scene templates with expected versions", async () => {
  let updateRequest;
  let deleteRequest;
  const definition = {
    id: "market", name: "Market", description: "Revised",
    scene: {
      id: "market_scene", title: "Market", width: 1600, height: 900,
      background_color: "#E8F0D8", ground_color: "#53616D",
      camera_zoom: 0.88, camera_mode: "auto",
      environment_layers: [], loose_props: [], characters: [],
    },
  };
  const saved = {
    definition, version: 2, updated_at: "2026-12-27T13:01:00+00:00",
  };
  const api = new StoryRigApi("/api/v1", async (url, init = {}) => {
    if (init.method === "PUT") {
      updateRequest = {url, init};
      return response(saved);
    }
    if (init.method === "DELETE") {
      deleteRequest = {url, init};
      return new Response(null, {status: 204});
    }
    throw new Error("Unexpected request");
  });
  assert.deepEqual(await api.updateSceneTemplate("scene/market", definition, 1), saved);
  await api.deleteSceneTemplate("scene/market", 2);
  assert.equal(updateRequest.url, "/api/v1/library/scene-templates/scene%2Fmarket");
  assert.deepEqual(JSON.parse(updateRequest.init.body), {
    template: definition, expected_version: 1,
  });
  assert.equal(deleteRequest.init.method, "DELETE");
  assert.deepEqual(JSON.parse(deleteRequest.init.body), {expected_version: 2});
});

test("previews a validated scene template payload", async () => {
  let request;
  const scene = {
    id: "market_scene", title: "Market", width: 1280, height: 720,
    background_color: "#DCE8F2", ground_color: "#53616D",
    camera_zoom: 0.88, camera_mode: "auto",
    environment_layers: [], loose_props: [], characters: [],
  };
  const preview = {
    scene_id: "market_scene",
    svg: "<svg xmlns=\"http://www.w3.org/2000/svg\"></svg>",
    camera_viewport: {x: 0, y: 0, width: 1280, height: 720},
  };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = {url, init};
    return response(preview);
  });
  assert.deepEqual(await api.previewScene(scene), preview);
  assert.equal(request.url, "/api/v1/scenes/preview");
  assert.equal(request.init.method, "POST");
  assert.deepEqual(JSON.parse(request.init.body), scene);
});

test("renders validated scene previews through the scene preview endpoint", async () => {
  let request;
  const scene = {
    id: "market_scene", title: "Market", width: 1280, height: 720,
    background_color: "#DCE8F2", ground_color: "#53616D",
    camera_zoom: 0.88, camera_mode: "auto",
    environment_layers: [], loose_props: [], characters: [],
  };
  const preview = {
    scene_id: "market_scene",
    svg: "<svg xmlns=\"http://www.w3.org/2000/svg\"></svg>",
    camera_viewport: {x: 0, y: 0, width: 1280, height: 720},
  };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = {url, init};
    return response(preview);
  });
  assert.deepEqual(await api.previewScene(scene), preview);
  assert.equal(request.url, "/api/v1/scenes/preview");
  assert.equal(request.init.method, "POST");
  assert.deepEqual(JSON.parse(request.init.body), scene);
});

test("encodes project IDs and unwraps project responses", async () => {
  let requestedUrl;
  const project = { story_id: "story/one", status: "pending_approval", version: 2 };
  const api = new StoryRigApi("/api/v1", async (url) => {
    requestedUrl = url;
    return response({ project });
  });
  assert.deepEqual(await api.getProject("story/one"), project);
  assert.equal(requestedUrl, "/api/v1/director/projects/story%2Fone");
});

test("saves scene compositions with optimistic version metadata", async () => {
  let request;
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = { url, init };
    return response({ version: 4, scene_requests: { intro: { id: "intro" } } });
  });
  const update = {
    scene_requests: { intro: { id: "intro" } },
    expected_version: 3,
    updated_by: "typescript-studio",
  };
  const result = await api.saveSceneCompositions("demo", update);
  assert.equal(result.version, 4);
  assert.equal(request.url, "/api/v1/director/projects/demo/scenes");
  assert.equal(request.init.method, "PUT");
  assert.equal(request.init.headers["Content-Type"], "application/json");
  assert.deepEqual(JSON.parse(request.init.body), update);
});

test("converts FastAPI error details into a typed error", async () => {
  const api = new StoryRigApi("/api/v1", async () =>
    response({ detail: "Stale scene version." }, 409, "Conflict"),
  );
  await assert.rejects(
    () => api.getSceneCompositions("demo"),
    (error) =>
      error instanceof StoryRigApiError &&
      error.status === 409 &&
      error.message === "Stale scene version.",
  );
});

test("rejects malformed successful payloads instead of silently accepting them", async () => {
  const api = new StoryRigApi("/api/v1", async () => response({ projects: "not-an-array" }));
  await assert.rejects(() => api.listProjects(), TypeError);
});

test("loads and validates the shared scene starter", async () => {
  let requestedUrl;
  const scene = { id: "studio_scene", title: "Starter", width: 1280, height: 720, characters: [] };
  const api = new StoryRigApi("/api/v1", async (url) => {
    requestedUrl = url;
    return response({ scene });
  });
  assert.deepEqual(await api.getSceneStarter(), scene);
  assert.equal(requestedUrl, "/api/v1/studio/scenes/starter");
});

test("auto-composes missing scenes with optimistic version metadata", async () => {
  let request;
  const resultPayload = {
    version: 5,
    scene_requests: { intro: { id: "intro", title: "Intro", width: 1280, height: 720 } },
    generated_scene_ids: ["intro"],
    preserved_scene_ids: ["ending"],
    complete: true,
  };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = { url, init };
    return response(resultPayload);
  });
  const update = { expected_version: 4, updated_by: "typescript-studio", overwrite_existing: false };
  assert.deepEqual(await api.autoComposeSceneCompositions("story/one", update), resultPayload);
  assert.equal(request.url, "/api/v1/director/projects/story%2Fone/scenes/auto-compose");
  assert.equal(request.init.method, "POST");
  assert.equal(request.init.headers["Content-Type"], "application/json");
  assert.deepEqual(JSON.parse(request.init.body), update);
});

test("rejects malformed auto-compose responses", async () => {
  const api = new StoryRigApi("/api/v1", async () =>
    response({ version: 1, scene_requests: {}, generated_scene_ids: [] }),
  );
  await assert.rejects(
    () => api.autoComposeSceneCompositions("demo", { expected_version: 0, updated_by: "test" }),
    TypeError,
  );
});

test("renders a typed scene preview through the scene preview endpoint", async () => {
  let request;
  const scene = { id: "intro", title: "Intro", width: 1280, height: 720, characters: [] };
  const preview = {
    scene_id: "intro",
    svg: '<svg xmlns="http://www.w3.org/2000/svg" />',
    camera_viewport: { x: 0, y: 0, width: 1280, height: 720, zoom: 1 },
  };
  const api = new StoryRigApi("/api/v1", async (url, init) => {
    request = { url, init };
    return response(preview);
  });
  assert.deepEqual(await api.previewScene(scene), preview);
  assert.equal(request.url, "/api/v1/scenes/preview");
  assert.equal(request.init.method, "POST");
  assert.equal(request.init.headers["Content-Type"], "application/json");
  assert.deepEqual(JSON.parse(request.init.body), scene);
});

test("rejects malformed scene preview responses", async () => {
  const api = new StoryRigApi("/api/v1", async () =>
    response({ scene_id: "intro", svg: 42, camera_viewport: {} }),
  );
  await assert.rejects(
    () => api.previewScene({ id: "intro", title: "Intro", width: 1280, height: 720 }),
    TypeError,
  );
});
