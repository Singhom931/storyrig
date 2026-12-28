import { StoryRigApi } from "./api.js";
import type {
  DirectorProject,
  ProjectListOptions,
  SceneCompositionDocument,
} from "./types.js";

function required<T extends Element>(root: ParentNode, selector: string): T {
  const element = root.querySelector<T>(selector);
  if (!element) throw new Error(`Project browser is missing ${selector}.`);
  return element;
}

function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

/** Read-only browser controller backed by the shared typed StoryRig API. */
export class ProjectBrowser {
  private readonly api: StoryRigApi;
  private readonly root: HTMLElement;
  private readonly projects: HTMLElement;
  private readonly status: HTMLElement;
  private readonly pager: HTMLElement;
  private readonly pageLabel: HTMLElement;
  private readonly queryInput: HTMLInputElement;
  private readonly statusSelect: HTMLSelectElement;
  private readonly detail: HTMLElement;
  private readonly sceneInspector: HTMLElement;
  private readonly sceneStatus: HTMLElement;
  private readonly sceneList: HTMLElement;
  private offset = 0;
  private total = 0;
  private listSequence = 0;
  private detailSequence = 0;
  private sceneSequence = 0;
  private readonly scenePreviewUrls = new Set<string>();
  private readonly previewSequences = new Map<string, number>();
  private readonly pageSize = 12;

  constructor(root: HTMLElement, api = new StoryRigApi()) {
    this.root = root;
    this.api = api;
    this.projects = required(root, "#projects");
    this.status = required(root, "#status");
    this.pager = required(root, "#pager");
    this.pageLabel = required(root, "#page-label");
    this.queryInput = required(root, "#query");
    this.statusSelect = required(root, "#project-status");
    this.detail = required(root, "#detail");
    this.sceneInspector = required(root, "#scene-inspector");
    this.sceneStatus = required(root, "#scene-status");
    this.sceneList = required(root, "#scene-list");
  }

  mount(): void {
    required<HTMLFormElement>(this.root, "#filters").addEventListener("submit", (event) => {
      event.preventDefault();
      this.offset = 0;
      this.detailSequence += 1;
      this.closeSceneInspector();
      this.detail.hidden = true;
      void this.loadProjects();
    });
    required<HTMLButtonElement>(this.root, "#previous").addEventListener("click", () => {
      this.offset = Math.max(0, this.offset - this.pageSize);
      void this.loadProjects();
    });
    required<HTMLButtonElement>(this.root, "#next").addEventListener("click", () => {
      if (this.offset + this.pageSize < this.total) {
        this.offset += this.pageSize;
        void this.loadProjects();
      }
    });
    required<HTMLButtonElement>(this.root, "#close-detail").addEventListener("click", () => {
      this.detailSequence += 1;
      this.closeSceneInspector();
      this.detail.hidden = true;
    });
    void this.loadProjects();
  }

  private clearScenePreviewUrls(): void {
    for (const url of this.scenePreviewUrls) URL.revokeObjectURL(url);
    this.scenePreviewUrls.clear();
    this.previewSequences.clear();
  }

  private closeSceneInspector(): void {
    this.sceneSequence += 1;
    this.clearScenePreviewUrls();
    this.sceneInspector.hidden = true;
    this.sceneList.replaceChildren();
    this.sceneStatus.textContent = "";
  }

  private renderProject(project: DirectorProject): HTMLElement {
    const card = document.createElement("article");
    card.className = "project";
    const title = document.createElement("h2");
    title.textContent = project.story_id || "Untitled project";
    const metadata = document.createElement("div");
    metadata.className = "meta";
    const status = document.createElement("span");
    status.className = "pill";
    status.textContent = project.status || "unknown status";
    const version = document.createElement("span");
    version.textContent = `Version ${project.version ?? "—"}`;
    metadata.append(status, version);
    if (project.updated_at) {
      const updated = document.createElement("span");
      updated.textContent = `Updated ${new Date(project.updated_at).toLocaleString()}`;
      metadata.append(updated);
    }
    const actions = document.createElement("div");
    actions.className = "actions";
    const open = document.createElement("button");
    open.type = "button";
    open.textContent = "Inspect project";
    open.addEventListener("click", () => void this.inspectProject(project.story_id));
    const scenes = document.createElement("button");
    scenes.type = "button";
    scenes.textContent = "Inspect scenes";
    scenes.addEventListener("click", () => void this.inspectScenes(project.story_id));
    actions.append(open, scenes);
    card.append(title, metadata, actions);
    return card;
  }

