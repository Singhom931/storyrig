import { StoryRigApi, StoryRigApiError } from "./api.js";
import type {
  DirectorProject,
  SceneCharacterComposition,
  SceneCompositionDocument,
  SceneTemplateDefinition,
  StoredSceneTemplate,
} from "./types.js";

const one = <T extends Element>(selector: string): T => {
  const element = document.querySelector<T>(selector);
  if (!element) throw new Error(`Scene Template Designer is missing ${selector}.`);
  return element;
};

const fields = {
  id: one<HTMLInputElement>("#template-id"),
  name: one<HTMLInputElement>("#template-name"),
  description: one<HTMLInputElement>("#description"),
  sceneId: one<HTMLInputElement>("#scene-id"),
  sceneTitle: one<HTMLInputElement>("#scene-title"),
  width: one<HTMLInputElement>("#width"),
  height: one<HTMLInputElement>("#height"),
  backgroundColor: one<HTMLInputElement>("#background-color"),
  groundColor: one<HTMLInputElement>("#ground-color"),
  cameraZoom: one<HTMLInputElement>("#camera-zoom"),
  cameraMode: one<HTMLSelectElement>("#camera-mode"),
  environmentLayers: one<HTMLTextAreaElement>("#environment-layers"),
  looseProps: one<HTMLTextAreaElement>("#loose-props"),
  characters: one<HTMLTextAreaElement>("#characters"),
};

class SceneTemplateDesigner {
  private readonly api = new StoryRigApi();
  private readonly list = one<HTMLDivElement>("#template-list");
  private readonly search = one<HTMLInputElement>("#search");
  private readonly libraryStatus = one<HTMLParagraphElement>("#library-status");
  private readonly status = one<HTMLParagraphElement>("#status");
  private readonly saveButton = one<HTMLButtonElement>("#save-button");
  private readonly deleteButton = one<HTMLButtonElement>("#delete-button");
  private readonly previewButton = one<HTMLButtonElement>("#preview-button");
  private readonly version = one<HTMLSpanElement>("#version");
  private readonly editorTitle = one<HTMLHeadingElement>("#editor-title");
  private readonly previewImage = one<HTMLImageElement>("#preview-image");
  private readonly previewPlaceholder = one<HTMLParagraphElement>("#preview-placeholder");
  private readonly previewMeta = one<HTMLParagraphElement>("#preview-meta");
  private readonly sourceProject = one<HTMLSelectElement>("#source-project");
  private readonly sourceScene = one<HTMLSelectElement>("#source-scene");
  private readonly sourceStatus = one<HTMLParagraphElement>("#source-status");
  private readonly importSceneButton = one<HTMLButtonElement>("#import-scene-button");
  private sourceProjects: DirectorProject[] = [];
  private sourceCompositions: Record<string, SceneCompositionDocument> = {};
  private sourceRequest = 0;
  private selectedId: string | null = null;
  private selectedVersion: number | null = null;
  private selectedDefinition: SceneTemplateDefinition | null = null;
  private templates: StoredSceneTemplate[] = [];
  private request = 0;
  private previewUrl: string | null = null;

