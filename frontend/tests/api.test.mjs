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
