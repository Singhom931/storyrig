# ruff: noqa: E501
"""Standalone reusable scene-template authoring workspace."""

from fastapi.responses import HTMLResponse


def scene_template_designer_page() -> HTMLResponse:
    """Serve the independent scene-template authoring workspace."""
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
*{box-sizing:border-box}body{margin:0;padding:28px 20px 64px}
main{max-width:1320px;margin:auto}header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}h2{font-size:1.1rem;margin:0}
p{color:#aab3c5;line-height:1.55}a{color:#a9bcff}.panel{margin:18px 0;padding:18px;border:1px solid #30394b;border-radius:13px;background:#191f2b}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0}
label{display:grid;gap:6px;color:#aab3c5;font-size:.9rem}
input,select,textarea,button{font:inherit;color:inherit;background:#111a27;border:1px solid #39445a;border-radius:8px;padding:10px 12px}
input,select,textarea{width:100%;min-width:0}input[type=color]{height:42px;padding:4px}
textarea{min-height:160px;resize:vertical;font-family:ui-monospace,monospace;font-size:.82rem}
button{cursor:pointer}button:hover{border-color:#a9bcff}button:disabled{opacity:.45;cursor:not-allowed}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
.layout{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(320px,.9fr);gap:16px;align-items:start}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.fields h3{grid-column:1/-1;margin:10px 0 0;font-size:.95rem;color:#edf0f7}
.full{grid-column:1/-1}.muted{color:#aab3c5;font-size:.9rem}
#status{min-height:24px}#status[data-kind=error]{color:#ffaaaa}#status[data-kind=success]{color:#8ce0ac}
#template-list{display:grid;gap:8px;max-height:360px;overflow:auto}
.template-option{text-align:left;width:100%;display:flex;justify-content:space-between;gap:8px}
.template-option[aria-pressed=true]{border-color:#a9bcff;background:#26334a}
#preview-frame{display:grid;place-items:center;min-height:300px;padding:10px;border:1px solid #39445a;border-radius:10px;background:#111a27;overflow:hidden}
#preview-image{display:block;width:100%;height:auto;max-height:560px;object-fit:contain}
#preview-placeholder{text-align:center;padding:36px;color:#aab3c5}
#preview-meta{font-size:.85rem;color:#aab3c5;font-variant-numeric:tabular-nums}
#version{font-variant-numeric:tabular-nums}
@media(max-width:900px){.layout{grid-template-columns:1fr}}
@media(max-width:560px){body{padding:18px 12px 44px}.fields{grid-template-columns:1fr}.full,.fields h3{grid-column:1}}
</style>
</head>
<body><main id="scene-template-designer">
<header><div><h1>Scene Template Designer</h1><p>Author reusable, self-contained scene layouts with environments, props, characters, and camera settings.</p></div><nav><a href="/prop-designer">Prop Designer</a> · <a href="/character-designer">Character Designer</a> · <a href="/scene-studio">Scene Studio</a></nav></header>
<section class="panel" id="project-scene-import">
<h2>Import a saved project scene</h2>
<p class="muted">Load a scene created in StoryRig's Create or Studio workflow into this editor, then save it as a reusable template. This does not modify the original project.</p>
<div class="fields">
<label>Story project<select id="import-project"><option value="">Loading projects…</option></select></label>
<label>Project scene<select id="import-scene" disabled><option value="">Choose a project first…</option></select></label>
</div>
<div class="toolbar">
<button id="import-scene-button" type="button" disabled>Load project scene into editor</button>
<span id="import-status" class="muted" role="status" aria-live="polite">Loading saved projects…</span>
</div>
</section>
<section class="panel">
<h2>Scene template library</h2>
<div class="toolbar">
<label style="flex:1;min-width:180px">Search templates<input id="search" type="search" placeholder="Name, ID, or description"></label>
<button id="search-button" type="button">Search</button>
<button id="new-button" type="button">New template</button>
</div>
<div id="template-list" aria-label="Saved scene templates"><p class="muted">Loading scene templates…</p></div>
<p id="library-status" class="muted" role="status" aria-live="polite"></p>
</section>
<div class="layout">
<section class="panel">
<div class="toolbar" style="justify-content:space-between">
<h2 id="editor-title">New scene template</h2><span id="version" class="muted">Not saved</span>
</div>
<form id="template-form">
<div class="fields">
<h3>Template identity</h3>
<label>Template ID<input id="template-id" required maxlength="80" pattern="[a-zA-Z0-9_-]+" placeholder="market_square"></label>
<label>Template name<input id="template-name" required maxlength="160" placeholder="Market Square"></label>
<label class="full">Description<input id="description" maxlength="1000" placeholder="Outdoor market environment with a stall and lanterns"></label>
<h3>Scene and camera</h3>
<label>Scene ID<input id="scene-id" required maxlength="80" pattern="[a-zA-Z0-9_-]+" placeholder="market_scene"></label>
<label>Scene title<input id="scene-title" required maxlength="160" placeholder="Market Square"></label>
<label>Width<input id="width" type="number" min="320" max="7680" step="1" value="1280"></label>
<label>Height<input id="height" type="number" min="180" max="4320" step="1" value="720"></label>
<label>Background color<input id="background-color" type="color" value="#DCE8F2"></label>
<label>Ground color<input id="ground-color" type="color" value="#53616D"></label>
<label>Camera zoom<input id="camera-zoom" type="number" min="0.5" max="2" step="0.01" value="0.88"></label>
<label>Camera mode<select id="camera-mode"><option value="auto">Automatic</option><option value="manual">Manual</option></select></label>
<h3>Environment and scene contents</h3>
<label class="full">Environment layers JSON<textarea id="environment-layers" spellcheck="false" placeholder="[]">[]</textarea></label>
<label class="full">Loose props JSON<textarea id="loose-props" spellcheck="false" placeholder="[]">[]</textarea></label>
<div class="full" id="reusable-prop-library">
<h3>Reusable prop library</h3>
<div class="toolbar">
<label style="flex:1;min-width:180px">Search saved props<input id="prop-library-search" type="search" placeholder="Name or prop ID"></label>
<button id="prop-library-search-button" type="button">Search props</button>
<label style="flex:1;min-width:180px">Saved prop<select id="prop-library-select"><option value="">Loading saved props…</option></select></label>
<button id="prop-library-add" type="button" disabled>Add to scene</button>
</div>
<p id="prop-library-status" class="muted" role="status" aria-live="polite">Loading reusable props…</p>
</div>
<label class="full">Characters JSON<textarea id="characters" spellcheck="false" placeholder="[]">[]</textarea></label>
<div class="full" id="reusable-character-library">
<h3>Reusable character library</h3>
<div class="toolbar">
<label style="flex:1;min-width:180px">Search saved characters<input id="character-library-search" type="search" placeholder="Name or character ID"></label>
<button id="character-library-search-button" type="button">Search characters</button>
<label style="flex:1;min-width:180px">Saved character<select id="character-library-select"><option value="">Loading saved characters…</option></select></label>
<button id="character-library-add" type="button" disabled>Add to scene</button>
</div>
<p id="character-library-status" class="muted" role="status" aria-live="polite">Loading reusable characters…</p>
</div>
<p class="muted full">Advanced content uses the same validated schema as Scene Studio. Character entries include their character definition, rig, position, and optional attachments.</p>
</div>
<div class="toolbar">
<button id="preview-button" type="button">Render preview</button>
<button id="save-button" type="submit">Create template</button>
<button id="reset-button" type="button">Reset fields</button>
<button id="delete-button" type="button" disabled>Delete template</button>
</div>
<p id="status" role="status" aria-live="polite">Create a template or select one from your library.</p>
</form>
</section>
<aside class="panel">
<h2>Rendered scene preview</h2>
<p class="muted">Preview uses StoryRig's validated scene renderer, not a placeholder mockup.</p>
<div id="preview-frame"><p id="preview-placeholder">Select or create a scene template, then render its preview.</p><img id="preview-image" alt="Rendered scene template preview" hidden></div>
<p id="preview-meta">No preview rendered yet.</p>
</aside>
</div>
<section class="panel" id="template-application">
<h2>Apply a saved template to a story scene</h2>
<p class="muted">Applying copies the template's environment, props, dimensions, and camera settings into one existing pending-approval scene. The target scene ID, title, and current story characters are preserved. Other scenes and approval status are not changed.</p>
<div class="fields">
<label>Pending-approval project<select id="apply-project"><option value="">Loading projects…</option></select></label>
<label>Saved scene composition<select id="apply-scene" disabled><option value="">Choose a project first</option></select></label>
</div>
<div class="toolbar">
<button id="apply-refresh" type="button">Refresh projects</button>
<button id="apply-template-button" type="button" disabled>Apply selected template</button>
<span id="apply-version" class="muted">No project selected</span>
</div>
<p id="apply-status" class="muted" role="status" aria-live="polite">Select a saved template, project, and scene to apply it.</p>
</section>
</main>
<script type="module" src="/static/scene-template-designer.js"></script>
</body></html>"""
    )
