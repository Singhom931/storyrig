import asyncio
from contextlib import asynccontextmanager
from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from storyrig import __version__
from storyrig.animation_studio import animation_studio_page
from storyrig.api.ai import router as ai_router
from storyrig.api.animation import router as animation_router
from storyrig.api.charai import router as charai_router
from storyrig.api.dialogue_jobs import recover_and_schedule_dialogue_jobs
from storyrig.api.dialogue_jobs import router as dialogue_jobs_router
from storyrig.api.production_workflows import recover_and_schedule_production_workflows
from storyrig.api.production_workflows import router as production_workflows_router
from storyrig.api.render_jobs import (
    recover_and_schedule_render_jobs,
    run_retention_sweeper,
)
from storyrig.api.render_jobs import router as render_jobs_router
from storyrig.api.revisions import router as revisions_router
from storyrig.api.routes import router
from storyrig.api.scene_template_application import (
    router as scene_template_application_router,
)
from storyrig.asset_library import asset_library_page
from storyrig.charai_studio import charai_studio_page
from storyrig.creator import creator_page
from storyrig.debug_console import debug_console_page
from storyrig.project_browser import project_browser_page
from storyrig.prop_designer import prop_designer_page
from storyrig.scene_studio import scene_studio_page
from storyrig.scene_template_designer import scene_template_designer_page
from storyrig.studio import studio_page


@asynccontextmanager
async def lifespan(_: FastAPI):
    recover_and_schedule_render_jobs()
    recover_and_schedule_dialogue_jobs()
    recover_and_schedule_production_workflows()
    sweeper = asyncio.create_task(run_retention_sweeper())
    try:
        yield
    finally:
        sweeper.cancel()
        try:
            await sweeper
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="StoryRig API",
    version=__version__,
    description="API for procedural 2D storytelling, characters, and scene plans.",
    lifespan=lifespan,
)
app.include_router(router)
app.include_router(render_jobs_router)
app.include_router(dialogue_jobs_router)
app.include_router(production_workflows_router)
app.include_router(ai_router)
app.include_router(animation_router)
app.include_router(charai_router)
app.include_router(revisions_router)
app.include_router(scene_template_application_router)


