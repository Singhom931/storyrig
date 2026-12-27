# Ruff's line-length rule does not apply to embedded HTML and CSS.
# ruff: noqa: E501

from fastapi.responses import HTMLResponse


def project_browser_page() -> HTMLResponse:
    """Serve the read-only TypeScript Studio project browser."""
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
button:disabled{cursor:wait;opacity:.65}
button:hover{border-color:#a9bcff}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid #a9bcff;outline-offset:3px}
#status{min-height:28px;color:#aab3c5}
#projects{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}
.project{border:1px solid #30394b;border-radius:13px;background:#191f2b;padding:18px;display:flex;flex-direction:column;gap:12px;min-width:0}
.project h2{font-size:1.1rem;margin:0;overflow-wrap:anywhere}
.meta{display:flex;gap:8px;flex-wrap:wrap;color:#aab3c5;font-size:.88rem}
.pill{border:1px solid #52617c;border-radius:999px;padding:3px 9px;color:#dbe4ff}
.actions{display:flex;align-items:center;gap:12px;margin-top:auto;flex-wrap:wrap}
#pager{display:flex;align-items:center;justify-content:center;gap:14px;margin:24px 0}
#detail{margin-top:28px;border:1px solid #39445a;border-radius:13px;padding:18px;background:#151b26}
#detail[hidden]{display:none}
#detail h2{margin-top:0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:520px;overflow:auto;background:#0c1018;border-radius:9px;padding:14px;color:#dce4f7}
#scene-inspector{margin-top:22px}
#scene-inspector[hidden]{display:none}
#scene-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:14px}
.scene-card{display:flex;flex-direction:column;gap:10px;min-width:0;padding:14px;border:1px solid #30394b;border-radius:11px;background:#101722}
.scene-card h4{margin:0;overflow-wrap:anywhere}
.scene-card p{margin:0;font-size:.9rem}
.scene-preview{display:block;width:100%;height:auto;max-height:360px;object-fit:contain;background:#0b1018;border:1px solid #30394b;border-radius:8px}
.scene-preview[hidden]{display:none}
@media(prefers-reduced-motion:no-preference){button{transition:border-color .15s ease}}
</style>
</head>
<body><main id="project-browser">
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
<section id="detail" aria-live="polite" hidden>
<button id="close-detail" type="button">Close details</button>
<h2 id="detail-title"></h2>
<p class="subtle" id="detail-meta"></p>
<h3>Brief and draft</h3>
<pre id="detail-json"></pre>
<section id="scene-inspector" aria-label="Scene composition inspector" hidden>
<h3>Scene compositions</h3>
<p id="scene-status" class="subtle" role="status" aria-live="polite"></p>
<div id="scene-list"></div>
</section>
</section>
</main>
<script type="module" src="/static/project-browser.js"></script>
</body></html>"""
    )
