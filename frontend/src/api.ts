import type {
  AutoComposeSceneCompositionsRequest,
  AutoComposeSceneCompositionsResult,
  CharacterDefinition,
  CharacterLibraryList,
  ImageAssetList,
  StoredCharacter,
  PropDefinition,
  PropLibraryList,
  StoredProp,
  SceneTemplateDefinition,
  SceneTemplateLibraryList,
  StoredSceneTemplate,
  CameraViewport,
  DirectorProject,
  DirectorSceneSummary,
  DirectorStoryDraft,
  SceneCharacterComposition,
  ProjectList,
  ProjectListOptions,
  SceneCompositionDocument,
  SceneCompositionSnapshot,
  SceneCompositionUpdate,
  ScenePreviewResult,
} from "./types";

export class StoryRigApiError extends Error {
  readonly status: number;
  readonly detail: unknown;

  constructor(status: number, detail: unknown) {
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

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isStoredCharacter(value: unknown): value is StoredCharacter {
  return (
    isRecord(value) &&
    isRecord(value.definition) &&
    typeof value.definition.id === "string" &&
    typeof value.definition.name === "string" &&
    typeof value.version === "number" &&
    typeof value.updated_at === "string"
  );
}

function isStoredProp(value: unknown): value is StoredProp {
  return (
    isRecord(value) &&
    isRecord(value.definition) &&
    typeof value.definition.id === "string" &&
    typeof value.definition.name === "string" &&
    typeof value.version === "number" &&
    typeof value.updated_at === "string"
  );
}

function isStoredSceneTemplate(value: unknown): value is StoredSceneTemplate {
  return (
    isRecord(value) &&
    isRecord(value.definition) &&
    typeof value.definition.id === "string" &&
    typeof value.definition.name === "string" &&
    typeof value.version === "number" &&
    typeof value.updated_at === "string"
  );
}



/** Small, dependency-free client for the existing versioned StoryRig API. */
export class StoryRigApi {
  private readonly baseUrl: string;
  private readonly fetchImpl: typeof fetch;

  constructor(baseUrl = "/api/v1", fetchImpl: typeof fetch = fetch) {
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.fetchImpl = fetchImpl;
  }

  async listAssets(query = ""): Promise<ImageAssetList> {
    const params = new URLSearchParams();
    if (query.trim()) params.set("q", query.trim());
    const serialized = params.toString();
    const suffix = serialized ? `?${serialized}` : "";
    const payload = await this.request<unknown>(`/assets${suffix}`);
    if (!isRecord(payload) || typeof payload.count !== "number" ||
        !Array.isArray(payload.assets) || !payload.assets.every((item) =>
          isRecord(item) && typeof item.id === "string" &&
          typeof item.name === "string" && typeof item.width === "number" &&
          typeof item.height === "number" && Array.isArray(item.tags) &&
          isRecord(item.license) && typeof item.license.license_name === "string"
        )) {
      throw new TypeError("Unexpected image-asset library response.");
    }
    return payload as unknown as ImageAssetList;
  }

  async listLibraryCharacters(query = ""): Promise<CharacterLibraryList> {
    const params = new URLSearchParams();
    if (query.trim()) params.set("q", query.trim());
    const serialized = params.toString();
    const suffix = serialized ? `?${serialized}` : "";
    const payload = await this.request<unknown>(`/library/characters${suffix}`);
    if (
      !isRecord(payload) ||
      typeof payload.count !== "number" ||
      !Array.isArray(payload.characters) ||
      !payload.characters.every(isStoredCharacter)
    ) {
      throw new TypeError("Unexpected character-library response.");
    }
    return payload as unknown as CharacterLibraryList;
  }

  async createLibraryCharacter(definition: CharacterDefinition): Promise<StoredCharacter> {
    const payload = await this.request<unknown>("/library/characters", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(definition),
    });
    if (!isStoredCharacter(payload)) {
      throw new TypeError("Unexpected saved-character response.");
    }
    return payload;
  }

  async updateLibraryCharacter(
    characterId: string,
    definition: CharacterDefinition,
    expectedVersion: number,
  ): Promise<StoredCharacter> {
    const payload = await this.request<unknown>(
      `/library/characters/${encodeURIComponent(characterId)}`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          character: definition,
          expected_version: expectedVersion,
        }),
      },
    );
    if (!isStoredCharacter(payload)) {
      throw new TypeError("Unexpected updated-character response.");
    }
    return payload;
  }

  async listLibraryProps(query = ""): Promise<PropLibraryList> {
    const params = new URLSearchParams();
    if (query.trim()) params.set("q", query.trim());
    const serialized = params.toString();
    const suffix = serialized ? `?${serialized}` : "";
    const payload = await this.request<unknown>(`/library/props${suffix}`);
    if (
      !isRecord(payload) ||
      typeof payload.count !== "number" ||
      !Array.isArray(payload.props) ||
      !payload.props.every(isStoredProp)
    ) {
      throw new TypeError("Unexpected prop-library response.");
    }
    return payload as unknown as PropLibraryList;
  }

  async createLibraryProp(definition: PropDefinition): Promise<StoredProp> {
    const payload = await this.request<unknown>("/library/props", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(definition),
    });
    if (!isStoredProp(payload)) {
      throw new TypeError("Unexpected saved-prop response.");
    }
    return payload;
  }

  async updateLibraryProp(
    propId: string,
    definition: PropDefinition,
    expectedVersion: number,
  ): Promise<StoredProp> {
    const payload = await this.request<unknown>(
      `/library/props/${encodeURIComponent(propId)}`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prop: definition, expected_version: expectedVersion }),
      },
    );
    if (!isStoredProp(payload)) {
      throw new TypeError("Unexpected updated-prop response.");
    }
    return payload;
  }

  async deleteLibraryProp(propId: string, expectedVersion: number): Promise<void> {
    await this.request<void>(`/library/props/${encodeURIComponent(propId)}`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expected_version: expectedVersion }),
    });
  }

  async listSceneTemplates(query = ""): Promise<SceneTemplateLibraryList> {
    const params = new URLSearchParams();
    if (query.trim()) params.set("q", query.trim());
    const serialized = params.toString();
    const suffix = serialized ? `?${serialized}` : "";
    const payload = await this.request<unknown>(`/library/scene-templates${suffix}`);
    if (
      !isRecord(payload) ||
      typeof payload.count !== "number" ||
      !Array.isArray(payload.templates) ||
      !payload.templates.every(isStoredSceneTemplate)
    ) {
      throw new TypeError("Unexpected scene-template library response.");
    }
    return payload as unknown as SceneTemplateLibraryList;
  }

  async createSceneTemplate(
    definition: SceneTemplateDefinition,
  ): Promise<StoredSceneTemplate> {
    const payload = await this.request<unknown>("/library/scene-templates", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(definition),
    });
    if (!isStoredSceneTemplate(payload)) {
      throw new TypeError("Unexpected saved scene-template response.");
    }
    return payload;
  }

  async updateSceneTemplate(
    templateId: string,
    definition: SceneTemplateDefinition,
    expectedVersion: number,
  ): Promise<StoredSceneTemplate> {
    const payload = await this.request<unknown>(
      `/library/scene-templates/${encodeURIComponent(templateId)}`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ template: definition, expected_version: expectedVersion }),
      },
    );
    if (!isStoredSceneTemplate(payload)) {
      throw new TypeError("Unexpected updated scene-template response.");
    }
    return payload;
  }

  async deleteSceneTemplate(templateId: string, expectedVersion: number): Promise<void> {
    await this.request<void>(
      `/library/scene-templates/${encodeURIComponent(templateId)}`,
      {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ expected_version: expectedVersion }),
      },
    );
  }

  async applySceneTemplate(
    storyId: string,
    request: {
      template_id: string;
      expected_template_version: number;
      scene_id: string;
      expected_version: number;
      expected_project_version: number;
      updated_by: string;
    },
  ): Promise<{ version: number; preserved_character_count: number }> {
    const payload = await this.request<unknown>(
      `/director/projects/${encodeURIComponent(storyId)}/scenes/apply-template`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      },
    );
    if (
      !isRecord(payload) ||
      typeof payload.version !== "number" ||
      typeof payload.preserved_character_count !== "number"
    ) {
      throw new TypeError("Unexpected scene-template application response.");
    }
    return payload as { version: number; preserved_character_count: number };
  }

  async listProjects(options: ProjectListOptions = {}): Promise<ProjectList> {
    const query = new URLSearchParams();
    if (options.limit !== undefined) query.set("limit", String(options.limit));
    if (options.offset !== undefined) query.set("offset", String(options.offset));
    if (options.status) query.set("status", options.status);
    if (options.query) query.set("q", options.query);
    const serializedQuery = query.toString();
    const suffix = serializedQuery ? `?${serializedQuery}` : "";
    const payload = await this.request<unknown>(`/director/projects${suffix}`);
    if (!isRecord(payload) || !Array.isArray(payload.projects)) {
      throw new TypeError("Unexpected StoryRig project-list response.");
    }
    return payload as unknown as ProjectList;
  }

  async getProject(storyId: string): Promise<DirectorProject> {
    const payload = await this.request<unknown>(
      `/director/projects/${encodeURIComponent(storyId)}`,
    );
    if (!isRecord(payload) || !isRecord(payload.project)) {
      throw new TypeError("Unexpected StoryRig project response.");
    }
    return payload.project as unknown as DirectorProject;
  }

  async getSceneCompositions(storyId: string): Promise<SceneCompositionSnapshot> {
    const payload = await this.request<unknown>(
      `/director/projects/${encodeURIComponent(storyId)}/scenes`,
    );
    if (
      !isRecord(payload) ||
      typeof payload.version !== "number" ||
      !isRecord(payload.scene_requests)
    ) {
      throw new TypeError("Unexpected StoryRig scene-composition response.");
    }
    return payload as unknown as SceneCompositionSnapshot;
  }

  async previewScene(scene: SceneCompositionDocument): Promise<ScenePreviewResult> {
    const payload = await this.request<unknown>("/scenes/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scene),
    });
    if (
      !isRecord(payload) ||
      typeof payload.scene_id !== "string" ||
      typeof payload.svg !== "string" ||
      !isRecord(payload.camera_viewport) ||
      typeof payload.camera_viewport.x !== "number" ||
      typeof payload.camera_viewport.y !== "number" ||
      typeof payload.camera_viewport.width !== "number" ||
      typeof payload.camera_viewport.height !== "number" ||
      typeof payload.camera_viewport.zoom !== "number" ||
      payload.camera_viewport.width <= 0 ||
      payload.camera_viewport.height <= 0
    ) {
      throw new TypeError("Unexpected StoryRig scene-preview response.");
    }
    return payload as unknown as ScenePreviewResult;
  }

  async getSceneStarter(): Promise<SceneCompositionDocument> {
    const payload = await this.request<unknown>("/studio/scenes/starter");
    if (!isRecord(payload) || !isRecord(payload.scene)) {
      throw new TypeError("Unexpected StoryRig scene-starter response.");
    }
    const scene = payload.scene;
    if (
      typeof scene.id !== "string" ||
      typeof scene.title !== "string" ||
      typeof scene.width !== "number" ||
      typeof scene.height !== "number"
    ) {
      throw new TypeError("Unexpected StoryRig scene-starter document.");
    }
    return scene as unknown as SceneCompositionDocument;
  }

  async autoComposeSceneCompositions(
    storyId: string,
    request: AutoComposeSceneCompositionsRequest,
  ): Promise<AutoComposeSceneCompositionsResult> {
    const payload = await this.request<unknown>(
      `/director/projects/${encodeURIComponent(storyId)}/scenes/auto-compose`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      },
    );
    if (
      !isRecord(payload) ||
      typeof payload.version !== "number" ||
      !isRecord(payload.scene_requests) ||
      !Array.isArray(payload.generated_scene_ids) ||
      !Array.isArray(payload.preserved_scene_ids) ||
      typeof payload.complete !== "boolean"
    ) {
      throw new TypeError("Unexpected StoryRig auto-compose response.");
    }
    return payload as unknown as AutoComposeSceneCompositionsResult;
  }

  saveSceneCompositions(
    storyId: string,
    update: SceneCompositionUpdate,
  ): Promise<SceneCompositionSnapshot> {
    return this.request<SceneCompositionSnapshot>(
      `/director/projects/${encodeURIComponent(storyId)}/scenes`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(update),
      },
    );
  }

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const response = await this.fetchImpl(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        Accept: "application/json",
        ...init.headers,
      },
    });
    if (!response.ok) {
      let detail: unknown;
      try {
        const body: unknown = await response.json();
        detail = isRecord(body) && "detail" in body ? body.detail : body;
      } catch {
        detail = response.statusText;
      }
      throw new StoryRigApiError(response.status, detail);
    }
    if (response.status === 204) return undefined as T;
    return (await response.json()) as T;
  }
}

export type {
  AutoComposeSceneCompositionsRequest,
  AutoComposeSceneCompositionsResult,
  CharacterDefinition,
  CharacterLibraryList,
  ImageAssetList,
  ImageAssetRecord,
  StoredCharacter,
  PropDefinition,
  PropLibraryList,
  StoredProp,
  SceneTemplateDefinition,
  SceneTemplateLibraryList,
  StoredSceneTemplate,
  CameraViewport,
  DirectorProject,
  DirectorSceneSummary,
  DirectorStoryDraft,
  SceneCharacterComposition,
  ProjectList,
  ProjectListOptions,
  SceneCompositionDocument,
  SceneCompositionSnapshot,
  SceneCompositionUpdate,
  ScenePreviewResult,
} from "./types";
