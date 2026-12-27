import { StoryRigApi, StoryRigApiError } from "./api.js";
import type { PropDefinition, SpriteMapping, StoredProp } from "./types.js";

const one = <T extends HTMLElement>(selector: string): T => {
  const element = document.querySelector<T>(selector);
  if (!element) throw new Error(`Prop Designer is missing ${selector}.`);
  return element;
};

const fields = {
  id: one<HTMLInputElement>("#prop-id"),
  name: one<HTMLInputElement>("#name"),
  width: one<HTMLInputElement>("#width"),
  height: one<HTMLInputElement>("#height"),
  color: one<HTMLInputElement>("#color"),
  material: one<HTMLSelectElement>("#material"),
  asset_id: one<HTMLInputElement>("#asset-id"),
  sprite: one<HTMLTextAreaElement>("#sprite-json"),
};

class PropDesigner {
  private readonly api = new StoryRigApi();
  private readonly list = one<HTMLDivElement>("#prop-list");
  private readonly search = one<HTMLInputElement>("#search");
  private readonly libraryStatus = one<HTMLParagraphElement>("#library-status");
  private readonly status = one<HTMLParagraphElement>("#status");
  private readonly saveButton = one<HTMLButtonElement>("#save-button");
  private readonly deleteButton = one<HTMLButtonElement>("#delete-button");
  private readonly version = one<HTMLSpanElement>("#version");
  private readonly editorTitle = one<HTMLHeadingElement>("#editor-title");
  private selectedId: string | null = null;
  private selectedVersion: number | null = null;
  private props: StoredProp[] = [];
  private request = 0;

