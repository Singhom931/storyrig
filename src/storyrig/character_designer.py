# ruff: noqa: E501
"""Standalone character design workspace."""

from fastapi.responses import HTMLResponse


def character_designer_page() -> HTMLResponse:
    """Serve the independent reusable character authoring workspace."""
    return HTMLResponse(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · Character Designer</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#edf0f7;background:#10131b}
*{box-sizing:border-box}body{margin:0;padding:28px 20px 64px}
main{max-width:1180px;margin:auto}header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}h2{font-size:1.1rem;margin:0}
p{color:#aab3c5;line-height:1.55}a{color:#a9bcff}.panel{margin:18px 0;padding:18px;border:1px solid #30394b;border-radius:13px;background:#191f2b}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0}
label{display:grid;gap:6px;color:#aab3c5;font-size:.9rem}
input,select,button{font:inherit;color:inherit;background:#111a27;border:1px solid #39445a;border-radius:8px;padding:10px 12px}
input,select{width:100%;min-width:0}input[type=color]{height:42px;padding:4px}
button{cursor:pointer}button:hover{border-color:#a9bcff}button:disabled{opacity:.45;cursor:not-allowed}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
.layout{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(260px,.85fr);gap:16px;align-items:start}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.fields h3{grid-column:1/-1;margin:10px 0 0;font-size:.95rem;color:#edf0f7}
.full{grid-column:1/-1}.muted{color:#aab3c5;font-size:.9rem}
#status{min-height:24px}#status[data-kind=error]{color:#ffaaaa}#status[data-kind=success]{color:#8ce0ac}
#design-list{display:grid;gap:8px;max-height:460px;overflow:auto}
.design-option{text-align:left;width:100%;display:flex;justify-content:space-between;gap:8px}
.design-option[aria-pressed=true]{border-color:#a9bcff;background:#26334a}
#preview{display:grid;place-items:center;min-height:300px;border:1px solid #39445a;border-radius:10px;background:radial-gradient(ellipse at 50% 38%,#27364c,#111a27 72%)}
#avatar{width:min(100%,250px);height:270px}
#preview-caption{text-align:center;margin:10px 0 0;color:#aab3c5}
#version{font-variant-numeric:tabular-nums}
@media(max-width:820px){.layout{grid-template-columns:1fr}}
@media(max-width:520px){body{padding:18px 12px 44px}.fields{grid-template-columns:1fr}.full,.fields h3{grid-column:1}}
</style>
</head>
<body><main id="character-designer">
<header><div><h1>Character Designer</h1><p>Create and edit reusable character designs independently of any story scene.</p></div><nav><a href="/scene-studio">Scene Studio</a> · <a href="/studio">Full Studio</a></nav></header>
<section class="panel">
<h2>Character library</h2>
<div class="toolbar">
<label style="flex:1;min-width:180px">Search designs<input id="search" type="search" placeholder="Name or design ID"></label>
<button id="search-button" type="button">Search</button>
<button id="new-button" type="button">New design</button>
</div>
<div id="design-list" aria-label="Saved character designs"><p class="muted">Loading character library…</p></div>
<p id="library-status" class="muted" role="status" aria-live="polite"></p>
</section>
<div class="layout">
<section class="panel">
<div class="toolbar" style="justify-content:space-between">
<h2 id="editor-title">New character design</h2>
<span id="version" class="muted">Not saved</span>
</div>
<form id="design-form">
<div class="fields">
<h3>Identity</h3>
<label>Design ID<input id="design-id" name="id" required maxlength="64" pattern="[a-zA-Z0-9_-]+" placeholder="mara_design"></label>
<label>Character name<input id="name" name="name" required maxlength="80" placeholder="Mara"></label>
<h3>Body and face</h3>
<label>Head radius<input id="head-radius" type="number" min="1" max="200" step="1" value="24"></label>
<label>Face shape<select id="face-shape"><option value="round">Round</option><option value="oval">Oval</option><option value="square">Square</option></select></label>
<label>Torso width<input id="torso-width" type="number" min="1" max="300" step="1" value="42"></label>
<label>Torso height<input id="torso-height" type="number" min="1" max="400" step="1" value="58"></label>
<label>Skin color<input id="skin-color" type="color" value="#E8B98A"></label>
<label>Outline color<input id="outline-color" type="color" value="#20242B"></label>
<h3>Hair and eyes</h3>
<label>Hair style<select id="hair-style"><option value="short">Short</option><option value="swept">Swept</option><option value="curly">Curly</option><option value="long">Long</option><option value="bun">Bun</option><option value="bald">Bald</option></select></label>
<label>Hair color<input id="hair-color" type="color" value="#382820"></label>
<label>Eye color<input id="eye-color" type="color" value="#20242B"></label>
<h3>Clothing</h3>
<label>Clothing style<select id="clothing-style"><option value="tunic">Tunic</option><option value="jacket">Jacket</option><option value="coat">Coat</option><option value="robe">Robe</option></select></label>
<label>Clothing color<input id="clothing-color" type="color" value="#477DB8"></label>
<label>Accent color<input id="clothing-accent-color" type="color" value="#F0C75E"></label>
<label>Shape<select id="shape"><option value="geometric">Geometric</option></select></label>
<label class="full">Optional image asset ID<input id="asset-id" maxlength="80" pattern="[a-zA-Z0-9_-]*" placeholder="asset_character_portrait"></label>
</div>
<div class="toolbar">
<button id="save-button" type="submit">Create design</button>
<button id="reset-button" type="button">Reset fields</button>
</div>
<p id="status" role="status" aria-live="polite">Create a new design or select one from your library.</p>
</form>
</section>
<aside class="panel">
<h2>Design preview</h2>
<p class="muted">A live shape-and-palette preview of the editable character properties.</p>
<div id="preview">
<svg id="avatar" viewBox="0 0 220 260" role="img" aria-label="Character design preview">
<path id="preview-torso" d="M61 122 Q110 105 159 122 L177 226 Q110 245 43 226 Z" fill="#477DB8" stroke="#20242B" stroke-width="5"/>
<path id="preview-neck" d="M93 111 L127 111 L127 145 L93 145 Z" fill="#E8B98A" stroke="#20242B" stroke-width="4"/>
<ellipse id="preview-head" cx="110" cy="76" rx="47" ry="54" fill="#E8B98A" stroke="#20242B" stroke-width="5"/>
<path id="preview-hair" d="M63 78 Q55 19 110 18 Q166 18 157 78 Q142 44 110 43 Q82 43 63 78Z" fill="#382820"/>
<circle id="preview-left-eye" cx="92" cy="80" r="4" fill="#20242B"/>
<circle id="preview-right-eye" cx="128" cy="80" r="4" fill="#20242B"/>
<path id="preview-accent" d="M110 153 L110 220" stroke="#F0C75E" stroke-width="6" stroke-linecap="round"/>
</svg>
</div>
<p id="preview-caption">New character design</p>
</aside>
</div>
</main>
<script type="module" src="/static/character-designer.js"></script>
</body></html>"""
    )
