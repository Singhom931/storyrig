# ruff: noqa: E501
from fastapi.responses import HTMLResponse


def scene_studio_page() -> HTMLResponse:
    """Serve the incremental TypeScript scene-composition editor."""
    return HTMLResponse(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · Scene Studio</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#edf0f7;background:#10131b}
*{box-sizing:border-box}
body{margin:0;padding:28px 20px 64px}
main{max-width:1120px;margin:auto}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.05em;margin:0}
h2{font-size:1.1rem;margin:0}
p{color:#aab3c5;line-height:1.55}
a{color:#a9bcff}
.toolbar,.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.panel{margin:18px 0;padding:18px;border:1px solid #30394b;border-radius:13px;background:#191f2b}
.toolbar{margin:22px 0}
label{display:grid;gap:6px;color:#aab3c5;font-size:.9rem}
select,input,button{font:inherit;color:inherit;background:#111a27;border:1px solid #39445a;border-radius:8px;padding:10px 12px}
select,input{width:100%}
button{cursor:pointer}
button:hover{border-color:#a9bcff}
button:disabled{opacity:.45;cursor:not-allowed}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
.controls{display:grid;grid-template-columns:2fr 2fr auto auto;gap:12px;align-items:end}
#scene-status{min-height:26px;color:#aab3c5}
#scene-status[data-kind=error]{color:#ffaaaa}
#scene-status[data-kind=success]{color:#8ce0ac}
#scene-stage{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;background:#0b1018;border:1px solid #39445a;border-radius:9px;touch-action:none}
#scene-preview{display:block;width:100%;height:100%;object-fit:fill}
#scene-preview[hidden]{display:none}
#scene-handles{position:absolute;inset:0;pointer-events:none}
.character-handle{position:absolute;transform:translate(-50%,-50%);min-width:34px;padding:6px 9px;border:2px solid #d6e8ff;border-radius:999px;background:#315b85;color:#fff;font-size:.8rem;white-space:nowrap;touch-action:none;pointer-events:auto;cursor:grab;box-shadow:0 2px 8px #0009}
.character-handle:active{cursor:grabbing;background:#4778ad}
.charai-character-handle{background:#57447b;border-color:#d9c9ff}
.charai-character-handle:active{background:#765ba5}
.character-handle:focus-visible{outline:3px solid #fff;outline-offset:3px}
#character-placements{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:12px}
.character-card{min-width:0;border:1px solid #39445a;border-radius:10px;padding:14px}
.character-card legend{padding:0 6px;font-weight:650;color:#edf0f7}
.placement-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.placement-grid input{min-width:0}
.expression-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.expression-grid label{display:grid;gap:6px}
.expression-grid input[type=range]{width:100%;padding:0;accent-color:#a9bcff}
.expression-grid output{color:#edf0f7;font-size:.85rem;font-variant-numeric:tabular-nums}
.library-controls{display:grid;grid-template-columns:2fr 2fr 2fr auto auto;gap:10px;align-items:end}
#character-library-status{min-height:22px}
.muted{color:#aab3c5;font-size:.9rem}
@media(max-width:760px){.controls,.library-controls{grid-template-columns:1fr 1fr}.controls button,.library-controls button{width:100%}}
@media(max-width:480px){body{padding:20px 12px 44px}.controls,.library-controls{grid-template-columns:1fr}.placement-grid{grid-template-columns:1fr 1fr}.expression-grid{grid-template-columns:1fr 1fr}}
</style>
</head>
<body><main id="scene-studio">
<header><div><h1>Scene Studio</h1><p>Adjust native characters and saved CharAI skins or puppets, preview their placements and performances, and save a versioned scene layout.</p></div><a href="/studio">Open full Studio ↗</a></header>
<section class="panel">
<h2>Choose a project and scene</h2>
<div class="controls">
<label>Story project<select id="scene-project"><option value="">Loading projects…</option></select></label>
<label>Story scene<select id="scene-choice"><option value="">Choose a project first…</option></select></label>
<button id="scene-reload" type="button">Reload project</button>
<button id="scene-reset" type="button">Reset scene</button>
</div>
<div class="toolbar">
<button id="scene-render" type="button">Render preview</button>
<button id="scene-save" type="button" disabled>Save scene layouts</button>
<span id="scene-version" class="muted">No composition loaded</span>
</div>
<p id="scene-status" role="status" aria-live="polite">Loading projects…</p>
</section>
<section class="panel">
<h2>Scene preview</h2>
<p class="muted">The renderer uses the saved scene's camera framing. Drag a marker, or focus it and use arrow keys; hold Shift for 50-unit steps. Numeric controls remain available.</p>
<div id="scene-stage" aria-label="Interactive scene stage">
<img id="scene-preview" alt="Rendered scene composition preview" hidden>
<div id="scene-handles" aria-label="Draggable character positions"></div>
</div>
</section>
<section class="panel" id="character-library">
<h2>Reusable character designs</h2>
<p class="muted">Save a scene character as a reusable design, then apply a saved design to another character. Applying copies visual attributes while preserving the story character ID and name. Save the scene layout to persist the change.</p>
<div class="library-controls">
<label>Search saved designs<input id="character-library-search" type="search" placeholder="Search by name or ID"></label>
<label>Saved design<select id="character-library-choice"><option value="">Choose a saved design…</option></select></label>
<label>Apply to scene character<select id="character-library-target"><option value="">Choose a character…</option></select></label>
<button id="character-library-search-button" type="button">Search</button>
<button id="character-library-apply" type="button" disabled>Apply design</button>
</div>
<div class="toolbar">
<button id="character-library-save" type="button" disabled>Save selected character as new design</button>
<span id="character-library-count" class="muted">Loading saved designs…</span>
</div>
<p id="character-library-status" class="muted" role="status" aria-live="polite">Loading saved designs…</p>
</section>
<section class="panel" id="scene-template-library">
<h2>Reusable scene templates</h2>
<p class="muted">Apply a template's environment, free-standing props, canvas, and camera to the selected scene. Character placement is copied only for matching story character IDs. Existing character definitions, rigs, and unmatched story characters are preserved. Changes remain local until you save the scene layout.</p>
<div class="library-controls">
<label>Search templates<input id="scene-template-search" type="search" placeholder="Name, ID, or description"></label>
<label>Saved scene template<select id="scene-template-choice"><option value="">Choose a template…</option></select></label>
<button id="scene-template-search-button" type="button">Search</button>
<button id="scene-template-apply" type="button" disabled>Apply layout to scene</button>
</div>
<div class="toolbar">
<span id="scene-template-count" class="muted">Loading scene templates…</span>
</div>
<p id="scene-template-status" class="muted" role="status" aria-live="polite">Choose a story project and scene to apply a template.</p>
</section>
<section class="panel" id="scene-asset-props">
<h2>Add an image asset as a loose prop</h2>
<p class="muted">Search the Asset Library and select an image. Its license and attribution are shown before you add it. The prop definition is stored in the reusable prop library; its scene position remains local until you save the scene layout.</p>
<div class="library-controls">
<label>Search image assets<input id="scene-prop-asset-search" type="search" placeholder="Search by name or ID"></label>
<label>Available image assets<select id="scene-prop-asset-choice"><option value="">Loading image assets…</option></select></label>
<button id="scene-prop-asset-search-button" type="button">Search assets</button>
<span id="scene-prop-asset-count" class="muted">Loading image assets…</span>
</div>
<div class="library-controls">
<label>Image asset ID<input id="scene-prop-asset-id" maxlength="80" pattern="[a-zA-Z0-9_-]+" placeholder="asset_lantern"></label>
<label>Prop name<input id="scene-prop-name" maxlength="100" placeholder="Lantern"></label>
<label>Width<input id="scene-prop-width" type="number" min="1" max="7680" value="96"></label>
<label>Height<input id="scene-prop-height" type="number" min="1" max="4320" value="128"></label>
<label>X position<input id="scene-prop-x" type="number" value="640"></label>
<label>Y position<input id="scene-prop-y" type="number" value="520"></label>
<label>Rotation (degrees)<input id="scene-prop-angle" type="number" value="0" step="any"></label>
<label>Layer order<input id="scene-prop-z" type="number" value="5" step="1"></label>
<label>Fallback tint<input id="scene-prop-color" type="color" value="#FFFFFF"></label>
<button id="scene-prop-add" type="button">Add asset prop</button>
</div>
<p id="scene-prop-status" class="muted" role="status" aria-live="polite">Choose a scene and enter an image asset ID.</p>
</section>
<section class="panel">
<h2>Character placement</h2>
<p class="muted">Edit X/Y position, layer order, facing, and mouth expression. Changes stay local until saved; a version conflict requires reloading before retrying.</p>
<div id="character-placements"><p class="muted">Choose a project scene to edit its characters.</p></div>
</section>
</main>
<script type="module" src="/static/scene-studio.js"></script>
</body></html>"""
    )