@app.get("/", response_class=HTMLResponse, tags=["system"])
def route_directory() -> HTMLResponse:
    """Show the browser workspaces and every registered HTTP route."""
    workspaces = [
        ("/create", "Creator", "Generate story, character, scene, and dialogue drafts."),
        ("/projects", "Projects", "Browse saved stories and inspect their current draft state."),
        (
            "/debug",
            "Debug Console",
            "Inspect render-job stages, scene layers, camera inputs, timing, and failures.",
        ),
        ("/studio", "Studio", "Edit projects, scenes, timelines, dialogue, and production audio."),
        (
            "/scene-studio",
            "Scene Studio",
            "Edit character placement with the TypeScript scene composition editor.",
        ),
        (
            "/character-designer",
            "Character Studio",
            "Create detailed reusable humans, animals, and creatures with the CharAI engine.",
        ),
        (
            "/animation-studio",
            "Animation Studio",
            "Create prompt-driven CharAI performances and preview timed action beats.",
        ),
        (
            "/prop-designer",
            "Prop Designer",
            "Create and version reusable prop definitions independently of a scene.",
        ),
        (
            "/scene-template-designer",
            "Scene Template Designer",
            "Author and preview reusable scene templates independently of a story.",
        ),
        ("/assets", "Asset library", "Browse and manage imported/generated image assets."),
        ("/docs", "Interactive API docs", "Explore and try API requests with Swagger UI."),
        ("/redoc", "API reference", "Browse the API reference in ReDoc."),
        ("/openapi.json", "OpenAPI schema", "Download the machine-readable API schema."),
        ("/health", "Health check", "Check whether the API is responding."),
    ]
    workspace_cards = "".join(
        f'<a class="workspace" href="{path}"><strong>{escape(label)}</strong>'
        f'<span>{escape(description)}</span><code>{escape(path)}</code></a>'
        for path, label, description in workspaces
    )

    route_entries: set[tuple[str, str, str]] = set()
    # OpenAPI includes routes held by FastAPI's deferred router wrappers.
    for path, path_item in app.openapi().get("paths", {}).items():
        for method, operation in path_item.items():
            if method.upper() in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                name = operation.get("operationId") or operation.get("summary") or ""
                route_entries.add((method.upper(), path, name))

    # Also include browser routes and other endpoints excluded from OpenAPI.
    for route in app.routes:
        path = getattr(route, "path", None)
        methods = getattr(route, "methods", None)
        if not path or not methods or path == "/":
            continue
        for method in methods:
            if method not in {"HEAD", "OPTIONS"}:
                name = getattr(route, "name", "") or ""
                route_entries.add((method, path, name))

    route_rows = [
        f"<tr><td><code>{escape(method)}</code></td>"
        f"<td><code>{escape(path)}</code></td>"
        f"<td>{escape(name)}</td></tr>"
        for method, path, name in sorted(route_entries)
    ]
    directory_table = "".join(route_rows) or (
        '<tr><td colspan="3">No routes registered.</td></tr>'
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryRig · Route directory</title>
<style>
:root {{
  color-scheme: dark;
  font-family: Inter, ui-sans-serif, system-ui, sans-serif;
  background:#10131b;
  color:#edf0f7;
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; padding:40px 22px 72px; }}
main {{ max-width:1100px; margin:0 auto; }}
h1 {{ margin:0 0 8px; font-size:clamp(2rem,5vw,3.5rem); letter-spacing:-.05em; }}
p {{ color:#aab3c5; line-height:1.6; }}
header {{ margin-bottom:32px; }}
.grid {{
  display:grid;
  grid-template-columns:repeat(auto-fit,minmax(210px,1fr));
  gap:12px;
  margin:22px 0 42px;
}}
.workspace {{
  display:flex;
  flex-direction:column;
  gap:10px;
  padding:18px;
  border:1px solid #30394b;
  border-radius:14px;
  background:#191f2b;
  color:inherit;
  text-decoration:none;
}}
.workspace:hover {{ border-color:#8da8ff; transform:translateY(-1px); }}
.workspace span {{ color:#aab3c5; font-size:.92rem; line-height:1.5; }}
.workspace code {{ color:#9db4ff; }}
h2 {{ margin:38px 0 12px; font-size:1.35rem; }}
.table-wrap {{ overflow-x:auto; border:1px solid #30394b; border-radius:12px; }}
table {{ width:100%; border-collapse:collapse; min-width:620px; text-align:left; }}
th,td {{ padding:11px 14px; border-bottom:1px solid #30394b; vertical-align:top; }}
th {{ color:#aab3c5; font-size:.8rem; text-transform:uppercase; letter-spacing:.08em; }}
td code {{ color:#d6ddf0; overflow-wrap:anywhere; }}
tr:last-child td {{ border-bottom:0; }}
small {{ color:#8994aa; }}
</style>
</head>
<body><main>
<header><h1>StoryRig</h1>
<p>Local storytelling, scene composition, animation, assets, dialogue, and video production.</p>
<p><small>Version {escape(__version__)} · This page lists the browser workspaces
and routes currently registered by the running server.</small></p>
</header>
<h2>Open a workspace</h2>
<section class="grid">{workspace_cards}</section>
<h2>All registered routes</h2>
<p>API routes are listed with their HTTP methods. Paths containing parameters
such as <code>{{story_id}}</code> need a real ID; use the interactive API docs
 to supply one.</p>
<div class="table-wrap"><table><thead><tr><th>Method</th><th>Path</th><th>Endpoint</th></tr></thead>
<tbody>{directory_table}</tbody></table></div>
</main></body></html>"""
    return HTMLResponse(html)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.get("/debug", response_class=HTMLResponse, include_in_schema=False)
def debug_console():
    """Serve the opt-in render pipeline inspector."""
    return debug_console_page()


@app.get("/create", include_in_schema=False)
def creator_workspace():
    """Serve the prompt-first creative generation workspace."""
    return creator_page()


@app.get("/projects", response_class=HTMLResponse, include_in_schema=False)
def project_browser():
    """Serve the read-only project browser."""
    return project_browser_page()


@app.get("/static/{asset_name}", include_in_schema=False)
def frontend_asset(asset_name: str) -> FileResponse:
    """Serve only the compiled TypeScript browser modules packaged with StoryRig."""
    if asset_name not in {
        "api.js",
        "project-browser.js",
        "scene-studio.js",
        "character-designer.js",
        "prop-designer.js",
        "scene-template-designer.js",
        "charai-engine.js",
        "charai-library-humans.js",
        "charai-library-puppets.js",
        "charai-actions.js",
    }:
        raise HTTPException(status_code=404, detail="Frontend asset not found.")
    asset_path = Path(__file__).resolve().parent.parent / "static" / asset_name
    if not asset_path.is_file():
        raise HTTPException(
            status_code=503,
            detail=(
                "Frontend assets are not built. Run 'npm install' and 'npm run build' "
                "in the frontend directory, then restart StoryRig."
            ),
        )
    return FileResponse(asset_path, media_type="text/javascript")


@app.get("/scene-studio", response_class=HTMLResponse, include_in_schema=False)
def scene_studio_workspace():
    """Serve the incremental TypeScript scene composition editor."""
    return scene_studio_page()


@app.get("/animation-studio", response_class=HTMLResponse, include_in_schema=False)
def animation_studio_workspace():
    """Serve the prompt-first CharAI animation authoring workspace."""
    return animation_studio_page()


@app.get("/character-designer", response_class=HTMLResponse, include_in_schema=False)
@app.get("/charai-studio", response_class=HTMLResponse, include_in_schema=False)
def character_designer_workspace():
    """Serve the primary CharAI-backed reusable character authoring workspace."""
    return charai_studio_page()


@app.get("/prop-designer", response_class=HTMLResponse, include_in_schema=False)
def prop_designer_workspace():
    """Serve the standalone reusable prop authoring workspace."""
    return prop_designer_page()


@app.get(
    "/scene-template-designer",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def scene_template_designer_workspace():
    """Serve the standalone scene-template authoring workspace."""
    return scene_template_designer_page()


@app.get("/assets", include_in_schema=False)
def asset_library():
    """Serve the browser-based image asset library."""
    return asset_library_page()


@app.get("/studio", include_in_schema=False)
def director_studio():
    """Serve the project editing and production workspace."""
    return studio_page()
