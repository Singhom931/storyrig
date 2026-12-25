import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from storyrig import __version__
from storyrig.api.ai import router as ai_router
from storyrig.asset_library import asset_library_page  # noqa: I001
from storyrig.api.dialogue_jobs import recover_and_schedule_dialogue_jobs
from storyrig.api.dialogue_jobs import router as dialogue_jobs_router
from storyrig.api.render_jobs import (
    recover_and_schedule_render_jobs,
    run_retention_sweeper,
)
from storyrig.api.render_jobs import router as render_jobs_router
from storyrig.api.routes import router
from storyrig.creator import creator_page
from storyrig.studio import studio_page


@asynccontextmanager
async def lifespan(_: FastAPI):
    recover_and_schedule_render_jobs()
    recover_and_schedule_dialogue_jobs()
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
app.include_router(ai_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.get("/create", include_in_schema=False)
def creator_workspace():
    """Serve the prompt-first creative generation workspace."""
    return creator_page()


@app.get("/assets", include_in_schema=False)
def asset_library():
    """Serve the browser-based image asset library."""
    return asset_library_page()


@app.get("/studio", include_in_schema=False)
def director_studio():
    """Serve the project editing and production workspace."""
    return studio_page()