  mount(): void {
    one<HTMLButtonElement>("#search-button").addEventListener("click", () => void this.load());
    this.search.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.load();
      }
    });
    one<HTMLButtonElement>("#new-button").addEventListener("click", () => this.newTemplate());
    one<HTMLButtonElement>("#reset-button").addEventListener("click", () => this.resetCurrent());
    this.previewButton.addEventListener("click", () => void this.preview());
    this.deleteButton.addEventListener("click", () => void this.delete());
    one<HTMLButtonElement>("#source-project-refresh").addEventListener(
      "click",
      () => void this.loadSourceProjects(),
    );
    this.sourceProject.addEventListener("change", () => void this.loadSourceScenes());
    this.sourceScene.addEventListener("change", () => this.updateImportButton());
    this.importSceneButton.addEventListener("click", () => this.importProjectScene());
    one<HTMLFormElement>("#template-form").addEventListener("submit", (event) => {
      event.preventDefault();
      void this.save();
    });
    for (const field of Object.values(fields)) {
      field.addEventListener("input", () => this.markDirty());
      field.addEventListener("change", () => this.markDirty());
    }
    window.addEventListener("pagehide", () => this.releasePreview());
    void this.load();
    void this.loadSourceProjects();
  }

  private async loadSourceProjects(): Promise<void> {
    this.sourceStatus.textContent = "Loading saved story projects…";
    try {
      const result = await this.api.listProjects({ limit: 100 });
      const selectedStoryId = this.sourceProject.value;
      this.sourceProjects = result.projects;
      this.sourceProject.replaceChildren(
        new Option("Choose a project…", ""),
        ...this.sourceProjects.map((project) => new Option(
          `${String(project.brief.title || project.story_id)} · ${project.status}`,
          project.story_id,
        )),
      );
      this.sourceStatus.textContent = result.count
        ? `${result.count} saved project(s) available. Choose one to browse its scenes.`
        : "No saved projects found. Generate a video story in Creator first.";
      if (selectedStoryId && this.sourceProjects.some((project) => project.story_id === selectedStoryId)) {
        this.sourceProject.value = selectedStoryId;
        await this.loadSourceScenes();
      }
    } catch (error) {
      this.sourceStatus.textContent = `Could not load projects: ${this.describe(error)}`;
    }
    this.updateImportButton();
  }

  private async loadSourceScenes(): Promise<void> {
    const request = ++this.sourceRequest;
    const storyId = this.sourceProject.value;
    this.sourceCompositions = {};
    this.sourceScene.replaceChildren(new Option("Choose a scene…", ""));
    this.sourceScene.disabled = !storyId;
    this.updateImportButton();
    if (!storyId) {
      this.sourceStatus.textContent = "Choose a project to browse its scenes.";
      return;
    }
    this.sourceStatus.textContent = "Loading project scenes and saved compositions…";
    try {
      const [project, snapshot] = await Promise.all([
        this.api.getProject(storyId),
        this.api.getSceneCompositions(storyId),
      ]);
      if (request !== this.sourceRequest) return;
      this.sourceCompositions = snapshot.scene_requests;
      const scenes = project.draft.scenes || [];
      this.sourceScene.disabled = false;
      this.sourceScene.replaceChildren(
        new Option("Choose a scene…", ""),
        ...scenes.map((scene) => new Option(scene.title, scene.scene_id)),
      );
      this.sourceStatus.textContent = scenes.length
        ? `Loaded ${scenes.length} scene(s). Only scenes with saved visual compositions can be imported.`
        : "This project has no scenes.";
    } catch (error) {
      if (request !== this.sourceRequest) return;
      this.sourceStatus.textContent = `Could not load project scenes: ${this.describe(error)}`;
    }
    this.updateImportButton();
  }

  private updateImportButton(): void {
    this.importSceneButton.disabled = !this.sourceProject.value ||
      !this.sourceScene.value || !this.sourceCompositions[this.sourceScene.value];
  }

  private importProjectScene(): void {
    const project = this.sourceProjects.find((item) => item.story_id === this.sourceProject.value);
    const sceneId = this.sourceScene.value;
    const source = this.sourceCompositions[sceneId];
    if (!project || !source) {
      this.sourceStatus.textContent =
        "This scene has no saved composition yet. Open it in Studio and save or auto-compose its layout first.";
      this.updateImportButton();
      return;
    }
    const scene = structuredClone(source);
    const storyTitle = String(project.brief.title || project.story_id);
    const safeId = `${project.story_id}_${sceneId}`
      .replace(/[^A-Za-z0-9_-]+/g, "_")
      .slice(0, 80);
    const definition: SceneTemplateDefinition = {
      id: safeId,
      name: `${storyTitle} — ${scene.title}`.slice(0, 160),
      description: `Imported from story ${project.story_id}, scene ${sceneId}.`,
      scene,
    };
    this.selectedId = null;
    this.selectedVersion = null;
    this.selectedDefinition = definition;
    this.populate(definition);
    fields.id.readOnly = false;
    this.editorTitle.textContent = `New template from ${scene.title}`;
    this.version.textContent = "Imported · Not saved";
    this.saveButton.textContent = "Create template";
    this.deleteButton.disabled = true;
    this.clearPreview();
    this.status.dataset.kind = "success";
    this.status.textContent =
      "Story scene loaded into the template editor. Review it, then create a reusable template.";
  }

  private async load(): Promise<void> {
    const request = ++this.request;
    this.libraryStatus.textContent = "Loading scene templates…";
    try {
      const result = await this.api.listSceneTemplates(this.search.value);
      if (request !== this.request) return;
      this.templates = result.templates;
      this.list.replaceChildren();
      if (!this.templates.length) {
        const empty = document.createElement("p");
        empty.className = "muted";
        empty.textContent = "No templates match this search. Create a new scene template to begin.";
        this.list.append(empty);
      }
      for (const stored of this.templates) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "template-option";
        button.setAttribute("aria-pressed", String(stored.definition.id === this.selectedId));
        const name = document.createElement("strong");
        name.textContent = stored.definition.name;
        const meta = document.createElement("span");
        meta.className = "muted";
        meta.textContent = `v${stored.version} · ${stored.definition.id}`;
        button.append(name, meta);
        button.addEventListener("click", () => this.select(stored));
        this.list.append(button);
      }
      this.libraryStatus.textContent = `${result.count} saved scene template(s)`;
    } catch (error) {
      if (request !== this.request) return;
      this.libraryStatus.textContent = `Could not load scene templates: ${this.describe(error)}`;
    }
  }

  private select(stored: StoredSceneTemplate): void {
    if (this.selectedId !== stored.definition.id) this.clearPreview();
    this.selectedId = stored.definition.id;
    this.selectedVersion = stored.version;
    this.selectedDefinition = stored.definition;
    this.populate(stored.definition);
    fields.id.readOnly = true;
    this.editorTitle.textContent = `Edit ${stored.definition.name}`;
    this.version.textContent = `Saved version ${stored.version}`;
    this.saveButton.textContent = "Save changes";
    this.deleteButton.disabled = false;
    this.status.dataset.kind = "";
    this.status.textContent = "Changes are local until you save this scene template.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      const selected = button.querySelector("span")?.textContent?.endsWith(stored.definition.id);
      button.setAttribute("aria-pressed", String(Boolean(selected)));
    }
  }

  private newTemplate(): void {
    this.selectedId = null;
    this.selectedVersion = null;
    this.selectedDefinition = null;
    this.resetFields();
    fields.id.readOnly = false;
    this.editorTitle.textContent = "New scene template";
    this.version.textContent = "Not saved";
    this.saveButton.textContent = "Create template";
    this.deleteButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = "Create a self-contained reusable scene template.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      button.setAttribute("aria-pressed", "false");
    }
    this.clearPreview();
  }

  private resetCurrent(): void {
    if (this.selectedDefinition) {
      this.populate(this.selectedDefinition);
      this.clearPreview();
      this.status.dataset.kind = "";
      this.status.textContent = "Restored the last saved version in the editor.";
      return;
    }
    this.resetFields();
    this.status.dataset.kind = "";
    this.status.textContent = "Cleared the new-template form.";
  }

  private resetFields(): void {
    fields.id.value = "";
    fields.name.value = "";
    fields.description.value = "";
    fields.sceneId.value = "";
    fields.sceneTitle.value = "";
    fields.width.value = "1280";
    fields.height.value = "720";
    fields.backgroundColor.value = "#DCE8F2";
    fields.groundColor.value = "#53616D";
    fields.cameraZoom.value = "0.88";
    fields.cameraMode.value = "auto";
    fields.environmentLayers.value = "[]";
    fields.looseProps.value = "[]";
    fields.characters.value = "[]";
    this.clearPreview();
  }

  private populate(definition: SceneTemplateDefinition): void {
    const scene = definition.scene;
    fields.id.value = definition.id;
    fields.name.value = definition.name;
    fields.description.value = definition.description;
    fields.sceneId.value = scene.id;
    fields.sceneTitle.value = scene.title;
    fields.width.value = String(scene.width);
    fields.height.value = String(scene.height);
    fields.backgroundColor.value = String(scene.background_color ?? "#DCE8F2");
    fields.groundColor.value = String(scene.ground_color ?? "#53616D");
    fields.cameraZoom.value = String(scene.camera_zoom ?? 0.88);
    fields.cameraMode.value = scene.camera_mode ?? "auto";
    fields.environmentLayers.value = JSON.stringify(scene.environment_layers ?? [], null, 2);
    fields.looseProps.value = JSON.stringify(scene.loose_props ?? [], null, 2);
    fields.characters.value = JSON.stringify(scene.characters ?? [], null, 2);
  }

  private parseObjectArray(text: string, label: string): Record<string, unknown>[] {
    const value: unknown = JSON.parse(text);
    if (
      !Array.isArray(value) ||
      !value.every(
        (item) => typeof item === "object" && item !== null && !Array.isArray(item),
      )
    ) {
      throw new Error(`${label} must be a JSON array of objects.`);
    }
    return value as Record<string, unknown>[];
  }

  private scene(): SceneCompositionDocument {
    const base = this.selectedDefinition?.scene ?? {};
    return {
      ...base,
      id: fields.sceneId.value.trim(),
      title: fields.sceneTitle.value.trim(),
      width: Number(fields.width.value),
      height: Number(fields.height.value),
      background_color: fields.backgroundColor.value,
      ground_color: fields.groundColor.value,
      camera_zoom: Number(fields.cameraZoom.value),
      camera_mode: fields.cameraMode.value as "auto" | "manual",
      environment_layers: this.parseObjectArray(
        fields.environmentLayers.value,
        "Environment layers",
      ),
      loose_props: this.parseObjectArray(fields.looseProps.value, "Loose props"),
      characters: this.parseObjectArray(
        fields.characters.value,
        "Characters",
      ) as SceneCharacterComposition[],
    };
  }

  private definition(): SceneTemplateDefinition {
    return {
      id: fields.id.value.trim(),
      name: fields.name.value.trim(),
      description: fields.description.value.trim(),
      scene: this.scene(),
    };
  }

  private async preview(): Promise<void> {
    if (!one<HTMLFormElement>("#template-form").reportValidity()) return;
    this.previewButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = "Rendering scene preview…";
    try {
      const scene = this.scene();
      const result = await this.api.previewScene(scene);
      this.releasePreview();
      const blob = new Blob([result.svg], {type: "image/svg+xml"});
      this.previewUrl = URL.createObjectURL(blob);
      this.previewImage.src = this.previewUrl;
      this.previewImage.hidden = false;
      this.previewPlaceholder.hidden = true;
      const viewport = result.camera_viewport;
      this.previewMeta.textContent =
        `Scene ${result.scene_id} · camera viewport ${Math.round(viewport.width ?? scene.width)} × ${Math.round(viewport.height ?? scene.height)}`;
      this.status.dataset.kind = "success";
      this.status.textContent = "Scene preview rendered successfully.";
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = `Could not render scene preview: ${this.describe(error)}`;
    } finally {
      this.previewButton.disabled = false;
    }
  }

  private async save(): Promise<void> {
    if (!one<HTMLFormElement>("#template-form").reportValidity()) return;
    let definition: SceneTemplateDefinition;
    try {
      definition = this.definition();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = `Invalid scene template: ${this.describe(error)}`;
      return;
    }
    this.saveButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = this.selectedId ? "Saving scene template…" : "Creating scene template…";
    try {
      const stored = this.selectedId && this.selectedVersion !== null
        ? await this.api.updateSceneTemplate(this.selectedId, definition, this.selectedVersion)
        : await this.api.createSceneTemplate(definition);
      this.select(stored);
      this.status.dataset.kind = "success";
      this.status.textContent = `Saved ${stored.definition.name} as version ${stored.version}.`;
      await this.load();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = error instanceof StoryRigApiError && error.status === 409
        ? "This template changed elsewhere. Reload the library and select its latest version before saving again."
        : `Could not save scene template: ${this.describe(error)}`;
    } finally {
      this.saveButton.disabled = false;
    }
  }

  private async delete(): Promise<void> {
    if (!this.selectedId || this.selectedVersion === null) return;
    const name = fields.name.value.trim() || this.selectedId;
    if (!window.confirm(`Delete scene template “${name}”? Existing story scenes are not changed.`)) {
      return;
    }
    this.deleteButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = "Deleting scene template…";
    try {
      await this.api.deleteSceneTemplate(this.selectedId, this.selectedVersion);
      this.newTemplate();
      this.status.dataset.kind = "success";
      this.status.textContent = `Deleted ${name}. Existing story scenes are unchanged.`;
      await this.load();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = error instanceof StoryRigApiError && error.status === 409
        ? "This template changed elsewhere. Reload the library and select its latest version before deleting."
        : `Could not delete scene template: ${this.describe(error)}`;
      this.deleteButton.disabled = false;
    }
  }

  private markDirty(): void {
    if (this.selectedId) {
      this.status.dataset.kind = "";
      this.status.textContent = "Unsaved scene-template changes.";
      this.previewMeta.textContent = "Preview may be out of date; render again to refresh it.";
    }
  }

  private clearPreview(): void {
    this.releasePreview();
    this.previewImage.removeAttribute("src");
    this.previewImage.hidden = true;
    this.previewPlaceholder.hidden = false;
    this.previewMeta.textContent = "No preview rendered yet.";
  }

  private releasePreview(): void {
    if (this.previewUrl) URL.revokeObjectURL(this.previewUrl);
    this.previewUrl = null;
  }

  private describe(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}

const root = document.querySelector("#scene-template-designer");
if (root) new SceneTemplateDesigner().mount();
