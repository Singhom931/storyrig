import { StoryRigApi, StoryRigApiError } from "./api.js";
import type {
  CameraViewport,
  CharAISceneCharacterComposition,
  CharacterDefinition,
  ImageAssetRecord,
  PropDefinition,
  StoredCharacter,
  StoredProp,
  DirectorProject,
  DirectorSceneSummary,
  SceneCharacterComposition,
  SceneCompositionDocument,
  StoredSceneTemplate,
} from "./types.js";

const one = <T extends Element>(root: ParentNode, selector: string): T => {
  const element = root.querySelector<T>(selector);
  if (!element) throw new Error(`Scene Studio is missing ${selector}.`);
  return element;
};
const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null && !Array.isArray(value);
const copy = <T>(value: T): T => structuredClone(value);
const characters = (scene: SceneCompositionDocument): SceneCharacterComposition[] =>
  Array.isArray(scene.characters) ? scene.characters : [];
const charaiCharacters = (
  scene: SceneCompositionDocument,
): CharAISceneCharacterComposition[] =>
  Array.isArray(scene.charai_characters) ? scene.charai_characters : [];
const scenesOf = (project: DirectorProject): DirectorSceneSummary[] =>
  (project.draft.scenes || []).filter(
    (scene): scene is DirectorSceneSummary =>
      isRecord(scene) && typeof scene.scene_id === "string" && typeof scene.title === "string",
  );
const describeError = (error: unknown): string =>
  error instanceof StoryRigApiError && error.status === 409
    ? "Scene data changed in another session. Reload before saving."
    : error instanceof Error ? error.message : String(error);

/** A focused TypeScript editor for scene-space character placement. */
export class SceneStudio {
  private readonly api = new StoryRigApi();
  private readonly root: HTMLElement;
  private readonly projects: HTMLSelectElement;
  private readonly scenes: HTMLSelectElement;
  private readonly placements: HTMLElement;
  private readonly preview: HTMLImageElement;
  private readonly stage: HTMLElement;
  private readonly handles: HTMLElement;
  private readonly status: HTMLElement;
  private readonly versionLabel: HTMLElement;
  private readonly saveButton: HTMLButtonElement;
  private readonly librarySearch: HTMLInputElement;
  private readonly libraryChoice: HTMLSelectElement;
  private readonly libraryTarget: HTMLSelectElement;
  private readonly libraryApply: HTMLButtonElement;
  private readonly librarySave: HTMLButtonElement;
  private readonly libraryStatus: HTMLElement;
  private readonly libraryCount: HTMLElement;
  private readonly templateSearch: HTMLInputElement;
  private readonly templateChoice: HTMLSelectElement;
  private readonly templateApply: HTMLButtonElement;
  private readonly templateStatus: HTMLElement;
  private readonly templateCount: HTMLElement;
  private readonly propAssetSearch: HTMLInputElement;
  private readonly propAssetChoice: HTMLSelectElement;
  private readonly propAssetSearchButton: HTMLButtonElement;
  private readonly propAssetCount: HTMLElement;
  private assetRecords: ImageAssetRecord[] = [];
  private assetRequest = 0;
  private readonly propAssetId: HTMLInputElement;
  private readonly propName: HTMLInputElement;
  private readonly propWidth: HTMLInputElement;
  private readonly propHeight: HTMLInputElement;
  private readonly propX: HTMLInputElement;
  private readonly propY: HTMLInputElement;
  private readonly propAngle: HTMLInputElement;
  private readonly propZ: HTMLInputElement;
  private readonly propColor: HTMLInputElement;
  private readonly propAdd: HTMLButtonElement;
  private readonly propStatus: HTMLElement;
  private project: DirectorProject | null = null;
  private sceneList: DirectorSceneSummary[] = [];
  private version = 0;
  private compositions: Record<string, SceneCompositionDocument> = {};
  private scene: SceneCompositionDocument | null = null;
  private previewUrl: string | null = null;
  private viewport: CameraViewport | null = null;
  private projectRequest = 0;
  private sceneRequest = 0;
  private previewRequest = 0;
  private readonly dirtySceneIds = new Set<string>();
  private savedCharacters: StoredCharacter[] = [];
  private savedSceneTemplates: StoredSceneTemplate[] = [];
  private templateRequest = 0;
  private libraryRequest = 0;

  constructor(root: HTMLElement) {
    this.root = root;
    this.projects = one(root, "#scene-project");
    this.scenes = one(root, "#scene-choice");
    this.placements = one(root, "#character-placements");
    this.preview = one(root, "#scene-preview");
    this.stage = one(root, "#scene-stage");
    this.handles = one(root, "#scene-handles");
    this.status = one(root, "#scene-status");
    this.versionLabel = one(root, "#scene-version");
    this.saveButton = one(root, "#scene-save");
    this.librarySearch = one(root, "#character-library-search");
    this.libraryChoice = one(root, "#character-library-choice");
    this.libraryTarget = one(root, "#character-library-target");
    this.libraryApply = one(root, "#character-library-apply");
    this.librarySave = one(root, "#character-library-save");
    this.libraryStatus = one(root, "#character-library-status");
    this.libraryCount = one(root, "#character-library-count");
    this.templateSearch = one(root, "#scene-template-search");
    this.templateChoice = one(root, "#scene-template-choice");
    this.templateApply = one(root, "#scene-template-apply");
    this.templateStatus = one(root, "#scene-template-status");
    this.templateCount = one(root, "#scene-template-count");
    this.propAssetSearch = one(root, "#scene-prop-asset-search");
    this.propAssetChoice = one(root, "#scene-prop-asset-choice");
    this.propAssetSearchButton = one(root, "#scene-prop-asset-search-button");
    this.propAssetCount = one(root, "#scene-prop-asset-count");
    this.propAssetId = one(root, "#scene-prop-asset-id");
    this.propName = one(root, "#scene-prop-name");
    this.propWidth = one(root, "#scene-prop-width");
    this.propHeight = one(root, "#scene-prop-height");
    this.propX = one(root, "#scene-prop-x");
    this.propY = one(root, "#scene-prop-y");
    this.propAngle = one(root, "#scene-prop-angle");
    this.propZ = one(root, "#scene-prop-z");
    this.propColor = one(root, "#scene-prop-color");
    this.propAdd = one(root, "#scene-prop-add");
    this.propStatus = one(root, "#scene-prop-status");
  }

