import { StoryRigApi } from "./api.js";

function required(root, selector) {
  const element = root.querySelector(selector);
  if (!element) throw new Error(`Project browser is missing ${selector}.`);
  return element;
}

function message(error) {
  return error instanceof Error ? error.message : String(error);
}

export class ProjectBrowser {
  constructor(root, api = new StoryRigApi()) {
    this.offset = 0;
    this.total = 0;
    this.listSequence = 0;
    this.detailSequence = 0;
    this.pageSize = 12;
    this.root = root;
    this.api = api;
    this.projects = required(root, "#projects");
    this.status = required(root, "#status");
    this.pager = required(root, "#pager");
    this.pageLabel = required(root, "#page-label");
    this.queryInput = required(root, "#query");
    this.statusSelect = required(root, "#project-status");
    this.detail = required(root, "#detail");
  }

  mount() {
    required(this.root, "#filters").addEventListener("submit", (event) => {
      event.preventDefault();
      this.offset = 0;
      this.detailSequence += 1;
      this.detail.hidden = true;
      void this.loadProjects();
    });
    required(this.root, "#previous").addEventListener("click", () => {
      this.offset = Math.max(0, this.offset - this.pageSize);
      void this.loadProjects();
    });
    required(this.root, "#next").addEventListener("click", () => {
      if (this.offset + this.pageSize < this.total) {
        this.offset += this.pageSize;
        void this.loadProjects();
      }
    });
    required(this.root, "#close-detail").addEventListener("click", () => {
      this.detailSequence += 1;
      this.detail.hidden = true;
    });
    void this.loadProjects();
  }

  renderProject(project) {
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
    actions.append(open);
    card.append(title, metadata, actions);
    return card;
  }

  async loadProjects() {
    const sequence = ++this.listSequence;
    this.status.textContent = "Loading projects…";
    this.projects.replaceChildren();
    this.pager.hidden = true;
    const options = {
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
        required(this.root, "#previous").disabled = this.offset === 0;
        required(this.root, "#next").disabled =
          this.offset + this.pageSize >= this.total;
      }
    } catch (error) {
      if (sequence !== this.listSequence) return;
      this.status.textContent = `Could not load projects: ${message(error)}`;
    }
  }

  async inspectProject(storyId) {
    const sequence = ++this.detailSequence;
    this.detail.hidden = false;
    required(this.root, "#detail-title").textContent = storyId;
    required(this.root, "#detail-meta").textContent = "Loading project…";
    required(this.root, "#detail-json").textContent = "";
    this.detail.scrollIntoView({ behavior: "auto", block: "start" });
    try {
      const project = await this.api.getProject(storyId);
      if (sequence !== this.detailSequence || this.detail.hidden) return;
      required(this.root, "#detail-meta").textContent =
        `Status: ${project.status || "unknown"} · Version: ${project.version ?? "—"}`;
      required(this.root, "#detail-json").textContent = JSON.stringify(
        { brief: project.brief, draft: project.draft },
        null,
        2,
      );
    } catch (error) {
      if (sequence !== this.detailSequence || this.detail.hidden) return;
      required(this.root, "#detail-meta").textContent =
        `Could not load project: ${message(error)}`;
    }
  }
}

const root = document.querySelector("#project-browser");
if (root) new ProjectBrowser(root).mount();