  mount(): void {
    one<HTMLButtonElement>("#search-button").addEventListener("click", () => void this.load());
    this.search.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        void this.load();
      }
    });
    one<HTMLButtonElement>("#new-button").addEventListener("click", () => this.newProp());
    one<HTMLButtonElement>("#reset-button").addEventListener("click", () => this.resetCurrent());
    one<HTMLFormElement>("#prop-form").addEventListener("submit", (event) => {
      event.preventDefault();
      void this.save();
    });
    this.deleteButton.addEventListener("click", () => void this.delete());
    for (const field of Object.values(fields)) {
      field.addEventListener("input", () => this.updatePreview());
      field.addEventListener("change", () => this.updatePreview());
    }
    void this.load();
    this.updatePreview();
  }

  private async load(): Promise<void> {
    const request = ++this.request;
    this.libraryStatus.textContent = "Loading saved props…";
    try {
      const result = await this.api.listLibraryProps(this.search.value);
      if (request !== this.request) return;
      this.props = result.props;
      this.list.replaceChildren();
      if (!this.props.length) {
        const empty = document.createElement("p");
        empty.className = "muted";
        empty.textContent = "No saved props match this search. Create a new prop to begin.";
        this.list.append(empty);
      }
      for (const stored of this.props) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "prop-option";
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
      this.libraryStatus.textContent = `${result.count} saved prop(s)`;
    } catch (error) {
      if (request !== this.request) return;
      this.libraryStatus.textContent = `Could not load props: ${this.describe(error)}`;
    }
  }

  private select(stored: StoredProp): void {
    this.selectedId = stored.definition.id;
    this.selectedVersion = stored.version;
    this.populate(stored.definition);
    fields.id.readOnly = true;
    this.editorTitle.textContent = `Edit ${stored.definition.name}`;
    this.version.textContent = `Saved version ${stored.version}`;
    this.saveButton.textContent = "Save changes";
    this.deleteButton.disabled = false;
    this.status.dataset.kind = "";
    this.status.textContent = "Changes are local until you save this prop.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      const selected = button.querySelector("span")?.textContent?.endsWith(stored.definition.id);
      button.setAttribute("aria-pressed", String(Boolean(selected)));
    }
  }

  private newProp(): void {
    this.selectedId = null;
    this.selectedVersion = null;
    this.resetFields();
    fields.id.readOnly = false;
    this.editorTitle.textContent = "New prop";
    this.version.textContent = "Not saved";
    this.saveButton.textContent = "Create prop";
    this.deleteButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = "Create a new reusable prop independently of a scene.";
    for (const button of this.list.querySelectorAll<HTMLButtonElement>("button")) {
      button.setAttribute("aria-pressed", "false");
    }
  }

  private resetCurrent(): void {
    const selected = this.props.find((item) => item.definition.id === this.selectedId);
    if (selected) {
      this.populate(selected.definition);
      this.status.dataset.kind = "";
      this.status.textContent = "Restored the last saved version in the editor.";
      return;
    }
    this.resetFields();
    this.status.dataset.kind = "";
    this.status.textContent = "Cleared the new-prop form.";
  }

  private resetFields(): void {
    fields.id.value = "";
    fields.name.value = "";
    fields.width.value = "24";
    fields.height.value = "24";
    fields.color.value = "#A87942";
    fields.material.value = "generic";
    fields.asset_id.value = "";
    fields.sprite.value = "";
    this.updatePreview();
  }

  private populate(definition: PropDefinition): void {
    fields.id.value = definition.id;
    fields.name.value = definition.name;
    fields.width.value = String(definition.width);
    fields.height.value = String(definition.height);
    fields.color.value = definition.color;
    fields.material.value = definition.material;
    fields.asset_id.value = definition.asset_id ?? "";
    fields.sprite.value = definition.sprite ? JSON.stringify(definition.sprite, null, 2) : "";
    this.updatePreview();
  }

  private definition(): PropDefinition {
    const definition: PropDefinition = {
      id: fields.id.value.trim(),
      name: fields.name.value.trim(),
      width: Number(fields.width.value),
      height: Number(fields.height.value),
      color: fields.color.value,
      material: fields.material.value as PropDefinition["material"],
    };
    if (fields.asset_id.value.trim()) definition.asset_id = fields.asset_id.value.trim();
    const spriteText = fields.sprite.value.trim();
    if (spriteText) {
      if (!definition.asset_id) {
        throw new Error("An image asset ID is required when a sprite mapping is provided.");
      }
      definition.sprite = JSON.parse(spriteText) as SpriteMapping;
    }
    return definition;
  }

  private async save(): Promise<void> {
    if (!one<HTMLFormElement>("#prop-form").reportValidity()) return;
    let definition: PropDefinition;
    try {
      definition = this.definition();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = `Invalid prop definition: ${this.describe(error)}`;
      return;
    }
    this.saveButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = this.selectedId ? "Saving prop changes…" : "Creating prop…";
    try {
      const stored = this.selectedId && this.selectedVersion !== null
        ? await this.api.updateLibraryProp(this.selectedId, definition, this.selectedVersion)
        : await this.api.createLibraryProp(definition);
      this.selectedId = stored.definition.id;
      this.selectedVersion = stored.version;
      this.select(stored);
      this.status.dataset.kind = "success";
      this.status.textContent = `Saved ${stored.definition.name} as version ${stored.version}.`;
      await this.load();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = error instanceof StoryRigApiError && error.status === 409
        ? "This prop changed elsewhere. Reload the library and select its latest version before saving again."
        : `Could not save prop: ${this.describe(error)}`;
    } finally {
      this.saveButton.disabled = false;
    }
  }

  private async delete(): Promise<void> {
    if (!this.selectedId || this.selectedVersion === null) return;
    const name = fields.name.value.trim() || this.selectedId;
    if (!window.confirm(`Delete reusable prop “${name}”? This does not remove it from existing scenes.`)) {
      return;
    }
    this.deleteButton.disabled = true;
    this.status.dataset.kind = "";
    this.status.textContent = "Deleting prop…";
    try {
      await this.api.deleteLibraryProp(this.selectedId, this.selectedVersion);
      this.status.dataset.kind = "success";
      this.status.textContent = `Deleted ${name} from the reusable library. Existing scene references are unchanged.`;
      this.newProp();
      await this.load();
    } catch (error) {
      this.status.dataset.kind = "error";
      this.status.textContent = error instanceof StoryRigApiError && error.status === 409
        ? "This prop changed elsewhere. Reload the library and select its latest version before deleting."
        : `Could not delete prop: ${this.describe(error)}`;
      this.deleteButton.disabled = false;
    }
  }

  private updatePreview(): void {
    const width = Math.max(0.01, Math.min(1000, Number(fields.width.value) || 24));
    const height = Math.max(0.01, Math.min(1000, Number(fields.height.value) || 24));
    const scale = Math.min(150 / width, 140 / height);
    const renderedWidth = width * scale;
    const renderedHeight = height * scale;
    const shape = one<SVGRectElement>("#preview-shape");
    shape.setAttribute("x", String((240 - renderedWidth) / 2));
    shape.setAttribute("y", String((220 - renderedHeight) / 2));
    shape.setAttribute("width", String(renderedWidth));
    shape.setAttribute("height", String(renderedHeight));
    shape.setAttribute("fill", fields.color.value);
    shape.setAttribute("rx", fields.material.value === "glass" ? "18" : "8");
    shape.setAttribute("fill-opacity", fields.material.value === "glass" ? "0.55" : "1");
    one<SVGPathElement>("#preview-highlight").setAttribute(
      "display",
      fields.material.value === "cloth" || fields.material.value === "stone" ? "none" : "inline",
    );
    one<HTMLElement>("#preview-caption").textContent =
      `${fields.name.value.trim() || "Unnamed prop"} · ${fields.material.value} · ${width} × ${height}`;
  }

  private describe(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}

const root = document.querySelector("#prop-designer");
if (root) new PropDesigner().mount();