  private async loadProjects(): Promise<void> {
    const sequence = ++this.listSequence;
    this.status.textContent = "Loading projects…";
    this.projects.replaceChildren();
    this.pager.hidden = true;
    const options: ProjectListOptions = {
      limit: this.pageSize,
      offset: this.offset,
    };
    const selectedStatus = this.statusSelect.value;
    const query = this.queryInput.value.trim();
    if (selectedStatus) options.status = selectedStatus;
    if (query) options.query = query;
    try {
      const result = await this.api.listProjects(options);
      if (sequence !== this.listSequence) return;
      this.total = result.count;
      for (const project of result.projects) {
        this.projects.append(this.renderProject(project));
      }
      this.status.textContent = this.total
        ? `${this.total} project${this.total === 1 ? "" : "s"} found.`
        : "No projects match these filters.";
      if (this.total) {
        this.pager.hidden = false;
        this.pageLabel.textContent =
          `Page ${Math.floor(this.offset / this.pageSize) + 1} of ${Math.max(1, Math.ceil(this.total / this.pageSize))}`;
        required<HTMLButtonElement>(this.root, "#previous").disabled = this.offset === 0;
        required<HTMLButtonElement>(this.root, "#next").disabled =
          this.offset + this.pageSize >= this.total;
      }
    } catch (error) {
      if (sequence !== this.listSequence) return;
      this.status.textContent = `Could not load projects: ${message(error)}`;
    }
  }

  private async inspectProject(storyId: string): Promise<void> {
    const sequence = ++this.detailSequence;
    this.closeSceneInspector();
    this.detail.hidden = false;
    required<HTMLElement>(this.root, "#detail-title").textContent = storyId;
    required<HTMLElement>(this.root, "#detail-meta").textContent = "Loading project…";
    required<HTMLElement>(this.root, "#detail-json").textContent = "";
    this.detail.scrollIntoView({ behavior: "auto", block: "start" });
    try {
      const project = await this.api.getProject(storyId);
      if (sequence !== this.detailSequence || this.detail.hidden) return;
      required<HTMLElement>(this.root, "#detail-meta").textContent =
        `Status: ${project.status || "unknown"} · Version: ${project.version ?? "—"}`;
      required<HTMLElement>(this.root, "#detail-json").textContent = JSON.stringify(
        { brief: project.brief, draft: project.draft },
        null,
        2,
      );
    } catch (error) {
      if (sequence !== this.detailSequence || this.detail.hidden) return;
      required<HTMLElement>(this.root, "#detail-meta").textContent =
        `Could not load project: ${message(error)}`;
    }
  }

