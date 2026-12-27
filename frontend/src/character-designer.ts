import { StoryRigApi, StoryRigApiError } from "./api.js";
import type { CharacterDefinition, StoredCharacter } from "./types.js";

const one = <T extends HTMLElement>(selector: string): T => {
  const element = document.querySelector<T>(selector);
  if (!element) throw new Error(`Character Designer is missing ${selector}.`);
  return element;
};

const fields = {
  id: one<HTMLInputElement>("#design-id"),
  name: one<HTMLInputElement>("#name"),
  head_radius: one<HTMLInputElement>("#head-radius"),
  face_shape: one<HTMLSelectElement>("#face-shape"),
  torso_width: one<HTMLInputElement>("#torso-width"),
  torso_height: one<HTMLInputElement>("#torso-height"),
  skin_color: one<HTMLInputElement>("#skin-color"),
  outline_color: one<HTMLInputElement>("#outline-color"),
  hair_style: one<HTMLSelectElement>("#hair-style"),
  hair_color: one<HTMLInputElement>("#hair-color"),
  eye_color: one<HTMLInputElement>("#eye-color"),
  clothing_style: one<HTMLSelectElement>("#clothing-style"),
  clothing_color: one<HTMLInputElement>("#clothing-color"),
  clothing_accent_color: one<HTMLInputElement>("#clothing-accent-color"),
  shape: one<HTMLSelectElement>("#shape"),
  asset_id: one<HTMLInputElement>("#asset-id"),
};

class CharacterDesigner {
  private readonly api = new StoryRigApi();
  private readonly list = one<HTMLDivElement>("#design-list");
  private readonly search = one<HTMLInputElement>("#search");
  private readonly libraryStatus = one<HTMLParagraphElement>("#library-status");
  private readonly status = one<HTMLParagraphElement>("#status");
  private readonly saveButton = one<HTMLButtonElement>("#save-button");
  private readonly version = one<HTMLSpanElement>("#version");
  private readonly editorTitle = one<HTMLHeadingElement>("#editor-title");
  private selectedId: string | null = null;
  private selectedVersion: number | null = null;
  private characters: StoredCharacter[] = [];
  private request = 0;

