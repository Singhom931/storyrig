export class StoryRigApiError extends Error {
  constructor(status, detail) {
    const message =
      typeof detail === "string"
        ? detail
        : detail === undefined
          ? `StoryRig API request failed (${status})`
          : JSON.stringify(detail);
    super(message);
    this.name = "StoryRigApiError";
    this.status = status;
    this.detail = detail;
  }
}

function isRecord(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export class StoryRigApi {
  constructor(baseUrl = "/api/v1", fetchImpl = fetch) {
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.fetchImpl = fetchImpl;
  }

  async listProjects(options = {}) {
    const query = new URLSearchParams();
    if (options.limit !== undefined) query.set("limit", String(options.limit));
    if (options.offset !== undefined) query.set("offset", String(options.offset));
    if (options.status) query.set("status", options.status);
    if (options.query) query.set("q", options.query);
    const serializedQuery = query.toString();
    const suffix = serializedQuery ? `?${serializedQuery}` : "";
    const payload = await this.request(`/director/projects${suffix}`);
    if (!isRecord(payload) || !Array.isArray(payload.projects)) {
      throw new TypeError("Unexpected StoryRig project-list response.");
    }
    return payload;
  }

  async getProject(storyId) {
    const payload = await this.request(
      `/director/projects/${encodeURIComponent(storyId)}`,
    );
    if (!isRecord(payload) || !isRecord(payload.project)) {
      throw new TypeError("Unexpected StoryRig project response.");
    }
    return payload.project;
  }

  async getSceneCompositions(storyId) {
    const payload = await this.request(
      `/director/projects/${encodeURIComponent(storyId)}/scenes`,
    );
    if (!isRecord(payload)) {
      throw new TypeError("Unexpected StoryRig scene-composition response.");
    }
    return payload;
  }

  saveSceneCompositions(storyId, update) {
    return this.request(
      `/director/projects/${encodeURIComponent(storyId)}/scenes`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(update),
      },
    );
  }

  async request(path, init = {}) {
    const response = await this.fetchImpl(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        Accept: "application/json",
        ...init.headers,
      },
    });
    if (!response.ok) {
      let detail;
      try {
        const body = await response.json();
        detail = isRecord(body) && "detail" in body ? body.detail : body;
      } catch {
        detail = response.statusText;
      }
      throw new StoryRigApiError(response.status, detail);
    }
    if (response.status === 204) return undefined;
    return await response.json();
  }
}
