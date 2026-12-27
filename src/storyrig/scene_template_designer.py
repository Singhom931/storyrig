# ruff: noqa: E501
"""Standalone editor for reusable, versioned scene templates."""

from fastapi.responses import HTMLResponse


def scene_template_designer_page() -> HTMLResponse:
    """Serve the independent reusable scene-template editor."""
    return HTMLResponse(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · Scene Template Designer</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#edf0f7;background:#10131b}
*{box-sizing:border-box}body{margin:0;padding:28px 20px 64px}main{max-width:1250px;margin:auto}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}h2{font-size:1.1rem;margin:0}
p{color:#aab3c5;line-height:1.55}a{color:#a9bcff}.panel{margin:18px 0;padding:18px;border:1px solid #30394b;border-radius:13px;background:#191f2b}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:14px 0}
label{display:grid;gap:6px;color:#aab3c5;font-size:.9rem}
input,textarea,button{font:inherit;color:inherit;background:#111a27;border:1px solid #39445a;border-radius:8px;padding:10px 12px}
input,textarea{width:100%;min-width:0}textarea{min-height:360px;resize:vertical;font: .83rem ui-monospace,monospace}
button{cursor:pointer}button:hover{border-color:#a9bcff}button:disabled{opacity:.45;cursor:not-allowed}
button:focus-visible,input:focus-visible,textarea:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
.layout{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(280px,.85fr);gap:16px;align-items:start}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.full{grid-column:1/-1}
.muted{color:#aab3c5;font-size:.9rem}#template-list{display:grid;gap:8px;max-height:320px;overflow:auto}
.template-option{text-align:left;width:100%;display:flex;justify-content:space-between;gap:8px}
.template-option[aria-pressed=true]{border-color:#a9bcff;background:#26334a}
#status{min-height:24px}#status[data-kind=error]{color:#ffaaaa}#status[data-kind=success]{color:#8ce0ac}
#preview{min-height:300px;display:grid;place-items:center;overflow:hidden;border:1px solid #39445a;border-radius:10px;background:#111a27}
#preview svg{width:100%;height:auto;max-height:520px}#version{font-variant-numeric:tabular-nums}
@media(max-width:850px){.layout{grid-template-columns:1fr}}@media(max-width:560px){body{padding:18px 12px 44px}.fields{grid-template-columns:1fr}.full{grid-column:1}}
</style>
</head>
<body><main id="scene-template-designer">
<header><div><h1>Scene Template Designer</h1><p>Create reusable scene layouts independently of a story. Applying a template to a story is deliberately a separate, explicit workflow.</p></div><nav><a href="/character-designer">Character Designer</a> · <a href="/prop-designer">Prop Designer</a> · <a href="/scene-studio">Scene Studio</a></nav></header>
<section class="panel">
<h2>Scene template library</h2>
<div class="toolbar"><label style="flex:1;min-width:180px">Search templates<input id="search" type="search" placeholder="Template ID, name, or description"></label><button id="search-button" type="button">Search</button><button id="new-button" type="button">New template</button></div>
<div id="template-list" aria-label="Saved scene templates"><p class="muted">Loading scene templates…</p></div>
<p id="library-status" class="muted" role="status" aria-live="polite"></p>
</section>
<div class="layout">
<section class="panel">
<div class="toolbar" style="justify-content:space-between"><h2 id="editor-title">New scene template</h2><span id="version" class="muted">Not saved</span></div>
<form id="template-form">
<div class="fields">
<label>Template ID<input id="template-id" required maxlength="80" pattern="[a-zA-Z0-9_-]+" placeholder="forest_clearing"></label>
<label>Name<input id="name" required maxlength="160" placeholder="Forest clearing"></label>
<label class="full">Description<input id="description" maxlength="1000" placeholder="A quiet forest clearing at dawn"></label>
<label class="full">Scene composition JSON<textarea id="scene-json" required spellcheck="false" aria-describedby="scene-help"></textarea></label>
<p id="scene-help" class="muted full">Edit the complete ScenePreviewRequest JSON, including characters, environment layers, loose props and camera settings. Use Preview to validate and render it before saving.</p>
</div>
<div class="toolbar"><button id="preview-button" type="button">Preview scene</button><button id="save-button" type="submit">Create template</button><button id="reset-button" type="button">Reset fields</button><button id="delete-button" type="button" disabled>Delete template</button></div>
<p id="status" role="status" aria-live="polite">Create a template or select one from the library.</p>
</form>
</section>
<aside class="panel"><h2>Rendered preview</h2><p class="muted">Preview uses StoryRig's scene renderer. This editor stores a reusable template; it does not modify any story scene.</p><div id="preview"><p class="muted">Choose Preview scene to render the current composition.</p></div></aside>
</div>
</main>
<script>
(() => {
  const $ = (selector) => {
    const element = document.querySelector(selector);
    if (!element) throw new Error("Missing editor element: " + selector);
    return element;
  };
  const api = "/api/v1/library/scene-templates";
  let records = [];
  let selectedId = null;
  let selectedVersion = null;
  let requestNumber = 0;
  const status = $("#status");
  const describe = (error) => error instanceof Error ? error.message : String(error);
  const showStatus = (message, kind = "") => {
    status.textContent = message;
    status.dataset.kind = kind;
  };
  const request = async (path, init = {}) => {
    const response = await fetch(path, {
      ...init,
      headers: {Accept: "application/json", ...(init.headers || {})}
    });
    if (!response.ok) {
      let detail = response.statusText;
      try { const body = await response.json(); detail = body.detail ?? body; } catch {}
      const error = new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
      error.status = response.status;
      throw error;
    }
    return response.status === 204 ? undefined : response.json();
  };
  const currentDefinition = () => {
    const scene = JSON.parse($("#scene-json").value);
    if (!scene || typeof scene !== "object" || Array.isArray(scene)) {
      throw new Error("Scene composition must be a JSON object.");
    }
    return {
      id: $("#template-id").value.trim(),
      name: $("#name").value.trim(),
      description: $("#description").value.trim(),
      scene
    };
  };
  const defaultScene = () => ({
    id: "scene_template",
    title: "New scene template",
    width: 1280,
    height: 720,
    background_color: "#DCE8F2",
    characters: [],
    environment_layers: [],
    loose_props: []
  });
  const populate = (definition) => {
    $("#template-id").value = definition.id;
    $("#name").value = definition.name;
    $("#description").value = definition.description || "";
    $("#scene-json").value = JSON.stringify(definition.scene, null, 2);
  };
  const renderList = () => {
    const list = $("#template-list");
    list.replaceChildren();
    if (!records.length) {
      const empty = document.createElement("p");
      empty.className = "muted";
      empty.textContent = "No saved templates match this search. Create one to begin.";
      list.append(empty);
      return;
    }
    for (const stored of records) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "template-option";
      button.setAttribute("aria-pressed", String(stored.definition.id === selectedId));
      const name = document.createElement("strong");
      name.textContent = stored.definition.name;
      const meta = document.createElement("span");
      meta.className = "muted";
      meta.textContent = "v" + stored.version + " · " + stored.definition.id;
      button.append(name, meta);
      button.addEventListener("click", () => select(stored));
      list.append(button);
    }
  };
  const load = async () => {
    const current = ++requestNumber;
    $("#library-status").textContent = "Loading templates…";
    try {
      const query = $("#search").value.trim();
      const result = await request(api + (query ? "?q=" + encodeURIComponent(query) : ""));
      if (current !== requestNumber) return;
      records = result.templates;
      renderList();
      $("#library-status").textContent = result.count + " saved template(s)";
    } catch (error) {
      if (current === requestNumber) $("#library-status").textContent = "Could not load templates: " + describe(error);
    }
  };
  const select = (stored) => {
    selectedId = stored.definition.id;
    selectedVersion = stored.version;
    populate(stored.definition);
    $("#template-id").readOnly = true;
    $("#editor-title").textContent = "Edit " + stored.definition.name;
    $("#version").textContent = "Saved version " + stored.version;
    $("#save-button").textContent = "Save changes";
    $("#delete-button").disabled = false;
    showStatus("Changes remain local until you save this template.");
    renderList();
    $("#preview").innerHTML = '<p class="muted">Choose Preview scene to render the selected template.</p>';
  };
  const newTemplate = () => {
    selectedId = null;
    selectedVersion = null;
    populate({id:"", name:"", description:"", scene:defaultScene()});
    $("#template-id").readOnly = false;
    $("#editor-title").textContent = "New scene template";
    $("#version").textContent = "Not saved";
    $("#save-button").textContent = "Create template";
    $("#delete-button").disabled = true;
    showStatus("Create a reusable scene template independently of a story.");
    renderList();
    $("#preview").innerHTML = '<p class="muted">Choose Preview scene to render the current composition.</p>';
  };
  const preview = async () => {
    let scene;
    try { scene = currentDefinition().scene; }
    catch (error) { showStatus("Invalid scene JSON: " + describe(error), "error"); return; }
    const button = $("#preview-button");
    button.disabled = true;
    showStatus("Rendering scene preview…");
    try {
      const result = await request("/api/v1/scenes/preview", {
        method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(scene)
      });
      const parsed = new DOMParser().parseFromString(result.svg, "image/svg+xml");
      if (parsed.querySelector("parsererror") || parsed.documentElement.localName !== "svg") {
        throw new Error("Renderer returned invalid SVG.");
      }
      const imported = document.importNode(parsed.documentElement, true);
      const previewRoot = $("#preview");
      previewRoot.replaceChildren(imported);
      showStatus("Scene preview rendered successfully.", "success");
    } catch (error) {
      showStatus("Could not render scene preview: " + describe(error), "error");
    } finally { button.disabled = false; }
  };
  const save = async (event) => {
    event.preventDefault();
    if (!$("#template-form").reportValidity()) return;
    let definition;
    try { definition = currentDefinition(); }
    catch (error) { showStatus("Invalid template: " + describe(error), "error"); return; }
    const button = $("#save-button");
    button.disabled = true;
    showStatus(selectedId ? "Saving template changes…" : "Creating template…");
    try {
      const stored = selectedId && selectedVersion !== null
        ? await request(api + "/" + encodeURIComponent(selectedId), {
            method:"PUT", headers:{"Content-Type":"application/json"},
            body:JSON.stringify({template:definition, expected_version:selectedVersion})
          })
        : await request(api, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(definition)});
      selectedId = stored.definition.id;
      selectedVersion = stored.version;
      await load();
      select(stored);
      showStatus("Saved " + stored.definition.name + " as version " + stored.version + ".", "success");
    } catch (error) {
      showStatus(error.status === 409
        ? "This template changed elsewhere. Reload the library and select its latest version before saving."
        : "Could not save template: " + describe(error), "error");
    } finally { button.disabled = false; }
  };
  const remove = async () => {
    if (!selectedId || selectedVersion === null) return;
    const name = $("#name").value.trim() || selectedId;
    if (!window.confirm('Delete reusable scene template "' + name + '"? Existing story scenes are not changed.')) return;
    $("#delete-button").disabled = true;
    showStatus("Deleting template…");
    try {
      await request(api + "/" + encodeURIComponent(selectedId), {
        method:"DELETE", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({expected_version:selectedVersion})
      });
      newTemplate();
      await load();
      showStatus("Deleted " + name + " from the reusable library. Existing story scenes are unchanged.", "success");
    } catch (error) {
      showStatus(error.status === 409
        ? "This template changed elsewhere. Reload the library and select its latest version before deleting."
        : "Could not delete template: " + describe(error), "error");
      $("#delete-button").disabled = false;
    }
  };
  $("#search-button").addEventListener("click", () => void load());
  $("#search").addEventListener("keydown", (event) => {
    if (event.key === "Enter") { event.preventDefault(); void load(); }
  });
  $("#new-button").addEventListener("click", newTemplate);
  $("#reset-button").addEventListener("click", () => {
    const stored = records.find((item) => item.definition.id === selectedId);
    if (stored) { populate(stored.definition); showStatus("Restored the last saved template in the editor."); }
    else { populate({id:"",name:"",description:"",scene:defaultScene()}); showStatus("Reset the new-template form."); }
  });
  $("#preview-button").addEventListener("click", () => void preview());
  $("#template-form").addEventListener("submit", (event) => void save(event));
  $("#delete-button").addEventListener("click", () => void remove());
  newTemplate();
  void load();
})();
</script>
</body></html>"""
    )
