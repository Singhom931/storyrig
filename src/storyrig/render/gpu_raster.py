from __future__ import annotations

# ruff: noqa: I001 -- Ruff repeatedly flags this valid, alphabetized stdlib import block.

import base64
import concurrent.futures
import functools
import mimetypes
import os
import pathlib
import queue
import re
import threading


_FILE_HREF = re.compile(
    r"""(?P<prefix>href|xlink:href)=(?P<quote>["'])(?P<url>file://[^"']+)(?P=quote)"""
)
_STOP = object()


@functools.lru_cache(maxsize=256)
def _file_data_uri(path_text: str, modified_ns: int, size: int) -> str:
    path = pathlib.Path(path_text)
    mime_type = mimetypes.guess_type(path.name)[0]
    if mime_type not in {"image/png", "image/jpeg", "image/webp", "image/gif"}:
        raise RuntimeError(
            f"GPU SVG renderer does not support local image type: {path.name}"
        )
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def embed_local_svg_images(svg: bytes) -> bytes:
    """Inline renderer-owned file:// image references for Skia's SVG resource loader."""
    text = svg.decode("utf-8")

    def replace(match: re.Match[str]) -> str:
        from urllib.parse import unquote, urlparse

        parsed = urlparse(match.group("url"))
        path_text = unquote(parsed.path)
        if parsed.netloc:
            path_text = f"//{parsed.netloc}{path_text}"
        # pathlib on Windows accepts /C:/... poorly as an absolute drive path.
        if len(path_text) >= 3 and path_text[0] == "/" and path_text[2] == ":":
            path_text = path_text[1:]
        path = pathlib.Path(path_text)
        if not path.is_file():
            raise RuntimeError(f"GPU SVG image asset does not exist: {path}")
        stat = path.stat()
        data_uri = _file_data_uri(str(path), stat.st_mtime_ns, stat.st_size)
        return (
            f'{match.group("prefix")}={match.group("quote")}'
            f'{data_uri}{match.group("quote")}'
        )

    return _FILE_HREF.sub(replace, text).encode("utf-8")


class _RenderTask:
    def __init__(self, svg: bytes, width: int, height: int, output: pathlib.Path) -> None:
        self.svg = svg
        self.width = width
        self.height = height
        self.output = output
        self.future: concurrent.futures.Future[None] = concurrent.futures.Future()


class _SkiaGpuWorker:
    """Own one persistent GLFW/Skia context on a single thread for its lifetime."""

    def __init__(self) -> None:
        self._tasks: queue.Queue[_RenderTask | object] = queue.Queue()
        self._ready = threading.Event()
        self._startup_error: Exception | None = None
        self._thread = threading.Thread(
            target=self._run, name="storyrig-skia-gpu", daemon=True
        )
        self._thread.start()
        if not self._ready.wait(timeout=30):
            raise RuntimeError("Timed out initializing the persistent Skia GPU context.")
        if self._startup_error is not None:
            raise RuntimeError(
                f"Could not initialize Skia GPU renderer: {self._startup_error}"
            ) from self._startup_error

    def render(self, svg: bytes, width: int, height: int, output: pathlib.Path) -> None:
        task = _RenderTask(embed_local_svg_images(svg), width, height, output)
        self._tasks.put(task)
        task.future.result()

    def _run(self) -> None:
        glfw = None
        window = None
        context = None
        try:
            import glfw as glfw_module
            import skia

            glfw = glfw_module
            if not glfw.init():
                raise RuntimeError("GLFW could not initialize an OpenGL context.")
            glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
            glfw.window_hint(glfw.STENCIL_BITS, 8)
            glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
            glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
            window = glfw.create_window(1, 1, "StoryRig GPU renderer", None, None)
            if not window:
                raise RuntimeError("GLFW could not create a hidden OpenGL 3.3 context.")
            glfw.make_context_current(window)

            from OpenGL import GL

            renderer_raw = GL.glGetString(GL.GL_RENDERER)
            renderer = (
                renderer_raw.decode("utf-8", errors="replace")
                if renderer_raw
                else "unknown"
            )
            context = skia.GrDirectContext.MakeGL()
            if context is None:
                raise RuntimeError("Skia could not create a GPU context.")
            if "nvidia" not in renderer.lower() and os.environ.get(
                "STORYRIG_GPU_ALLOW_NON_NVIDIA", "0"
            ) != "1":
                raise RuntimeError(
                    f"OpenGL selected {renderer!r}, not an NVIDIA GPU. "
                    "Set Windows Graphics Settings to High performance for Python, "
                    "or set STORYRIG_GPU_ALLOW_NON_NVIDIA=1 for diagnostics."
                )
            self.renderer = renderer
            surfaces: dict[tuple[int, int], object] = {}
            self._ready.set()

            while True:
                task = self._tasks.get()
                if task is _STOP:
                    break
                assert isinstance(task, _RenderTask)
                if not task.future.set_running_or_notify_cancel():
                    continue
                try:
                    stream = skia.MemoryStream.MakeCopy(task.svg)
                    dom = skia.SVGDOM.MakeFromStream(stream)
                    if dom is None:
                        raise RuntimeError("Skia could not parse the SVG document.")
                    dom.setContainerSize(skia.Size.Make(task.width, task.height))
                    dimensions = (task.width, task.height)
                    surface = surfaces.get(dimensions)
                    if surface is None:
                        info = skia.ImageInfo.MakeN32Premul(task.width, task.height)
                        surface = skia.Surface.MakeRenderTarget(
                            context, skia.Budgeted.kNo, info
                        )
                        if surface is None:
                            raise RuntimeError(
                                "Skia could not allocate a GPU render target."
                            )
                        surfaces[dimensions] = surface
                    canvas = surface.getCanvas()
                    canvas.clear(skia.ColorTRANSPARENT)
                    dom.render(canvas)
                    surface.flushAndSubmit()
                    image = surface.makeImageSnapshot()
                    if image is None:
                        raise RuntimeError("Skia could not create the rendered image snapshot.")
                    # GPU-backed snapshots may not encode directly on some skia-python
                    # builds. Copy to raster memory before PNG encoding.
                    raster_image = image.makeRasterImage()
                    if raster_image is None:
                        raise RuntimeError(
                            "Skia could not read back the GPU image into raster memory."
                        )
                    encoded = raster_image.encodeToData()
                    if encoded is None:
                        raise RuntimeError("Skia raster-image PNG encoding returned no data.")
                    task.output.write_bytes(bytes(encoded))
                    task.future.set_result(None)
                except Exception as exc:
                    task.future.set_exception(exc)
        except Exception as exc:
            self._startup_error = exc
            self._ready.set()
        finally:
            if context is not None:
                context.abandonContext()
            if glfw is not None:
                if window is not None:
                    glfw.destroy_window(window)
                glfw.terminate()

    def close(self) -> None:
        self._tasks.put(_STOP)
        self._thread.join(timeout=5)


_worker: _SkiaGpuWorker | None = None
_worker_lock = threading.Lock()


def _get_worker() -> _SkiaGpuWorker:
    global _worker
    if _worker is None:
        with _worker_lock:
            if _worker is None:
                _worker = _SkiaGpuWorker()
    return _worker


def rasterize_svg_gpu(svg: bytes, width: int, height: int, output: pathlib.Path) -> str:
    """Rasterize one SVG through the process-wide persistent OpenGL context."""
    worker = _get_worker()
    worker.render(svg, width, height, output)
    return worker.renderer
