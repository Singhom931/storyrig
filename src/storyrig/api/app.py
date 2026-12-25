from contextlib import asynccontextmanager

from fastapi import FastAPI

from storyrig import __version__
from storyrig.api.render_jobs import recover_and_schedule_render_jobs
from storyrig.api.render_jobs import router as render_jobs_router
from storyrig.api.routes import router


@asynccontextmanager
async def lifespan(_: FastAPI):
    recover_and_schedule_render_jobs()
    yield


app = FastAPI(
    title="StoryRig API",
    version=__version__,
    description="API for procedural 2D storytelling, characters, and scene plans.",
    lifespan=lifespan,
)
app.include_router(router)
app.include_router(render_jobs_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}
