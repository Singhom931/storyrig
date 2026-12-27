# ruff: noqa: E501
"""Standalone reusable prop design workspace."""

from fastapi.responses import HTMLResponse


def prop_designer_page() -> HTMLResponse:
    """Serve the independent reusable prop authoring workspace."""
    return HTMLResponse(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · Prop Designer</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#edf0f7;background:#10131b}
*{box-sizing:border-box}body{margin:0;padding:28px 20px 64px}
main{max-width:1180px;margin:auto}header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}h2{font-size:1.1rem;margin:0}
p{color:#aab3c5;line-height:1.55}a{color:#a9bcff}.panel{margin:18px 0;padding:18px;border:1px solid #30394b;border-radius:13px;background:#191f2b}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0}
label{display:grid;gap:6px;color:#aab3c5;font-size:.9rem}
input,select,textarea,button{font:inherit;color:inherit;background:#111a27;border:1px solid #39445a;border-radius:8px;padding:10px 12px}
input,select,textarea{width:100%;min-width:0}input[type=color]{height:42px;padding:4px}
textarea{min-height:110px;resize:vertical;font-family:ui-monospace,monospace;font-size:.85rem}
button{cursor:pointer}button:hover{border-color:#a9bcff}button:disabled{opacity:.45;cursor:not-allowed}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
.layout{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(260px,.85fr);gap:16px;align-items:start}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.fields h3{grid-column:1/-1;margin:10px 0 0;font-size:.95rem;color:#edf0f7}
.full{grid-column:1/-1}.muted{color:#aab3c5;font-size:.9rem}
#status{min-height:24px}#status[data-kind=error]{color:#ffaaaa}#status[data-kind=success]{color:#8ce0ac}
#prop-list{display:grid;gap:8px;max-height:420px;overflow:auto}
.prop-option{text-align:left;width:100%;display:flex;justify-content:space-between;gap:8px}
.prop-option[aria-pressed=true]{border-color:#a9bcff;background:#26334a}
#preview{display:grid;place-items:center;min-height:300px;border:1px solid #39445a;border-radius:10px;background:radial-gradient(ellipse at 50% 38%,#27364c,#111a27 72%)}
#preview-svg{width:100%;height:250px}
#preview-shape{stroke:#20242B;stroke-width:4}
#preview-caption{text-align:center;margin:10px 0 0;color:#aab3c5}
#version{font-variant-numeric:tabular-nums}
@media(max-width:820px){.layout{grid-template-columns:1fr}}
@media(max-width:520px){body{padding:18px 12px 44px}.fields{grid-template-columns:1fr}.full,.fields h3{grid-column:1}}
</style>
</head>
<body><main id="prop-designer">
<header><div><h1>Prop Designer</h1><p>Create and edit reusable prop definitions independently of story scenes.</p></div><nav><a href="/character-designer">Character Designer</a> · <a href="/scene-studio">Scene Studio</a></nav></header>
<section class="panel">
<h2>Prop library</h2>
<div class="toolbar">
<label style="flex:1;min-width:180px">Search props<input id="search" type="search" placeholder="Name or prop ID"></label>
<button id="search-button" type="button">Search</button>
<button id="new-button" type="button">New prop</button>
</div>
<div id="prop-list" aria-label="Saved props"><p class="muted">Loading prop library…</p></div>
<p id="library-status" class="muted" role="status" aria-live="polite"></p>
</section>
<div class="layout">
<section class="panel">
<div class="toolbar" style="justify-content:space-between">
<h2 id="editor-title">New prop</h2><span id="version" class="muted">Not saved</span>
</div>
<form id="prop-form">
<div class="fields">
<h3>Identity</h3>
<label>Prop ID<input id="prop-id" required maxlength="64" pattern="[a-zA-Z0-9_-]+" placeholder="brass_key"></label>
<label>Prop name<input id="name" required maxlength="100" placeholder="Brass key"></label>
<h3>Shape and material</h3>
<label>Width<input id="width" type="number" min="0.01" max="1000" step="0.1" value="24"></label>
<label>Height<input id="height" type="number" min="0.01" max="1000" step="0.1" value="24"></label>
<label>Base color<input id="color" type="color" value="#A87942"></label>
<label>Material<select id="material"><option value="generic">Generic</option><option value="metal">Metal</option><option value="wood">Wood</option><option value="glass">Glass</option><option value="stone">Stone</option><option value="cloth">Cloth</option></select></label>
<h3>Artwork</h3>
<label class="full">Image asset ID<input id="asset-id" maxlength="80" pattern="[a-zA-Z0-9_-]*" placeholder="asset_lantern"></label>
<label class="full">Sprite mapping JSON (optional)<textarea id="sprite-json" spellcheck="false" placeholder='{"region":{"source_width":256,"source_height":128,"x":0,"y":0,"width":64,"height":64},"pivot_x":0.5,"pivot_y":0.5}'></textarea></label>
<p class="muted full">Sprite mappings require an image asset ID. Region bounds are validated against the source image dimensions.</p>
</div>
<div class="toolbar">
<button id="save-button" type="submit">Create prop</button>
<button id="reset-button" type="button">Reset fields</button>
<button id="delete-button" type="button" disabled>Delete prop</button>
</div>
<p id="status" role="status" aria-live="polite">Create a new prop or select one from your library.</p>
</form>
</section>
<aside class="panel">
<h2>Prop preview</h2>
<p class="muted">A live shape, size, and material-color guide. Sprite atlas crops are stored but not rendered in this preview.</p>
<div id="preview">
<svg id="preview-svg" viewBox="0 0 240 220" role="img" aria-label="Prop shape preview">
<rect id="preview-shape" x="70" y="55" width="100" height="100" rx="10" fill="#A87942"/>
<path id="preview-highlight" d="M88 72 L152 72" stroke="#F0D6B2" stroke-width="6" stroke-linecap="round"/>
</svg>
</div>
<p id="preview-caption">New prop · generic</p>
</aside>
</div>
</main>
<script type="module" src="/static/prop-designer.js"></script>
</body></html>"""
    )
