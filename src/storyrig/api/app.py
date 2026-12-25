from fastapi import FastAPI

from storyrig import __version__
from storyrig.api.routes import router

app = FastAPI(title="StoryRig API", version=__version__,
              description="API for procedural 2D storytelling, characters, and scene plans.")
app.include_router(router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}
