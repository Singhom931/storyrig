import { StoryRigApi, StoryRigApiError } from "./api.js";
import type {
  DirectorProject,
  SceneCharacterComposition,
  SceneCompositionDocument,
  SceneTemplateDefinition,
  StoredSceneTemplate,
  StoredProp,
  StoredCharacter,
  DirectorSceneSummary,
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
  private readonly applyProject = one<HTMLSelectElement>("#apply-project");
  private readonly applyScene = one<HTMLSelectElement>("#apply-scene");
  private readonly applyButton = one<HTMLButtonElement>("#apply-template-button");
  private readonly applyStatus = one<HTMLParagraphElement>("#apply-status");
  private readonly applyVersionLabel = one<HTMLSpanElement>("#apply-version");
  private selectedId: string | null = null;
  private selectedVersion: number | null = null;
  private selectedDefinition: SceneTemplateDefinition | null = null;
  private templates: StoredSceneTemplate[] = [];
  private request = 0;
  private previewUrl: string | null = null;
  private applyProjects: DirectorProject[] = [];
  private applyVersion: number | null = null;
  private applyProjectVersion: number | null = null;
  private templateDirty = false;

  private readonly importProject = one<HTMLSelectElement>("#import-project");
  private readonly importScene = one<HTMLSelectElement>("#import-scene");
  private readonly importButton = one<HTMLButtonElement>("#import-scene-button");
  private readonly importStatus = one<HTMLSpanElement>("#import-status");
  private importProjectRecord: DirectorProject | null = null;
  private importScenes: DirectorSceneSummary[] = [];
  private importSequence = 0;
  private readonly propSearch = one<HTMLInputElement>("#prop-library-search");
  private readonly propSelect = one<HTMLSelectElement>("#prop-library-select");
  private readonly propSearchButton = one<HTMLButtonElement>("#prop-library-search-button");
  private readonly propAddButton = one<HTMLButtonElement>("#prop-library-add");
  private readonly propStatus = one<HTMLParagraphElement>("#prop-library-status");
  private savedProps: StoredProp[] = [];
  private propRequest = 0;
  private readonly characterSearch = one<HTMLInputElement>("#character-library-search");
  private readonly characterSelect = one<HTMLSelectElement>("#character-library-select");
  private readonly characterSearchButton = one<HTMLButtonElement>("#character-library-search-button");
  private readonly characterAddButton = one<HTMLButtonElement>("#character-library-add");
  private readonly characterStatus = one<HTMLParagraphElement>("#character-library-status");
  private savedCharacters: StoredCharacter[] = [];
  private characterRequest = 0;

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
    this.applyProject.addEventListener("change", () => void this.loadApplicationScenes());
    this.applyScene.addEventListener("change", () => this.updateApplyButton());
    one<HTMLButtonElement>("#apply-refresh").addEventListener("click", () => void this.loadApplicationProjects());
    this.applyButton.addEventListener("click", () => void this.applyTemplate());
    one<HTMLFormElement>("#template-form").addEventListener("submit", (event) => {
      event.preventDefault();
      void this.save();
    });
    this.importProject.addEventListener("change", () => void this.loadImportProject());
    this.importScene.addEventListener("change", () => this.updateImportButton());
    this.importButton.addEventListener("click", () => void this.importProjectScene());
    this.propSearchButton.addEventListener("click", () => void this.loadProps());
    this.propSearch.addEventListener("keydown", (event) => {
      if (event.key === "Enter") { event.preventDefault(); void this.loadProps(); }
    });
    this.propSelect.addEventListener("change", () => this.updatePropAddButton());
    this.propAddButton.addEventListener("click", () => this.addSelectedLibraryProp());
    this.characterSearchButton.addEventListener("click", () => void this.loadCharacters());
    this.characterSearch.addEventListener("keydown", (event) => {
      if (event.key === "Enter") { event.preventDefault(); void this.loadCharacters(); }
    });
    this.characterSelect.addEventListener("change", () => this.updateCharacterAddButton());
    this.characterAddButton.addEventListener("click", () => void this.addSelectedLibraryCharacter());
    for (const field of Object.values(fields)) {
      field.addEventListener("input", () => this.markDirty());
      field.addEventListener("change", () => this.markDirty());
    }
    window.addEventListener("pagehide", () => this.releasePreview());
    void this.load();
    void this.loadApplicationProjects();
    void this.loadImportProjects();
    void this.loadProps();
    void this.loadCharacters();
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
      this.updateApplyButton();
    } catch (error) {
      if (request !== this.request) return;
      this.libraryStatus.textContent = `Could not load scene templates: ${this.describe(error)}`;
    }
  }

  private async loadProps(): Promise<void> {
    const request = ++this.propRequest;
    this.propStatus.textContent = "Loading reusable props…";
    this.propSearchButton.disabled = true;
    try {
      const result = await this.api.listLibraryProps(this.propSearch.value);
      if (request !== this.propRequest) return;
      this.savedProps = result.props;
      this.propSelect.replaceChildren(
        new Option("Choose a saved prop…", ""),
        ...this.savedProps.map((stored) => new Option(
          `${stored.definition.name} · ${stored.definition.id} · v${stored.version}`,
          stored.definition.id,
        )),
      );
      this.propStatus.textContent = result.count
        ? `${result.count} reusable prop(s) available.`
        : "No saved props match this search. Save a prop from Scene Studio or Prop Designer first.";
    } catch (error) {
      if (request !== this.propRequest) return;
      this.savedProps = [];
      this.propSelect.replaceChildren(new Option("No saved props available", ""));
      this.propStatus.textContent = `Could not load reusable props: ${this.describe(error)}`;
    } finally {
      if (request === this.propRequest) {
        this.propSearchButton.disabled = false;
        this.updatePropAddButton();
      }
    }
  }

  private updatePropAddButton(): void {
    this.propAddButton.disabled = !this.savedProps.some(
      (stored) => stored.definition.id === this.propSelect.value,
    );
  }

  private addSelectedLibraryProp(): void {
    const stored = this.savedProps.find((item) => item.definition.id === this.propSelect.value);
    if (!stored) return;
    try {
      const scene = this.scene();
      const existing = scene.loose_props ?? [];
      const suffix = typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID().replace(/-/g, "").slice(0, 10)
        : Math.random().toString(36).slice(2, 12);
      const definition = structuredClone(stored.definition);
      definition.id = `${stored.definition.id}_${suffix}`.slice(0, 80);
      const maxZ = existing.reduce((value, item) => {
        const z = Number(item.z_index);
        return Number.isFinite(z) ? Math.max(value, z) : value;
      }, -1);
      const instance = {
        definition,
        position: {
          x: Math.max(definition.width / 2, Math.min(scene.width - definition.width / 2, scene.width / 2)),
          y: Math.max(definition.height / 2, Math.min(scene.height - definition.height / 2, scene.height / 2)),
        },
        z_index: maxZ + 1,
      };
      existing.push(instance);
      fields.looseProps.value = JSON.stringify(existing, null, 2);
      this.markDirty();
      this.clearPreview();
      this.status.dataset.kind = "success";
      this.status.textContent = `Added ${definition.name} from the reusable prop library. Render the preview and save the template to persist it.`;
      this.propStatus.textContent = `Added ${definition.name} as scene instance ${definition.id}.`;
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = `Could not add saved prop: ${this.describe(error)}`;
    }
  }

  private async loadCharacters(): Promise<void> {
    const request = ++this.characterRequest;
    this.characterStatus.textContent = "Loading reusable characters…";
    this.characterSearchButton.disabled = true;
    try {
      const result = await this.api.listLibraryCharacters(this.characterSearch.value);
      if (request !== this.characterRequest) return;
      this.savedCharacters = result.characters;
      this.characterSelect.replaceChildren(
        new Option("Choose a saved character…", ""),
        ...this.savedCharacters.map((stored) => new Option(
          `${stored.definition.name} · ${stored.definition.id} · v${stored.version}`,
          stored.definition.id,
        )),
      );
      this.characterStatus.textContent = result.count
        ? `${result.count} reusable character(s) available.`
        : "No saved characters match this search. Save a design in Character Designer first.";
    } catch (error) {
      if (request !== this.characterRequest) return;
      this.savedCharacters = [];
      this.characterSelect.replaceChildren(new Option("No saved characters available", ""));
      this.characterStatus.textContent = `Could not load reusable characters: ${this.describe(error)}`;
    } finally {
      if (request === this.characterRequest) {
        this.characterSearchButton.disabled = false;
        this.updateCharacterAddButton();
      }
    }
  }

  private updateCharacterAddButton(): void {
    this.characterAddButton.disabled = !this.savedCharacters.some(
      (stored) => stored.definition.id === this.characterSelect.value,
    );
  }

  private async addSelectedLibraryCharacter(): Promise<void> {
    const stored = this.savedCharacters.find(
      (item) => item.definition.id === this.characterSelect.value,
    );
    if (!stored) return;
    this.characterAddButton.disabled = true;
    try {
      const scene = this.scene();
      const starter = await this.api.getSceneStarter();
      const rigTemplate = starter.characters?.[0];
      if (!rigTemplate) throw new Error("The scene starter did not include a character rig.");
      const existing = scene.characters ?? [];
      const suffix = typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID().replace(/-/g, "").slice(0, 10)
        : Math.random().toString(36).slice(2, 12);
      const definition = structuredClone(stored.definition);
      definition.id = `${stored.definition.id}_${suffix}`.slice(0, 64);
      const maxZ = existing.reduce((value, item) => {
        const z = Number(item.z_index);
        return Number.isFinite(z) ? Math.max(value, z) : value;
      }, 9);
      const groundY = typeof scene.ground_y === "number"
        ? scene.ground_y
        : scene.height * 0.86;
      const offset = (existing.length % 3 - 1) * 110;
      const character = {
        ...structuredClone(rigTemplate),
        definition,
        position: {
          x: Math.max(40, Math.min(scene.width - 40, scene.width / 2 + offset)),
          y: Math.max(80, Math.min(scene.height - 20, groundY - 60)),
        },
        z_index: maxZ + 1,
      };
      existing.push(character);
      fields.characters.value = JSON.stringify(existing, null, 2);
      this.markDirty();
      this.clearPreview();
      this.status.dataset.kind = "success";
      this.status.textContent = `Added ${definition.name} with a default rig and IK constraints. Render the preview and save the template to persist it.`;
      this.characterStatus.textContent = `Added ${definition.name} as scene character ${definition.id}.`;
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = `Could not add saved character: ${this.describe(error)}`;
    } finally {
      this.updateCharacterAddButton();
    }
  }

  private async loadImportProjects(): Promise<void> {
    this.importStatus.textContent = "Loading saved projects…";
    try {
      const result = await this.api.listProjects({ limit: 100 });
      this.importProject.replaceChildren(
        new Option("Choose a story project…", ""),
        ...result.projects.map((project) =>
          new Option(
            `${String(project.brief.title || project.story_id)} · ${project.story_id} · ${project.status}`,
            project.story_id,
          ),
        ),
      );
      this.importStatus.textContent = result.count
        ? `${result.count} saved project(s) available.`
        : "No saved projects found yet.";
    } catch (error) {
      this.importStatus.textContent = `Could not load projects: ${this.describe(error)}`;
    }
  }

  private async loadImportProject(): Promise<void> {
    const sequence = ++this.importSequence;
    const storyId = this.importProject.value;
    this.importProjectRecord = null;
    this.importScenes = [];
    this.importScene.replaceChildren(new Option("Choose a project scene…", ""));
    this.importScene.disabled = true;
    this.updateImportButton();
    if (!storyId) {
      this.importStatus.textContent = "Choose a story project.";
      return;
    }
    this.importStatus.textContent = "Loading project scenes…";
    try {
      const project = await this.api.getProject(storyId);
      const snapshot = await this.api.getSceneCompositions(storyId);
      if (sequence !== this.importSequence) return;
      this.importProjectRecord = project;
      this.importScenes = (project.draft.scenes || []).filter(
        (scene): scene is DirectorSceneSummary =>
          typeof scene.scene_id === "string" && typeof scene.title === "string",
      );
      this.importScene.replaceChildren(
        new Option("Choose a project scene…", ""),
        ...this.importScenes.map((scene) =>
          new Option(scene.title, scene.scene_id),
        ),
      );
      this.importScene.disabled = !this.importScenes.length;
      this.importScene.dataset.compositionVersion = String(snapshot.version);
      this.importScene.dataset.hasSavedComposition = String(
        Object.keys(snapshot.scene_requests).length > 0,
      );
      this.importStatus.textContent = this.importScenes.length
        ? `Loaded ${this.importScenes.length} scene(s) from ${String(project.brief.title || storyId)}. Existing saved layouts will be imported where available.`
        : "This project has no scenes to import.";
    } catch (error) {
      if (sequence !== this.importSequence) return;
      this.importStatus.textContent = `Could not load project scenes: ${this.describe(error)}`;
    }
    this.updateImportButton();
  }

  private updateImportButton(): void {
    this.importButton.disabled = !this.importProjectRecord || !this.importScene.value;
  }

  private async importProjectScene(): Promise<void> {
    const project = this.importProjectRecord;
    const sceneId = this.importScene.value;
    const summary = this.importScenes.find((scene) => scene.scene_id === sceneId);
    if (!project || !sceneId || !summary) return;
    const sequence = ++this.importSequence;
    this.importButton.disabled = true;
    this.importStatus.textContent = `Loading ${summary.title}…`;
    try {
      const snapshot = await this.api.getSceneCompositions(project.story_id);
      if (sequence !== this.importSequence) return;
      const saved = snapshot.scene_requests[sceneId];
      const scene = saved
        ? structuredClone(saved)
        : await this.api.getSceneStarter();
      if (sequence !== this.importSequence) return;
      const slug = (value: string): string =>
        value.toLowerCase().replace(/[^a-z0-9_-]+/g, "_").replace(/^_+|_+$/g, "");
      const templateId = `project_${slug(project.story_id)}_${slug(sceneId)}`.slice(0, 80);
      this.newTemplate();
      const importedDefinition: SceneTemplateDefinition = {
        id: templateId,
        name: summary.title.slice(0, 160),
        description: `Imported from story project ${project.story_id}, scene ${sceneId}.`,
        scene: { ...scene, id: sceneId, title: summary.title },
      };
      this.populate(importedDefinition);
      this.selectedDefinition = importedDefinition;
      fields.id.value = templateId;
      fields.id.readOnly = false;
      this.editorTitle.textContent = `Import ${summary.title}`;
      this.version.textContent = "Not saved · imported from project";
      this.saveButton.textContent = "Save as reusable template";
      this.status.dataset.kind = "success";
      this.status.textContent = saved
        ? `Loaded saved scene layout “${summary.title}”. Save it to create a reusable template; the source project is unchanged.`
        : `Loaded starter layout for “${summary.title}”. This project has no saved composition for that scene yet. Save it to create a reusable template.`;
      this.importStatus.textContent = `Loaded ${summary.title} into the editor.`;
      this.clearPreview();
    } catch (error) {
      this.importStatus.textContent = `Could not import scene: ${this.describe(error)}`;
    } finally {
      this.updateImportButton();
    }
  }

  private select(stored: StoredSceneTemplate): void {
    if (this.selectedId !== stored.definition.id) this.clearPreview();
    this.selectedId = stored.definition.id;
    this.selectedVersion = stored.version;
    this.selectedDefinition = stored.definition;
    this.templateDirty = false;
    this.populate(stored.definition);
    fields.id.readOnly = true;
    this.editorTitle.textContent = `Edit ${stored.definition.name}`;
    this.version.textContent = `Saved version ${stored.version}`;
    this.saveButton.textContent = "Save changes";
    this.deleteButton.disabled = false;
    this.updateApplyButton();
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
    this.templateDirty = false;
    this.resetFields();
    fields.id.readOnly = false;
    this.editorTitle.textContent = "New scene template";
    this.version.textContent = "Not saved";
    this.saveButton.textContent = "Create template";
    this.deleteButton.disabled = true;
    this.updateApplyButton();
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

  private async loadApplicationProjects(): Promise<void> {
    this.applyStatus.textContent = "Loading pending-approval projects…";
    this.applyButton.disabled = true;
    try {
      const result = await this.api.listProjects({ status: "pending_approval", limit: 100 });
      this.applyProjects = result.projects;
      this.applyProject.replaceChildren();
      const placeholder = document.createElement("option");
      placeholder.value = "";
      placeholder.textContent = this.applyProjects.length
        ? "Choose a pending-approval project…"
        : "No pending-approval projects found";
      this.applyProject.append(placeholder);
      for (const project of this.applyProjects) {
        const option = document.createElement("option");
        option.value = project.story_id;
        option.textContent = project.story_id;
        this.applyProject.append(option);
      }
      this.applyScene.replaceChildren();
      const scenePlaceholder = document.createElement("option");
      scenePlaceholder.value = "";
      scenePlaceholder.textContent = "Choose a project first";
      this.applyScene.append(scenePlaceholder);
      this.applyScene.disabled = true;
      this.applyVersion = null;
      this.applyProjectVersion = null;
      this.applyVersionLabel.textContent = "No project selected";
      this.applyStatus.textContent = this.applyProjects.length
        ? "Select a project with saved scene compositions."
        : "No pending-approval projects are available.";
    } catch (error) {
      this.applyStatus.textContent = `Could not load projects: ${this.describe(error)}`;
    }
    this.updateApplyButton();
  }

  private async loadApplicationScenes(): Promise<void> {
    const storyId = this.applyProject.value;
    this.applyScene.replaceChildren();
    this.applyVersion = null;
    this.applyProjectVersion = null;
    if (!storyId) {
      const option = document.createElement("option");
      option.value = "";
      option.textContent = "Choose a project first";
      this.applyScene.append(option);
      this.applyScene.disabled = true;
      this.applyVersionLabel.textContent = "No project selected";
      this.applyStatus.textContent = "Select a pending-approval project.";
      this.updateApplyButton();
      return;
    }
    this.applyScene.disabled = true;
    this.applyStatus.textContent = "Loading saved scene compositions…";
    try {
      const project = this.applyProjects.find((item) => item.story_id === storyId);
      if (!project) throw new Error("Selected project is no longer available.");
      const snapshot = await this.api.getSceneCompositions(storyId);
      this.applyVersion = snapshot.version;
      this.applyProjectVersion = project.version;
      const scenes = (project?.draft.scenes ?? []).filter(
        (scene) => Boolean(snapshot.scene_requests[scene.scene_id]),
      );
      const placeholder = document.createElement("option");
      placeholder.value = "";
      placeholder.textContent = scenes.length
        ? "Choose a saved story scene…"
        : "No saved scenes — auto-compose in Scene Studio first";
      this.applyScene.append(placeholder);
      for (const scene of scenes) {
        const option = document.createElement("option");
        option.value = scene.scene_id;
        option.textContent = `${scene.title} · ${scene.scene_id}`;
        this.applyScene.append(option);
      }
      this.applyScene.disabled = scenes.length === 0;
      this.applyVersionLabel.textContent = `Scene composition version ${snapshot.version}`;
      this.applyStatus.textContent = scenes.length
        ? "Choose the target scene. Applying a template replaces its environment and camera while preserving its existing characters."
        : "This project has no saved scene compositions. Open Scene Studio and auto-compose or save its scenes first.";
    } catch (error) {
      this.applyStatus.textContent = `Could not load saved scenes: ${this.describe(error)}`;
      this.applyScene.disabled = true;
    }
    this.updateApplyButton();
  }

  private updateApplyButton(): void {
    const selectedTemplate = this.templates.some(
      (item) =>
        item.definition.id === this.selectedId &&
        item.version === this.selectedVersion,
    );
    this.applyButton.disabled = !(
      selectedTemplate &&
      this.selectedId &&
      this.selectedVersion !== null &&
      this.applyProject.value &&
      this.applyScene.value &&
      this.applyVersion !== null &&
      this.applyProjectVersion !== null &&
      !this.templateDirty
    );
  }

  private async applyTemplate(): Promise<void> {
    if (!this.selectedId || this.selectedVersion === null || !this.applyProject.value ||
        !this.applyScene.value || this.applyVersion === null ||
        this.applyProjectVersion === null) return;
    const templateName = fields.name.value.trim() || this.selectedId;
    const projectId = this.applyProject.value;
    const sceneId = this.applyScene.value;
    const confirmed = window.confirm(
      `Apply “${templateName}” to scene “${sceneId}” in project “${projectId}”?\\n\\nThis replaces the scene environment, props, dimensions, and camera. The scene ID, title, and current story characters are preserved. Other scenes and approval status are unchanged.`,
    );
    if (!confirmed) return;
    this.applyButton.disabled = true;
    this.applyStatus.textContent = "Applying scene template…";
    try {
      const result = await this.api.applySceneTemplate(projectId, {
        template_id: this.selectedId,
        expected_template_version: this.selectedVersion,
        scene_id: sceneId,
        expected_version: this.applyVersion,
        expected_project_version: this.applyProjectVersion,
        updated_by: "scene-template-designer",
      });
      this.applyStatus.textContent =
        `Applied successfully. Preserved ${result.preserved_character_count} story character(s); saved scene composition version ${result.version}.`;
      this.applyVersion = result.version;
      this.applyVersionLabel.textContent = `Scene composition version ${result.version}`;
    } catch (error) {
      if (error instanceof StoryRigApiError && error.status === 409) {
        this.applyStatus.textContent =
          "The project changed or the scene is no longer editable. Reload the project's saved scenes before trying again.";
        await this.loadApplicationProjects();
        this.applyProject.value = projectId;
        await this.loadApplicationScenes();
        await this.load();
        const latest = this.templates.find(
          (item) => item.definition.id === this.selectedId,
        );
        if (latest) this.select(latest);
      } else {
        this.applyStatus.textContent = `Could not apply scene template: ${this.describe(error)}`;
      }
    } finally {
      this.updateApplyButton();
    }
  }

  private markDirty(): void {
    if (this.selectedId) {
      this.templateDirty = true;
      this.updateApplyButton();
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