  mount(): void {
    this.projects.addEventListener("change", () => {
      if (this.dirtySceneIds.size && !window.confirm("Discard unsaved scene changes?")) {
        this.projects.value = this.project?.story_id ?? "";
        return;
      }
      void this.loadProject(this.projects.value);
    });
    this.scenes.addEventListener("change", () => void this.selectScene(this.scenes.value));
    one<HTMLButtonElement>(this.root, "#scene-render").addEventListener("click", () => void this.render());
    one<HTMLButtonElement>(this.root, "#scene-reload").addEventListener("click", () => {
      if (
        this.project &&
        (!this.dirtySceneIds.size || window.confirm("Discard unsaved scene changes and reload?"))
      ) {
        void this.loadProject(this.project.story_id);
      }
    });
    one<HTMLButtonElement>(this.root, "#scene-reset").addEventListener("click", () => void this.reset());
    this.saveButton.addEventListener("click", () => void this.save());
    one<HTMLButtonElement>(this.root, "#character-library-search-button").addEventListener(
      "click",
      () => void this.loadLibraryCharacters(),
    );
    this.librarySearch.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.loadLibraryCharacters();
      }
    });
    this.libraryTarget.addEventListener("change", () => this.updateLibraryButtons());
    this.libraryChoice.addEventListener("change", () => this.updateLibraryButtons());
    this.libraryApply.addEventListener("click", () => this.applyLibraryCharacter());
    this.librarySave.addEventListener("click", () => void this.saveLibraryCharacter());
    one<HTMLButtonElement>(this.root, "#scene-template-search-button").addEventListener(
      "click",
      () => void this.loadSceneTemplates(),
    );
    this.templateSearch.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.loadSceneTemplates();
      }
    });
    this.templateChoice.addEventListener("change", () => this.updateSceneTemplateButtons());
    this.templateApply.addEventListener("click", () => this.applySceneTemplate());
    this.propAdd.addEventListener("click", () => void this.addAssetProp());
    this.propAssetSearchButton.addEventListener("click", () => void this.loadImageAssets());
    this.propAssetSearch.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.loadImageAssets();
      }
    });
    this.propAssetChoice.addEventListener("change", () => this.selectImageAsset());
    void this.loadLibraryCharacters();
    void this.loadSceneTemplates();
    this.mountSavedPropPicker();
    void this.loadImageAssets();
    void this.loadProjects();
  }

  private say(message: string, kind = "info"): void {
    this.status.textContent = message;
    this.status.dataset.kind = kind;
  }

  private clearPreview(): void {
    this.previewRequest += 1;
    if (this.previewUrl) URL.revokeObjectURL(this.previewUrl);
    this.previewUrl = null;
    this.viewport = null;
    this.handles.replaceChildren();
    this.preview.removeAttribute("src");
    this.preview.hidden = true;
  }

  private async loadLibraryCharacters(): Promise<void> {
    const request = ++this.libraryRequest;
    this.libraryStatus.textContent = "Loading saved designs…";
    try {
      const result = await this.api.listLibraryCharacters(this.librarySearch.value);
      if (request !== this.libraryRequest) return;
      this.savedCharacters = result.characters;
      this.libraryChoice.replaceChildren(
        new Option("Choose a saved design…", ""),
        ...this.savedCharacters.map(
          (item) =>
            new Option(
              `${item.definition.name} · ${item.definition.id}`,
              item.definition.id,
            ),
        ),
      );
      this.libraryCount.textContent = `${result.count} saved design(s)`;
      this.libraryStatus.textContent = result.count
        ? "Choose a design and a scene character to apply it."
        : "No saved designs match this search. Save a character from the current scene to start the library.";
      this.updateLibraryButtons();
    } catch (error) {
      if (request !== this.libraryRequest) return;
      this.libraryCount.textContent = "Library unavailable";
      this.libraryStatus.textContent = `Could not load saved designs: ${describeError(error)}`;
      this.updateLibraryButtons();
    }
  }

  private renderLibraryTargets(): void {
    const selected = this.libraryTarget.value;
    const list = this.scene ? characters(this.scene) : [];
    this.libraryTarget.replaceChildren(
      new Option("Choose a character…", ""),
      ...list.map((character, index) =>
        new Option(
          `${character.definition.name || character.definition.id} · ${character.definition.id}`,
          String(index),
        ),
      ),
    );
    if (list.some((_character, index) => String(index) === selected)) {
      this.libraryTarget.value = selected;
    }
    this.updateLibraryButtons();
  }

  private updateLibraryButtons(): void {
    const index = Number(this.libraryTarget.value);
    const hasTarget =
      this.libraryTarget.value !== "" &&
      Number.isInteger(index) &&
      Boolean(this.scene && characters(this.scene)[index]);
    const hasDesign = this.savedCharacters.some(
      (item) => item.definition.id === this.libraryChoice.value,
    );
    this.libraryApply.disabled = !hasTarget || !hasDesign;
    this.librarySave.disabled =
      !hasTarget;
  }

  private applyLibraryCharacter(): void {
    if (!this.scene) return;
    const index = Number(this.libraryTarget.value);
    const character = characters(this.scene)[index];
    const saved = this.savedCharacters.find(
      (item) => item.definition.id === this.libraryChoice.value,
    );
    if (!character || !saved) return;
    const actorId = character.definition.id;
    const actorName = character.definition.name;
    character.definition = {
      ...copy(saved.definition),
      id: actorId,
      name: actorName,
    } as CharacterDefinition;
    this.markCharacterDirty(
      this.scene.id,
      `Applied “${saved.definition.name}” to ${actorName}. The story character ID and name are unchanged; save the scene layout to persist the design.`,
    );
    this.libraryStatus.textContent =
      `Applied “${saved.definition.name}” to ${actorName}. Save the scene layout to persist the design.`;
    this.renderPlacements();
    void this.render();
  }

  private async saveLibraryCharacter(): Promise<void> {
    if (!this.scene) return;
    const index = Number(this.libraryTarget.value);
    const character = characters(this.scene)[index];
    if (!character) return;
    this.librarySave.disabled = true;
    this.libraryStatus.textContent = "Saving a new reusable design…";
    try {
      const definition = copy(character.definition) as CharacterDefinition;
      const randomId = Array.from(
        crypto.getRandomValues(new Uint8Array(16)),
        (byte) => byte.toString(16).padStart(2, "0"),
      ).join("");
      definition.id = `design_${randomId}`;
      const stored = await this.api.createLibraryCharacter(definition);
      this.librarySearch.value = "";
      await this.loadLibraryCharacters();
      this.libraryChoice.value = stored.definition.id;
      this.updateLibraryButtons();
      this.libraryStatus.textContent =
        `Saved “${stored.definition.name}” as a reusable design. The scene itself was not changed.`;
    } catch (error) {
      this.libraryStatus.textContent = `Could not save design: ${describeError(error)}`;
    } finally {
      this.updateLibraryButtons();
    }
  }

  private async loadSceneTemplates(): Promise<void> {
    const request = ++this.templateRequest;
    this.templateStatus.textContent = "Loading reusable scene templates…";
    try {
      const result = await this.api.listSceneTemplates(this.templateSearch.value);
      if (request !== this.templateRequest) return;
      this.savedSceneTemplates = result.templates;
      this.templateChoice.replaceChildren(
        new Option("Choose a template…", ""),
        ...this.savedSceneTemplates.map(
          (item) => new Option(
            `${item.definition.name} · ${item.definition.id}`,
            item.definition.id,
          ),
        ),
      );
      this.templateCount.textContent = `${result.count} saved scene template(s)`;
      this.templateStatus.textContent = result.count
        ? "Choose a template and a story scene to apply its layout."
        : "No scene templates match this search. Create one in Scene Template Designer.";
      this.updateSceneTemplateButtons();
    } catch (error) {
      if (request !== this.templateRequest) return;
      this.templateCount.textContent = "Scene template library unavailable";
      this.templateStatus.textContent =
        `Could not load scene templates: ${describeError(error)}`;
      this.updateSceneTemplateButtons();
    }
  }

  private updateSceneTemplateButtons(): void {
    const selected = this.savedSceneTemplates.some(
      (item) => item.definition.id === this.templateChoice.value,
    );
    this.templateApply.disabled =
      !selected || !this.scene;
  }

  private applySceneTemplate(): void {
    if (!this.scene) return;
    const stored = this.savedSceneTemplates.find(
      (item) => item.definition.id === this.templateChoice.value,
    );
    if (!stored) return;
    const template = stored.definition.scene;
    const storyCharacters = characters(this.scene);
    const templateCharacters = Array.isArray(template.characters)
      ? template.characters
      : [];
    const matchingCharacters = templateCharacters.filter((templateCharacter) =>
      storyCharacters.some(
        (storyCharacter) =>
          storyCharacter.definition.id === templateCharacter.definition.id,
      ),
    );
    const skippedTemplateCharacters = templateCharacters.length - matchingCharacters.length;
    const unchangedStoryCharacters = storyCharacters.length - matchingCharacters.length;
    const message = [
      `Apply “${stored.definition.name}” to “${this.scene.title}”?`,
      "This replaces the scene's environment layers, loose props, canvas size, and camera settings.",
      `It copies placement only for ${matchingCharacters.length} matching story character(s).`,
      `${unchangedStoryCharacters} unmatched story character(s) keep their current placement.`,
      `${skippedTemplateCharacters} template character(s) without a matching story ID are skipped.`,
      "Story character definitions, rigs, authored dialogue, and project approval status are not changed.",
      "Saved CharAI identities, horizontal placements, and selected performances are preserved.",
    ].join("\n\n");
    if (!window.confirm(message)) return;

    for (const templateCharacter of matchingCharacters) {
      const storyCharacter = storyCharacters.find(
        (item) => item.definition.id === templateCharacter.definition.id,
      );
      if (!storyCharacter) continue;
      storyCharacter.position = copy(templateCharacter.position);
      if (templateCharacter.facing) {
        storyCharacter.facing = templateCharacter.facing;
      }
      storyCharacter.z_index = templateCharacter.z_index;
      if (typeof templateCharacter.mouth_open === "number") {
        storyCharacter.mouth_open = templateCharacter.mouth_open;
      }
      if (typeof templateCharacter.mouth_round === "number") {
        storyCharacter.mouth_round = templateCharacter.mouth_round;
      }
      if (typeof templateCharacter.mouth_width === "number") {
        storyCharacter.mouth_width = templateCharacter.mouth_width;
      }
    }

    const scene = this.scene;
    const targetScene = scene as Record<string, unknown>;
    const templateScene = template as Record<string, unknown>;
    for (const key of [
      "width",
      "height",
      "background_color",
      "ground_y",
      "ground_color",
      "camera_x",
      "camera_y",
      "camera_zoom",
      "camera_mode",
      "camera_padding",
      "camera_min_zoom",
      "camera_max_zoom",
      "environment_layers",
      "loose_props",
    ] as const) {
      if (key in templateScene) {
        targetScene[key] = copy(templateScene[key]);
      }
    }

    this.markCharacterDirty(
      scene.id,
      `Applied “${stored.definition.name}”: ${matchingCharacters.length} character placement(s) matched; ${skippedTemplateCharacters} template actor(s) skipped. Save scene layout to persist.`,
    );
    this.templateStatus.textContent =
      `Applied “${stored.definition.name}”. Character definitions and rigs were preserved. Save the scene layout to persist.`;
    this.renderPlacements();
    void this.render();
  }

  private async loadImageAssets(): Promise<void> {
    const request = ++this.assetRequest;
    this.propAssetCount.textContent = "Loading image assets…";
    try {
      const result = await this.api.listAssets(this.propAssetSearch.value);
      if (request !== this.assetRequest) return;
      this.assetRecords = result.assets;
      this.propAssetChoice.replaceChildren(
        new Option("Choose an image asset…", ""),
        ...result.assets.map((asset) => new Option(
          `${asset.name} · ${asset.width}×${asset.height} · ${asset.id}`,
          asset.id,
        )),
      );
      this.propAssetCount.textContent = `${result.count} image asset(s)`;
      this.propStatus.textContent = result.count
        ? "Choose an asset to fill its ID, name, and natural dimensions."
        : "No image assets match. Upload one in Asset Library first.";
    } catch (error) {
      if (request !== this.assetRequest) return;
      this.propAssetCount.textContent = "Asset Library unavailable";
      this.propStatus.textContent = `Could not load image assets: ${describeError(error)}`;
    }
  }

  private selectImageAsset(): void {
    const asset = this.assetRecords.find((item) => item.id === this.propAssetChoice.value);
    if (!asset) return;
    this.propAssetId.value = asset.id;
    this.propName.value = asset.name;
    this.propWidth.value = String(asset.width);
    this.propHeight.value = String(asset.height);
    this.propStatus.textContent = `${asset.name} · ${asset.license.license_name}${asset.license.attribution ? ` · ${asset.license.attribution}` : ""}`;
  }

  private async addAssetProp(): Promise<void> {
    if (!this.scene) {
      this.propStatus.textContent = "Choose a project scene first.";
      return;
    }
    const assetId = this.propAssetId.value.trim();
    const name = this.propName.value.trim();
    const width = Number(this.propWidth.value);
    const height = Number(this.propHeight.value);
    const x = Number(this.propX.value);
    const y = Number(this.propY.value);
    const angle = Number(this.propAngle.value);
    const zIndex = Number(this.propZ.value);
    if (!/^[a-zA-Z0-9_-]{1,80}$/.test(assetId) || !name) {
      this.propStatus.textContent = "Enter a valid image asset ID and prop name.";
      return;
    }
    if (![width, height, x, y, angle, zIndex].every(Number.isFinite) ||
        width <= 0 || height <= 0 || !Number.isInteger(zIndex)) {
      this.propStatus.textContent = "Enter valid dimensions, position, angle, and integer layer order.";
      return;
    }
    this.propAdd.disabled = true;
    this.propStatus.textContent = "Registering the reusable prop…";
    try {
      const randomId = Array.from(
        crypto.getRandomValues(new Uint8Array(12)),
        (byte) => byte.toString(16).padStart(2, "0"),
      ).join("");
      const definition: PropDefinition = {
        id: `asset_prop_${randomId}`,
        name,
        width,
        height,
        color: this.propColor.value,
        material: "generic",
        asset_id: assetId,
      };
      const saved = await this.api.createLibraryProp(definition);
      const scene = this.scene;
      const looseProps = Array.isArray(scene.loose_props) ? scene.loose_props : [];
      looseProps.push({
        definition: copy(saved.definition),
        position: { x, y },
        angle_degrees: angle,
        z_index: zIndex,
      });
      scene.loose_props = looseProps;
      this.markCharacterDirty(
        scene.id,
        `Added “${name}” as an independent scene prop. Render and save the scene layout to persist its placement.`,
      );
      this.propStatus.textContent =
        `Added “${name}” to the scene. Its reusable definition is saved; its placement is local until you save the scene layout.`;
      await this.render();
    } catch (error) {
      this.propStatus.textContent = `Could not add scene prop: ${describeError(error)}`;
    } finally {
      this.propAdd.disabled = false;
    }
  }

  private mountSavedPropPicker(): void {
    const panel = document.createElement("section");
    panel.className = "panel";
    panel.id = "scene-saved-props";
    const heading = document.createElement("h2");
    heading.textContent = "Reuse a saved prop";
    const description = document.createElement("p");
    description.className = "muted";
    description.textContent =
      "Place an existing reusable prop in this scene without creating another library definition.";
    const controls = document.createElement("div");
    controls.className = "library-controls";
    const selectLabel = document.createElement("label");
    selectLabel.textContent = "Saved prop";
    const choice = document.createElement("select");
    choice.setAttribute("aria-label", "Saved prop");
    choice.append(new Option("Loading saved props…", ""));
    selectLabel.append(choice);
    const makeNumberField = (label: string, value: string): HTMLInputElement => {
      const wrapper = document.createElement("label");
      wrapper.textContent = label;
      const input = document.createElement("input");
      input.type = "number";
      input.value = value;
      input.step = "any";
      wrapper.append(input);
      controls.append(wrapper);
      return input;
    };
    controls.append(selectLabel);
    const x = makeNumberField("X position", "640");
    const y = makeNumberField("Y position", "520");
    const angle = makeNumberField("Rotation (degrees)", "0");
    const z = makeNumberField("Layer order", "5");
    const add = document.createElement("button");
    add.type = "button";
    add.textContent = "Place saved prop";
    add.disabled = true;
    controls.append(add);
    const status = document.createElement("p");
    status.className = "muted";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    status.textContent = "Loading reusable prop definitions…";
    panel.append(heading, description, controls, status);
    this.root.querySelector("#scene-asset-props")?.before(panel);
    let saved: StoredProp[] = [];
    let request = 0;
    const refresh = async (): Promise<void> => {
      const current = ++request;
      status.textContent = "Loading reusable prop definitions…";
      try {
        const result = await this.api.listLibraryProps();
        if (current !== request) return;
        saved = result.props;
        choice.replaceChildren(
          new Option("Choose a saved prop…", ""),
          ...saved.map((item) => new Option(
            `${item.definition.name} · ${item.definition.id}`,
            item.definition.id,
          )),
        );
        status.textContent = result.count
          ? `${result.count} reusable prop(s) available.`
          : "No saved props yet. Add an image asset below to create the first one.";
        add.disabled = !saved.length;
      } catch (error) {
        if (current !== request) return;
        choice.replaceChildren(new Option("Saved props unavailable", ""));
        status.textContent = `Could not load saved props: ${describeError(error)}`;
        add.disabled = true;
      }
    };
    choice.addEventListener("change", () => {
      add.disabled = !saved.some((item) => item.definition.id === choice.value);
    });
    add.addEventListener("click", () => {
      if (!this.scene) {
        status.textContent = "Choose a project scene first.";
        return;
      }
      const item = saved.find((entry) => entry.definition.id === choice.value);
      const px = Number(x.value);
      const py = Number(y.value);
      const rotation = Number(angle.value);
      const layer = Number(z.value);
      if (!item) return;
      if (![px, py, rotation, layer].every(Number.isFinite) || !Number.isInteger(layer)) {
        status.textContent = "Enter valid positions, rotation, and an integer layer order.";
        return;
      }
      const scene = this.scene;
      const looseProps = Array.isArray(scene.loose_props) ? scene.loose_props : [];
      looseProps.push({
        definition: copy(item.definition),
        position: { x: px, y: py },
        angle_degrees: rotation,
        z_index: layer,
      });
      scene.loose_props = looseProps;
      this.markCharacterDirty(
        scene.id,
        `Placed saved prop “${item.definition.name}”. Save the scene layout to persist its placement.`,
      );
      status.textContent =
        `Placed “${item.definition.name}”. The existing library definition was reused; only this scene placement is new.`;
      void this.render();
    });
    void refresh();
  }

  private async loadProjects(): Promise<void> {
    this.say("Loading story projects…");
    try {
      const result = await this.api.listProjects({ limit: 100 });
      this.projects.replaceChildren(
        new Option("Choose a project…", ""),
        ...result.projects.map((project) =>
          new Option(`${String(project.brief.title || project.story_id)} · ${project.story_id}`, project.story_id),
        ),
      );
      this.say(result.projects.length
        ? `Loaded ${result.projects.length} story projects.`
        : "No saved story projects found.");
    } catch (error) {
      this.say(`Could not load projects: ${describeError(error)}`, "error");
    }
  }

  private async loadProject(storyId: string): Promise<void> {
    const request = ++this.projectRequest;
    ++this.sceneRequest;
    this.project = null;
    this.scene = null;
    this.updateSceneTemplateButtons();
    this.compositions = {};
    this.sceneList = [];
    this.dirtySceneIds.clear();
    this.scenes.disabled = false;
    this.clearPreview();
    this.placements.replaceChildren();
    this.scenes.replaceChildren(new Option("Choose a scene…", ""));
    this.saveButton.disabled = true;
    if (!storyId) return this.say("Choose a story project.");
    this.say("Loading project and scene compositions…");
    try {
      const [project, snapshot] = await Promise.all([
        this.api.getProject(storyId),
        this.api.getSceneCompositions(storyId),
      ]);
      if (request !== this.projectRequest) return;
      this.project = project;
      this.version = snapshot.version;
      this.compositions = copy(snapshot.scene_requests);
      this.sceneList = scenesOf(project);
      this.scenes.replaceChildren(
        new Option("Choose a scene…", ""),
        ...this.sceneList.map((scene) => new Option(scene.title, scene.scene_id)),
      );
      this.versionLabel.textContent = `Saved composition v${this.version}`;
      this.saveButton.disabled = !this.sceneList.length;
      this.say(this.sceneList.length
        ? `Loaded ${this.sceneList.length} scenes. Choose one to edit.`
        : "This project has no scenes.");
      const firstScene = this.sceneList[0];
      if (firstScene) await this.selectScene(firstScene.scene_id);
    } catch (error) {
      if (request === this.projectRequest) this.say(`Could not load project: ${describeError(error)}`, "error");
    }
  }

  private async selectScene(sceneId: string): Promise<void> {
    if (!this.project || !sceneId) return;
    const request = ++this.sceneRequest;
    if (this.scene && this.dirtySceneIds.has(this.scene.id)) {
      this.compositions[this.scene.id] = copy(this.scene);
    }
    const summary = this.sceneList.find((item) => item.scene_id === sceneId);
    if (!summary) return;
    this.scene = null;
    this.updateSceneTemplateButtons();
    this.clearPreview();
    this.placements.replaceChildren();
    this.say(`Loading ${summary.title}…`);
    try {
      const saved = this.compositions[sceneId];
      const loaded = saved ? copy(saved) : await this.api.getSceneStarter();
      if (request !== this.sceneRequest) return;
      this.scene = { ...loaded, id: sceneId, title: summary.title };
      this.renderPlacements();
      await this.render(request);
    } catch (error) {
      if (request === this.sceneRequest) this.say(`Could not load scene: ${describeError(error)}`, "error");
    }
  }

  private markCharacterDirty(sceneId: string, message: string): void {
    this.dirtySceneIds.add(sceneId);
    this.previewRequest += 1;
    this.saveButton.disabled = false;
    this.say(message);
  }

  private renderPlacements(): void {
    if (!this.scene) return;
    this.placements.replaceChildren();
    const sceneId = this.scene.id;
    const list = characters(this.scene);
    const charaiList = charaiCharacters(this.scene);
    this.renderLibraryTargets();
    this.updateSceneTemplateButtons();
    if (!list.length && !charaiList.length) {
      const empty = document.createElement("p");
      empty.textContent = "No characters in this composition.";
      this.placements.append(empty);
      return;
    }
    list.forEach((character, index) => {
      const fieldset = document.createElement("fieldset");
      fieldset.className = "character-card";
      fieldset.dataset.characterIndex = String(index);
      const legend = document.createElement("legend");
      legend.textContent = character.definition.name || character.definition.id;
      const grid = document.createElement("div");
      grid.className = "placement-grid";
      for (const [axis, label] of [["x", "X position"], ["y", "Y position"], ["z_index", "Layer order"]] as const) {
        const wrapper = document.createElement("label");
        wrapper.textContent = label;
        const input = document.createElement("input");
        input.type = "number";
        input.step = "1";
        input.dataset.axis = axis;
        input.value = String(axis === "z_index" ? character.z_index : character.position[axis]);
        input.addEventListener("change", () => {
          const value = Number(input.value);
          if (!Number.isFinite(value)) return;
          if (axis === "z_index") character.z_index = value;
          else character.position[axis] = value;
          this.dirtySceneIds.add(sceneId);
          this.previewRequest += 1;
          this.renderHandles();
          this.saveButton.disabled = false;
          this.say("Placement changes are local. Render a preview, then save when ready.");
        });
        wrapper.append(input);
        grid.append(wrapper);
      }
      const expressionGrid = document.createElement("div");
      expressionGrid.className = "expression-grid";

      const facingLabel = document.createElement("label");
      facingLabel.textContent = "Facing";
      const facingSelect = document.createElement("select");
      facingSelect.dataset.facing = "true";
      facingSelect.append(new Option("Right", "right"), new Option("Left", "left"));
      facingSelect.value = character.facing ?? "right";
      facingSelect.addEventListener("change", () => {
        character.facing = facingSelect.value as "left" | "right";
        this.markCharacterDirty(sceneId, `${legend.textContent} now faces ${facingSelect.value}.`);
        void this.render();
      });
      facingLabel.append(facingSelect);
      expressionGrid.append(facingLabel);

      for (const [property, label, initial] of [
        ["mouth_open", "Mouth open", 0],
        ["mouth_round", "Mouth round", 0],
        ["mouth_width", "Mouth width", 0.7],
      ] as const) {
        const wrapper = document.createElement("label");
        wrapper.textContent = label;
        const input = document.createElement("input");
        input.type = "range";
        input.min = "0";
        input.max = "1";
        input.step = "0.05";
        input.dataset.expression = property;
        input.value = String(character[property] ?? initial);
        const output = document.createElement("output");
        output.textContent = Number(input.value).toFixed(2);
        input.addEventListener("input", () => {
          character[property] = Number(input.value);
          output.textContent = Number(input.value).toFixed(2);
          this.markCharacterDirty(
            sceneId,
            `${legend.textContent} expression changed. Render a preview, then save when ready.`,
          );
        });
        input.addEventListener("change", () => void this.render());
        wrapper.append(input, output);
        expressionGrid.append(wrapper);
      }

      fieldset.append(legend, grid, expressionGrid);
      this.placements.append(fieldset);
    });

    charaiList.forEach((character, index) => {
      const fieldset = document.createElement("fieldset");
      fieldset.className = "character-card charai-character-card";
      fieldset.dataset.charaiIndex = String(index);
      const legend = document.createElement("legend");
      legend.textContent = character.name || character.id;
      const grid = document.createElement("div");
      grid.className = "placement-grid";
      const xLabel = document.createElement("label");
      xLabel.textContent = "X position";
      const xInput = document.createElement("input");
      xInput.type = "number";
      xInput.step = "1";
      xInput.dataset.charaiAxis = "x";
      xInput.value = String(character.x);
      xInput.addEventListener("change", () => {
        const value = Number(xInput.value);
        if (!Number.isFinite(value)) return;
        character.x = Math.min(this.scene?.width ?? 7680, Math.max(0, value));
        xInput.value = String(character.x);
        this.markCharacterDirty(sceneId, `${legend.textContent} moved to X=${character.x}.`);
        this.renderHandles();
        void this.render();
      });
      xLabel.append(xInput);
      grid.append(xLabel);

      const actionLabel = document.createElement("label");
      actionLabel.textContent = "Performance";
      const actionSelect = document.createElement("select");
      if (character.form === "puppet") {
        actionSelect.append(
          new Option("Default / stand", ""),
          new Option("Trot left", "trot-left"),
          new Option("Trot right", "trot-right"),
          new Option("Jump", "jump()"),
        );
        const match = character.action?.match(/^trot\(to=(-?\d+(?:\.\d+)?)\)$/);
        actionSelect.value = match
          ? Number(match[1]) < character.x ? "trot-left" : "trot-right"
          : character.action || "";
      } else {
        actionSelect.append(
          new Option("Default / stand", ""),
          new Option("Wave", "hi()"),
          new Option("Walk", "walk()"),
          new Option("Run", "run()"),
          new Option("Jump", "jump()"),
          new Option("Clap", "clap()"),
          new Option("Bow", "bow()"),
          new Option("Dance", "dance()"),
        );
        actionSelect.value = character.action || "";
      }
      actionSelect.addEventListener("change", () => {
        if (character.form === "puppet" && actionSelect.value.startsWith("trot-")) {
          const direction = actionSelect.value === "trot-left" ? -1 : 1;
          const target = Math.min(
            7680,
            Math.max(0, character.x + direction * 160),
          );
          character.action = `trot(to=${target})`;
        } else {
          character.action = actionSelect.value || null;
        }
        this.markCharacterDirty(
          sceneId,
          `${legend.textContent} performance updated.`,
        );
        void this.render();
      });
      actionLabel.append(actionSelect);
      grid.append(actionLabel);
      const note = document.createElement("p");
      note.className = "subtle";
      note.textContent = character.form === "puppet"
        ? "Quadruped placement uses the scene ground line; choose a gait direction."
        : "CharAI skin placement uses the scene ground line.";
      fieldset.append(legend, grid, note);
      this.placements.append(fieldset);
    });
  }

  private renderHandles(): void {
    this.handles.replaceChildren();
    if (!this.scene || !this.viewport) return;
    const sceneId = this.scene.id;
    characters(this.scene).forEach((character, index) => {
      const name = character.definition.name || character.definition.id;
      const handle = document.createElement("button");
      handle.type = "button";
      handle.className = "character-handle";
      handle.dataset.characterIndex = String(index);
      handle.textContent = name;
      handle.setAttribute("aria-label", `Move ${name} with arrow keys or drag`);
      handle.setAttribute(
        "aria-keyshortcuts",
        "ArrowLeft ArrowRight ArrowUp ArrowDown Shift+ArrowLeft Shift+ArrowRight Shift+ArrowUp Shift+ArrowDown",
      );
      this.positionHandle(handle, character.position.x, character.position.y);
      handle.addEventListener("pointerdown", (event) => {
        this.beginCharacterDrag(event, handle, character, index, sceneId);
      });
      handle.addEventListener("keydown", (event) => {
        const step = event.shiftKey ? 50 : 10;
        let deltaX = 0;
        let deltaY = 0;
        if (event.key === "ArrowLeft") deltaX = -step;
        else if (event.key === "ArrowRight") deltaX = step;
        else if (event.key === "ArrowUp") deltaY = -step;
        else if (event.key === "ArrowDown") deltaY = step;
        else return;
        event.preventDefault();
        character.position.x += deltaX;
        character.position.y += deltaY;
        // Keep keyboard nudges inside the same camera-world bounds used by drag placement.
        if (this.viewport) {
          character.position.x = Math.min(
            this.viewport.x + this.viewport.width,
            Math.max(this.viewport.x, character.position.x),
          );
          character.position.y = Math.min(
            this.viewport.y + this.viewport.height,
            Math.max(this.viewport.y, character.position.y),
          );
        }
        this.positionHandle(handle, character.position.x, character.position.y);
        const card = this.placements.querySelector<HTMLElement>(
          `[data-character-index="${index}"]`,
        );
        const xInput = card?.querySelector<HTMLInputElement>('input[data-axis="x"]');
        const yInput = card?.querySelector<HTMLInputElement>('input[data-axis="y"]');
        if (xInput) xInput.value = String(character.position.x);
        if (yInput) yInput.value = String(character.position.y);
        this.dirtySceneIds.add(sceneId);
        this.previewRequest += 1;
        this.saveButton.disabled = false;
        this.say(
          `${name} moved to ${character.position.x}, ${character.position.y}. Release the arrow key to render the updated preview.`,
        );
      });
      handle.addEventListener("keyup", (event) => {
        if (event.key.startsWith("Arrow")) void this.render();
      });
      this.handles.append(handle);
    });

    const charaiList = charaiCharacters(this.scene);
    const groundY = typeof this.scene.ground_y === "number"
      ? this.scene.ground_y
      : this.scene.height * 0.78;
    charaiList.forEach((character, index) => {
      const name = character.name || character.id;
      const handle = document.createElement("button");
      handle.type = "button";
      handle.className = "character-handle charai-character-handle";
      handle.dataset.charaiIndex = String(index);
      handle.textContent = name;
      handle.setAttribute("aria-label", `Move ${name} horizontally with arrow keys or drag`);
      handle.setAttribute("aria-keyshortcuts", "ArrowLeft ArrowRight Shift+ArrowLeft Shift+ArrowRight");
      this.positionHandle(handle, character.x, groundY);
      handle.addEventListener("pointerdown", (event) => {
        this.beginCharAiDrag(event, handle, character, index, sceneId, groundY);
      });
      handle.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
        event.preventDefault();
        const step = event.shiftKey ? 50 : 10;
        const delta = event.key === "ArrowLeft" ? -step : step;
        character.x = Math.min(this.scene?.width ?? 7680, Math.max(0, character.x + delta));
        this.positionHandle(handle, character.x, groundY);
        const card = this.placements.querySelector<HTMLElement>(
          `[data-charai-index="${index}"]`,
        );
        const xInput = card?.querySelector<HTMLInputElement>('input[data-charai-axis="x"]');
        if (xInput) xInput.value = String(character.x);
        this.dirtySceneIds.add(sceneId);
        this.previewRequest += 1;
        this.saveButton.disabled = false;
        this.say(`${name} moved to X=${character.x}. Release the arrow key to render the updated preview.`);
      });
      handle.addEventListener("keyup", (event) => {
        if (event.key.startsWith("Arrow")) void this.render();
      });
      this.handles.append(handle);
    });
  }

  private positionHandle(handle: HTMLButtonElement, x: number, y: number): void {
    if (!this.viewport) return;
    const left = ((x - this.viewport.x) / this.viewport.width) * 100;
    const top = ((y - this.viewport.y) / this.viewport.height) * 100;
    handle.style.left = `${Math.min(100, Math.max(0, left))}%`;
    handle.style.top = `${Math.min(100, Math.max(0, top))}%`;
  }

  private beginCharacterDrag(
    event: PointerEvent,
    handle: HTMLButtonElement,
    character: SceneCharacterComposition,
    index: number,
    sceneId: string,
  ): void {
    if (event.button !== 0 || !this.viewport || !this.scene || this.scene.id !== sceneId) return;
    event.preventDefault();
    const pointerId = event.pointerId;
    const bounds = this.stage.getBoundingClientRect();
    const viewport = { ...this.viewport };
    const onMove = (moveEvent: PointerEvent): void => {
      if (
        moveEvent.pointerId !== pointerId ||
        !this.scene ||
        this.scene.id !== sceneId ||
        bounds.width <= 0 ||
        bounds.height <= 0
      ) return;
      const horizontal = Math.min(1, Math.max(0, (moveEvent.clientX - bounds.left) / bounds.width));
      const vertical = Math.min(1, Math.max(0, (moveEvent.clientY - bounds.top) / bounds.height));
      character.position.x = Math.round(viewport.x + horizontal * viewport.width);
      character.position.y = Math.round(viewport.y + vertical * viewport.height);
      this.positionHandle(handle, character.position.x, character.position.y);
      const card = this.placements.querySelector<HTMLElement>(
        `[data-character-index="${index}"]`,
      );
      const xInput = card?.querySelector<HTMLInputElement>('input[data-axis="x"]');
      const yInput = card?.querySelector<HTMLInputElement>('input[data-axis="y"]');
      if (xInput) xInput.value = String(character.position.x);
      if (yInput) yInput.value = String(character.position.y);
      this.dirtySceneIds.add(sceneId);
      this.previewRequest += 1;
      this.saveButton.disabled = false;
      this.say(`Moving ${character.definition.name || character.definition.id} · ${character.position.x}, ${character.position.y}. Release to render the updated preview.`);
    };

    const onEnd = (endEvent: PointerEvent): void => {
      if (endEvent.pointerId !== pointerId) return;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onEnd);
      window.removeEventListener("pointercancel", onEnd);
      if (this.scene?.id === sceneId) void this.render();
    };

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onEnd);
    window.addEventListener("pointercancel", onEnd);
  }

  private beginCharAiDrag(
    event: PointerEvent,
    handle: HTMLButtonElement,
    character: CharAISceneCharacterComposition,
    index: number,
    sceneId: string,
    groundY: number,
  ): void {
    if (event.button !== 0 || !this.viewport || !this.scene || this.scene.id !== sceneId) return;
    event.preventDefault();
    const pointerId = event.pointerId;
    const bounds = this.stage.getBoundingClientRect();
    const viewport = { ...this.viewport };
    const onMove = (moveEvent: PointerEvent): void => {
      if (
        moveEvent.pointerId !== pointerId ||
        !this.scene ||
        this.scene.id !== sceneId ||
        bounds.width <= 0
      ) return;
      const horizontal = Math.min(
        1,
        Math.max(0, (moveEvent.clientX - bounds.left) / bounds.width),
      );
      character.x = Math.min(
        this.scene.width,
        Math.max(0, Math.round(viewport.x + horizontal * viewport.width)),
      );
      this.positionHandle(handle, character.x, groundY);
      const card = this.placements.querySelector<HTMLElement>(
        `[data-charai-index="${index}"]`,
      );
      const xInput = card?.querySelector<HTMLInputElement>('input[data-charai-axis="x"]');
      if (xInput) xInput.value = String(character.x);
      this.dirtySceneIds.add(sceneId);
      this.previewRequest += 1;
      this.saveButton.disabled = false;
      this.say(`Moving ${character.name || character.id} · X=${character.x}. Release to render the updated preview.`);
    };

    const onEnd = (endEvent: PointerEvent): void => {
      if (endEvent.pointerId !== pointerId) return;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onEnd);
      window.removeEventListener("pointercancel", onEnd);
      if (this.scene?.id === sceneId) void this.render();
    };

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onEnd);
    window.addEventListener("pointercancel", onEnd);
  }

  private async render(request = this.sceneRequest): Promise<void> {
    if (!this.scene) return;
    const focusedElement = document.activeElement;
    const focusedHandleIndex =
      focusedElement instanceof HTMLElement && this.handles.contains(focusedElement)
        ? focusedElement.dataset.characterIndex
        : undefined;
    const focusedCharAiIndex =
      focusedElement instanceof HTMLElement && this.handles.contains(focusedElement)
        ? focusedElement.dataset.charaiIndex
        : undefined;
    const previewRequest = ++this.previewRequest;
    const scene = copy(this.scene);
    this.say(`Rendering ${scene.title}…`);
    try {
      const result = await this.api.previewScene(scene);
      if (
        request !== this.sceneRequest ||
        previewRequest !== this.previewRequest ||
        this.scene?.id !== scene.id
      ) return;
      this.clearPreview();
      this.previewUrl = URL.createObjectURL(new Blob([result.svg], { type: "image/svg+xml" }));
      this.viewport = result.camera_viewport;
      this.stage.style.aspectRatio = `${scene.width} / ${scene.height}`;
      this.preview.src = this.previewUrl;
      this.preview.hidden = false;
      this.renderHandles();
      if (focusedHandleIndex !== undefined) {
        this.handles
          .querySelector<HTMLButtonElement>(
            'button[data-character-index="' + focusedHandleIndex + '"]',
          )
          ?.focus();
      } else if (focusedCharAiIndex !== undefined) {
        this.handles
          .querySelector<HTMLButtonElement>(
            'button[data-charai-index="' + focusedCharAiIndex + '"]',
          )
          ?.focus();
      }
      const totalCharacters = characters(scene).length + charaiCharacters(scene).length;
      this.say(`${scene.title} preview ready · ${totalCharacters} characters. Drag a marker to reposition a character.`, "success");
    } catch (error) {
      if (request === this.sceneRequest && previewRequest === this.previewRequest) {
        this.say(`Preview failed: ${describeError(error)}`, "error");
      }
    }
  }

  private async reset(): Promise<void> {
    const current = this.scene;
    if (!current) return;
    const request = ++this.sceneRequest;
    this.say("Restoring starter composition locally…");
    try {
      const starter = await this.api.getSceneStarter();
      if (request !== this.sceneRequest || !this.scene) return;
      this.scene = { ...starter, id: current.id, title: current.title };
      this.dirtySceneIds.add(current.id);
      this.saveButton.disabled = false;
      this.renderPlacements();
      await this.render(request);
      this.say("Starter composition restored locally. Save to persist the reset.");
    } catch (error) {
      if (request === this.sceneRequest) this.say(`Reset failed: ${describeError(error)}`, "error");
    }
  }

  private async save(): Promise<void> {
    if (!this.project || !this.scene) return;
    this.compositions[this.scene.id] = copy(this.scene);
    const request = ++this.projectRequest;
    this.scenes.disabled = true;
    this.placements.querySelectorAll("input").forEach((input) => {
      input.disabled = true;
    });
    this.saveButton.disabled = true;
    this.say("Saving with optimistic version check…");
    try {
      const result = await this.api.saveSceneCompositions(this.project.story_id, {
        scene_requests: this.compositions,
        expected_version: this.version,
        updated_by: "typescript-scene-studio",
      });
      if (request !== this.projectRequest) return;
      this.version = result.version;
      this.compositions = copy(result.scene_requests);
      this.dirtySceneIds.clear();
      this.scenes.disabled = false;
      this.placements.querySelectorAll("input").forEach((input) => {
        input.disabled = false;
      });
      this.versionLabel.textContent = `Saved composition v${this.version}`;
      this.say(`Saved ${Object.keys(this.compositions).length} scene composition(s) · version ${this.version}.`, "success");
    } catch (error) {
      if (request !== this.projectRequest) return;
      this.scenes.disabled = false;
      this.placements.querySelectorAll("input").forEach((input) => {
        input.disabled = false;
      });
      this.say(`Save failed: ${describeError(error)}`, "error");
      this.saveButton.disabled = false;
    }
  }
}

const root = document.querySelector<HTMLElement>("#scene-studio");
if (root) new SceneStudio(root).mount();