  mount(): void {
    one<HTMLButtonElement>("#search-button").addEventListener("click", () => void this.load());
    this.search.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.load();
      }
    });
    one<HTMLButtonElement>("#new-button").addEventListener("click", () => this.newDesign());
    one<HTMLButtonElement>("#reset-button").addEventListener("click", () => this.resetCurrent());
    one<HTMLFormElement>("#design-form").addEventListener("submit", (event) => {
      event.preventDefault();
      void this.save();
    });
    for (const field of Object.values(fields)) {
      field.addEventListener("input", () => this.updatePreview());
      field.addEventListener("change", () => this.updatePreview());
    }
    void this.load();
    this.updatePreview();
  }

  private async load(): Promise<void> {
    const request = ++this.request;
    this.libraryStatus.textContent = "Loading character designs…";
    try {
      const result = await this.api.listLibraryCharacters(this.search.value);
      if (request !== this.request) return;
      this.characters = result.characters;
      this.list.replaceChildren();
      if (!this.characters.length) {
        const empty = document.createElement("p");
        empty.className = "muted";
        empty.textContent = "No saved designs match this search. Create a new design to begin.";
        this.list.append(empty);
      }
      for (const stored of this.characters) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "design-option";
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
      this.libraryStatus.textContent = `${result.count} saved design(s)`;
    } catch (error) {
      if (request !== this.request) return;
      this.libraryStatus.textContent = `Could not load character designs: ${this.describe(error)}`;
    }
  }

  private select(stored: StoredCharacter): void {
    this.selectedId = stored.definition.id;
    this.selectedVersion = stored.version;
    this.populate(stored.definition);
    fields.id.readOnly = true;
    this.editorTitle.textContent = `Edit ${stored.definition.name}`;
    this.version.textContent = `Saved version ${stored.version}`;
    this.saveButton.textContent = "Save changes";
    this.status.dataset.kind = "";
    this.status.textContent = "Changes are local until you save this design.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      const selected = button.querySelector("span")?.textContent?.endsWith(stored.definition.id);
      button.setAttribute("aria-pressed", String(Boolean(selected)));
    }
  }

  private newDesign(): void {
    this.selectedId = null;
    this.selectedVersion = null;
    this.resetFields();
    fields.id.readOnly = false;
    this.editorTitle.textContent = "New character design";
    this.version.textContent = "Not saved";
    this.saveButton.textContent = "Create design";
    this.status.dataset.kind = "";
    this.status.textContent = "Create a new reusable design independent of a story scene.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      button.setAttribute("aria-pressed", "false");
    }
  }

  private resetCurrent(): void {
    const selected = this.characters.find(
      (item) => item.definition.id === this.selectedId,
    );
    if (selected) {
      this.populate(selected.definition);
      this.status.dataset.kind = "";
      this.status.textContent = "Restored the last saved version in the editor.";
      return;
    }
    this.resetFields();
    this.status.dataset.kind = "";
    this.status.textContent = "Cleared the new-design form.";
  }

  private resetFields(): void {
    fields.id.value = "";
    fields.name.value = "";
    fields.head_radius.value = "24";
    fields.face_shape.value = "round";
    fields.torso_width.value = "42";
    fields.torso_height.value = "58";
    fields.skin_color.value = "#E8B98A";
    fields.outline_color.value = "#20242B";
    fields.hair_style.value = "short";
    fields.hair_color.value = "#382820";
    fields.eye_color.value = "#20242B";
    fields.clothing_style.value = "tunic";
    fields.clothing_color.value = "#477DB8";
    fields.clothing_accent_color.value = "#F0C75E";
    fields.shape.value = "geometric";
    fields.asset_id.value = "";
    this.updatePreview();
  }

  private populate(definition: CharacterDefinition): void {
    fields.id.value = definition.id;
    fields.name.value = definition.name;
    fields.head_radius.value = String(definition.head_radius ?? 24);
    fields.face_shape.value = String(definition.face_shape ?? "round");
    fields.torso_width.value = String(definition.torso_width ?? 42);
    fields.torso_height.value = String(definition.torso_height ?? 58);
    fields.skin_color.value = String(definition.skin_color ?? "#E8B98A");
    fields.outline_color.value = String(definition.outline_color ?? "#20242B");
    fields.hair_style.value = String(definition.hair_style ?? "short");
    fields.hair_color.value = String(definition.hair_color ?? "#382820");
    fields.eye_color.value = String(definition.eye_color ?? "#20242B");
    fields.clothing_style.value = String(definition.clothing_style ?? "tunic");
    fields.clothing_color.value = String(definition.clothing_color ?? "#477DB8");
    fields.clothing_accent_color.value = String(definition.clothing_accent_color ?? "#F0C75E");
    fields.shape.value = String(definition.shape ?? "geometric");
    fields.asset_id.value = String(definition.asset_id ?? "");
    this.updatePreview();
  }

  private definition(): CharacterDefinition {
    const definition: CharacterDefinition = {
      id: fields.id.value.trim(),
      name: fields.name.value.trim(),
      head_radius: Number(fields.head_radius.value),
      face_shape: fields.face_shape.value,
      torso_width: Number(fields.torso_width.value),
      torso_height: Number(fields.torso_height.value),
      skin_color: fields.skin_color.value,
      outline_color: fields.outline_color.value,
      hair_style: fields.hair_style.value,
      hair_color: fields.hair_color.value,
      eye_color: fields.eye_color.value,
      clothing_style: fields.clothing_style.value,
      clothing_color: fields.clothing_color.value,
      clothing_accent_color: fields.clothing_accent_color.value,
      shape: fields.shape.value,
    };
    if (fields.asset_id.value.trim()) definition.asset_id = fields.asset_id.value.trim();
    return definition;
  }

  private async save(): Promise<void> {
    if (!one<HTMLFormElement>("#design-form").reportValidity()) return;
    const definition = this.definition();
    this.saveButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = this.selectedId ? "Saving character changes…" : "Creating character design…";
    try {
      const stored = this.selectedId && this.selectedVersion !== null
        ? await this.api.updateLibraryCharacter(this.selectedId, definition, this.selectedVersion)
        : await this.api.createLibraryCharacter(definition);
      this.selectedId = stored.definition.id;
      this.selectedVersion = stored.version;
      this.select(stored);
      this.status.dataset.kind = "success";
      this.status.textContent = `Saved ${stored.definition.name} as version ${stored.version}.`;
      await this.load();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = error instanceof StoryRigApiError && error.status === 409
        ? "This design changed elsewhere. Reload the library and select its latest version before saving again."
        : `Could not save character design: ${this.describe(error)}`;
    } finally {
      this.saveButton.disabled = false;
    }
  }

  private updatePreview(): void {
    const color = (selector: string, value: string): void => {
      const element = one<SVGElement>(selector);
      element.setAttribute("fill", value);
    };
    color("#preview-head", fields.skin_color.value);
    color("#preview-neck", fields.skin_color.value);
    color("#preview-torso", fields.clothing_color.value);
    color("#preview-hair", fields.hair_color.value);
    color("#preview-left-eye", fields.eye_color.value);
    color("#preview-right-eye", fields.eye_color.value);
    one<SVGElement>("#preview-accent").setAttribute("stroke", fields.clothing_accent_color.value);
    for (const selector of ["#preview-head", "#preview-neck", "#preview-torso"]) {
      one<SVGElement>(selector).setAttribute("stroke", fields.outline_color.value);
    }
    const radius = Math.max(10, Math.min(70, Number(fields.head_radius.value) || 24));
    const head = one<SVGElement>("#preview-head");
    head.setAttribute("rx", String(radius * (fields.face_shape.value === "square" ? 1.08 : 1)));
    head.setAttribute("ry", String(radius * (fields.face_shape.value === "oval" ? 1.25 : 1.15)));
    const torso = one<SVGPathElement>("#preview-torso");
    const halfWidth = Math.max(18, Math.min(75, Number(fields.torso_width.value) || 42));
    const torsoHeight = Math.max(35, Math.min(100, Number(fields.torso_height.value) || 58));
    torso.setAttribute("d", `M${110-halfWidth} 122 Q110 105 ${110+halfWidth} 122 L${110+halfWidth+18} ${122+torsoHeight} Q110 ${145+torsoHeight} ${110-halfWidth-18} ${122+torsoHeight} Z`);
    const hair = one<SVGPathElement>("#preview-hair");
    const hairPaths: Record<string, string> = {
      short: "M63 78 Q55 19 110 18 Q166 18 157 78 Q142 44 110 43 Q82 43 63 78Z",
      swept: "M63 78 Q53 20 112 18 Q170 16 158 63 Q130 34 88 54Z",
      curly: "M63 75 Q48 57 63 42 Q60 17 86 25 Q101 5 120 23 Q151 12 157 43 Q174 54 157 78Z",
      long: "M63 75 Q55 19 110 18 Q166 18 157 75 L166 160 L148 150 L150 78 Q110 42 70 78 L72 150 L54 160Z",
      bun: "M63 78 Q55 19 110 18 Q166 18 157 78 Q142 44 110 43 Q82 43 63 78Z M132 24 Q151 -1 166 17 Q173 34 150 42Z",
      bald: "",
    };
    hair.setAttribute("d", hairPaths[fields.hair_style.value] ?? hairPaths.short ?? "");
    hair.setAttribute("fill", fields.hair_color.value);
    hair.setAttribute("display", fields.hair_style.value === "bald" ? "none" : "inline");
    one<HTMLElement>("#preview-caption").textContent =
      `${fields.name.value.trim() || "Unnamed character"} · ${fields.hair_style.value} hair · ${fields.clothing_style.value}`;
  }

  private describe(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}

const root = document.querySelector("#character-designer");
if (root) new CharacterDesigner().mount();
