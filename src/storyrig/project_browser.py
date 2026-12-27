# Ruff's line-length rule does not apply to embedded HTML, CSS, and JavaScript.
# ruff: noqa: E501

from fastapi.responses import HTMLResponse


def project_browser_page() -> HTMLResponse:
    """Serve the read-only first slice of the TypeScript Studio project browser."""
    return HTMLResponse(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · Projects</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#edf0f7;background:#10131b}
*{box-sizing:border-box}
body{margin:0;padding:32px 20px 64px}
main{max-width:1080px;margin:auto}
a{color:#a9bcff}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}
.subtle{color:#aab3c5;line-height:1.5}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:26px 0 18px}
input,select,button{font:inherit;color:inherit;background:#191f2b;border:1px solid #39445a;border-radius:9px;padding:10px 12px}
input{flex:1;min-width:210px}
button{cursor:pointer}
button:hover{border-color:#a9bcff}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
#status{min-height:28px;color:#aab3c5}
#projects{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}
.project{border:1px solid #30394b;border-radius:13px;background:#191f2b;padding:18px;display:flex;flex-direction:column;gap:12px;min-width:0}
.project h2{font-size:1.1rem;margin:0;overflow-wrap:anywhere}
.meta{display:flex;gap:8px;flex-wrap:wrap;color:#aab3c5;font-size:.88rem}
.pill{border:1px solid #52617c;border-radius:999px;padding:3px 9px;color:#dbe4ff}
.actions{display:flex;align-items:center;gap:12px;margin-top:auto}
#pager{display:flex;align-items:center;justify-content:center;gap:14px;margin:24px 0}
#detail{margin-top:28px;border:1px solid #39445a;border-radius:13px;padding:18px;background:#151b26}
#detail[hidden]{display:none}
#detail h2{margin-top:0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:520px;overflow:auto;background:#0c1018;border-radius:9px;padding:14px;color:#dce4f7}
@media(prefers-reduced-motion:no-preference){button{transition:border-color .15s ease}}
</style>
</head>
<body><main>
<header><div><h1>Projects</h1><p class="subtle">Browse saved stories and inspect their current draft state.</p></div><a href="/studio">Open existing Studio</a></header>
<form class="toolbar" id="filters">
<label class="sr-only" for="query">Search projects</label>
<input id="query" name="q" type="search" placeholder="Search story IDs and content">
<label class="sr-only" for="project-status">Filter by status</label>
<select id="project-status" name="status"><option value="">All statuses</option><option value="pending_approval">Pending approval</option><option value="approved">Approved</option></select>
<button type="submit">Search</button>
</form>
<p id="status" role="status" aria-live="polite">Loading projects…</p>
<section id="projects" aria-label="Saved projects"></section>
<nav id="pager" aria-label="Project pages" hidden><button id="previous" type="button">Previous</button><span id="page-label"></span><button id="next" type="button">Next</button></nav>
<section id="detail" aria-live="polite" hidden><button id="close-detail" type="button">Close details</button><h2 id="detail-title"></h2><p class="subtle" id="detail-meta"></p><h3>Brief and draft</h3><pre id="detail-json"></pre></section>
</main>
<script type="module">
const endpoint = "/api/v1/director/projects";
const pageSize = 12;
let offset = 0;
let total = 0;
let requestSequence = 0;
let detailRequestSequence = 0;
const projects = document.querySelector("#projects");
const status = document.querySelector("#status");
const pager = document.querySelector("#pager");
const pageLabel = document.querySelector("#page-label");
const queryInput = document.querySelector("#query");
const statusSelect = document.querySelector("#project-status");
const detail = document.querySelector("#detail");

function node(tag, className, value) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (value !== undefined) element.textContent = String(value);
  return element;
}

async function readJson(response) {
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = body && typeof body.detail === "string" ? body.detail : `Request failed (${response.status})`;
    throw new Error(message);
  }
  return body;
}

function renderProject(project) {
  const card = node("article", "project");
  const title = node("h2", "", project.story_id || "Untitled project");
  const metadata = node("div", "meta");
  metadata.append(node("span", "pill", project.status || "unknown status"));
  metadata.append(node("span", "", `Version ${project.version ?? "—"}`));
  if (project.updated_at) metadata.append(node("span", "", `Updated ${new Date(project.updated_at).toLocaleString()}`));
  const actions = node("div", "actions");
  const open = node("button", "", "Inspect project");
  open.type = "button";
  open.addEventListener("click", () => inspectProject(project.story_id));
  actions.append(open);
  card.append(title, metadata, actions);
  return card;
}

async function loadProjects() {
  const sequence = ++requestSequence;
  status.textContent = "Loading projects…";
  projects.replaceChildren();
  pager.hidden = true;
  const params = new URLSearchParams({limit: String(pageSize), offset: String(offset)});
  if (statusSelect.value) params.set("status", statusSelect.value);
  if (queryInput.value.trim()) params.set("q", queryInput.value.trim());
  try {
    const data = await readJson(await fetch(`${endpoint}?${params}`, {headers: {Accept: "application/json"}}));
    if (sequence !== requestSequence) return;
    total = Number(data.count) || 0;
    for (const project of data.projects || []) projects.append(renderProject(project));
    status.textContent = total ? `${total} project${total === 1 ? "" : "s"} found.` : "No projects match these filters.";
    if (total) {
      pager.hidden = false;
      pageLabel.textContent = `Page ${Math.floor(offset / pageSize) + 1} of ${Math.max(1, Math.ceil(total / pageSize))}`;
      document.querySelector("#previous").disabled = offset === 0;
      document.querySelector("#next").disabled = offset + pageSize >= total;
    }
  } catch (error) {
    if (sequence !== requestSequence) return;
    status.textContent = `Could not load projects: ${error.message}`;
  }
}

async function inspectProject(storyId) {
  const sequence = ++detailRequestSequence;
  detail.hidden = false;
  document.querySelector("#detail-title").textContent = storyId;
  document.querySelector("#detail-meta").textContent = "Loading project…";
  document.querySelector("#detail-json").textContent = "";
  detail.scrollIntoView({behavior: "auto", block: "start"});
  try {
    const data = await readJson(await fetch(`${endpoint}/${encodeURIComponent(storyId)}`, {headers: {Accept: "application/json"}}));
    if (sequence !== detailRequestSequence || detail.hidden) return;
    const project = data.project;
    document.querySelector("#detail-meta").textContent = `Status: ${project.status || "unknown"} · Version: ${project.version ?? "—"}`;
    document.querySelector("#detail-json").textContent = JSON.stringify({brief: project.brief, draft: project.draft}, null, 2);
  } catch (error) {
    if (sequence !== detailRequestSequence || detail.hidden) return;
    document.querySelector("#detail-meta").textContent = `Could not load project: ${error.message}`;
  }
}

document.querySelector("#filters").addEventListener("submit", event => {
  event.preventDefault();
  offset = 0;
  detailRequestSequence += 1;
  detail.hidden = true;
  loadProjects();
});
document.querySelector("#previous").addEventListener("click", () => { offset = Math.max(0, offset - pageSize); loadProjects(); });
document.querySelector("#next").addEventListener("click", () => { if (offset + pageSize < total) { offset += pageSize; loadProjects(); } });
document.querySelector("#close-detail").addEventListener("click", () => {
  detailRequestSequence += 1;
  detail.hidden = true;
});
loadProjects();
</script>
</body></html>"""
    )