  private async inspectScenes(storyId: string): Promise<void> {
    this.detailSequence += 1;
    const sequence = ++this.sceneSequence;
    this.detail.hidden = false;
    this.sceneInspector.hidden = false;
    this.clearScenePreviewUrls();
    this.sceneList.replaceChildren();
    required<HTMLElement>(this.root, "#detail-title").textContent = storyId;
    required<HTMLElement>(this.root, "#detail-meta").textContent = "Scene composition browser · read-only";
    required<HTMLElement>(this.root, "#detail-json").textContent = "";
    this.sceneStatus.textContent = "Loading scene compositions…";
    this.detail.scrollIntoView({ behavior: "auto", block: "start" });
    try {
      const [project, snapshot] = await Promise.all([
        this.api.getProject(storyId),
        this.api.getSceneCompositions(storyId),
      ]);
      if (sequence !== this.sceneSequence || this.detail.hidden) return;
      const summaries = (project.draft.scenes || []).filter(
        (scene) => typeof scene.scene_id === "string" && typeof scene.title === "string",
      );
      const sceneIds = summaries.length
        ? summaries.map((scene) => scene.scene_id)
        : Object.keys(snapshot.scene_requests);
      const missingScene = sceneIds.some((sceneId) => !snapshot.scene_requests[sceneId]);
      const starter = missingScene ? await this.api.getSceneStarter() : null;
      if (sequence !== this.sceneSequence || this.detail.hidden) return;
      const scenes = sceneIds.map((sceneId) => {
        const summary = summaries.find((scene) => scene.scene_id === sceneId);
        const saved = snapshot.scene_requests[sceneId];
        const scene = saved
          ? structuredClone(saved)
          : { ...structuredClone(starter!), id: sceneId, title: summary?.title || sceneId };
        return [sceneId, scene] as const;
      });
      this.sceneStatus.textContent = scenes.length
        ? `Project scenes · composition version ${snapshot.version} · ${scenes.length} scene${scenes.length === 1 ? "" : "s"}${missingScene ? " · starter previews for layouts not saved yet" : ""}`
        : "This project has no scenes yet.";
      for (const [sceneId, scene] of scenes) {
        this.sceneList.append(this.renderScene(sceneId, scene, sequence));
      }
    } catch (error) {
      if (sequence !== this.sceneSequence || this.detail.hidden) return;
      this.sceneStatus.textContent = `Could not load scene compositions: ${message(error)}`;
    }
  }

  private renderScene(
    sceneId: string,
    scene: SceneCompositionDocument,
    inspectorSequence: number,
  ): HTMLElement {
    const card = document.createElement("article");
    card.className = "scene-card";
    const title = document.createElement("h4");
    title.textContent = scene.title || sceneId;
    const metadata = document.createElement("p");
    metadata.className = "subtle";
    metadata.textContent =
      `${scene.width} × ${scene.height} · ${(scene.characters?.length ?? 0) + (scene.charai_characters?.length ?? 0)} characters · ${scene.environment_layers?.length ?? 0} environment layers`;
    const preview = document.createElement("img");
    preview.className = "scene-preview";
    preview.alt = `Preview of ${scene.title || sceneId}`;
    preview.hidden = true;
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Preview scene";
    button.addEventListener("click", () =>
      void this.loadScenePreview(sceneId, scene, inspectorSequence, button, preview),
    );
    card.append(title, metadata, button, preview);
    return card;
  }

  private async loadScenePreview(
    sceneId: string,
    scene: SceneCompositionDocument,
    inspectorSequence: number,
    button: HTMLButtonElement,
    image: HTMLImageElement,
  ): Promise<void> {
    const requestSequence = (this.previewSequences.get(sceneId) ?? 0) + 1;
    this.previewSequences.set(sceneId, requestSequence);
    button.disabled = true;
    button.textContent = "Rendering…";
    try {
      const result = await this.api.previewScene(scene);
      if (
        inspectorSequence !== this.sceneSequence ||
        this.previewSequences.get(sceneId) !== requestSequence ||
        this.sceneInspector.hidden
      ) return;
      const previousUrl = image.dataset.previewUrl;
      if (previousUrl) {
        URL.revokeObjectURL(previousUrl);
        this.scenePreviewUrls.delete(previousUrl);
      }
      const url = URL.createObjectURL(new Blob([result.svg], { type: "image/svg+xml" }));
      this.scenePreviewUrls.add(url);
      image.dataset.previewUrl = url;
      image.src = url;
      image.hidden = false;
      button.textContent = "Refresh preview";
    } catch (error) {
      if (inspectorSequence === this.sceneSequence) {
        this.sceneStatus.textContent = `Could not preview ${sceneId}: ${message(error)}`;
      }
    } finally {
      if (
        inspectorSequence === this.sceneSequence &&
        this.previewSequences.get(sceneId) === requestSequence
      ) {
        button.disabled = false;
        if (button.textContent === "Rendering…") button.textContent = "Preview scene";
      }
    }
  }
}

const root = document.querySelector<HTMLElement>("#project-browser");
if (root) new ProjectBrowser(root).mount();
