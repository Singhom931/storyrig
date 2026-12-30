from __future__ import annotations

import atexit
import base64
import mimetypes
import os
import re
import sys
import threading
from pathlib import Path
from queue import Queue
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname


def _chromium_gpu_renderer(info: dict[str, object]) -> tuple[str, bool]:
    """Return Chromium's active GL renderer and whether it is NVIDIA hardware."""
    gpu = info.get("gpu")
    if not isinstance(gpu, dict):
        return "GPU details unavailable", False
    attributes = gpu.get("auxAttributes")
    if not isinstance(attributes, dict):
        attributes = {}
    renderer = str(attributes.get("glRenderer") or "").strip()
    vendor = str(attributes.get("glVendor") or "").strip()
    active_device = " ".join(part for part in (renderer, vendor) if part)
    lowered = active_device.lower()
    if any(
        marker in lowered
        for marker in ("swiftshader", "llvmpipe", "softpipe", "software rasterizer")
    ):
        return f"software: {renderer or vendor or 'unknown renderer'}", False
    if "nvidia" in lowered:
        return renderer or vendor, True
    if active_device:
        return renderer or vendor, False
    return "GPU details unavailable", False


def _env_enabled(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


class _RasterTask:
    def __init__(self, svg: str, width: int, height: int, destination: Path) -> None:
        self.svg = svg
        self.width = width
        self.height = height
        self.destination = destination
        self.finished = threading.Event()
        self.error: BaseException | None = None


def _inline_file_references(svg: str) -> str:
    """Inline local SVG image references so the isolated browser needs no file access."""
    pattern = re.compile(
        r"""(?P<prefix>\b(?:href|xlink:href)\s*=\s*)(?P<quote>['"])"""
        r"""(?P<uri>file://[^'"]+)(?P=quote)""",
        re.IGNORECASE,
    )

    def replace(match: re.Match[str]) -> str:
        parsed = urlparse(match.group("uri"))
        if parsed.netloc not in {"", "localhost"}:
            raise ValueError("Chromium rasterization does not allow remote file hosts.")
        path_text = unquote(parsed.path)
        if sys.platform == "win32" and re.match(r"^/[A-Za-z]:", path_text):
            path_text = path_text[1:]
        local_path = Path(url2pathname(path_text))
        if not local_path.is_file():
            raise ValueError(f"SVG image asset is missing: {local_path.name}")
        mime_type = mimetypes.guess_type(local_path.name)[0] or "application/octet-stream"
        encoded = base64.b64encode(local_path.read_bytes()).decode("ascii")
        return (
            f'{match.group("prefix")}{match.group("quote")}'
            f"data:{mime_type};base64,{encoded}{match.group('quote')}"
        )

    return pattern.sub(replace, svg)


class _ChromiumRasterWorker:
    """One long-lived Chromium instance; Playwright stays on its owning thread."""

    def __init__(self) -> None:
        self._tasks: Queue[_RasterTask | None] = Queue()
        self._ready = threading.Event()
        self._startup_error: BaseException | None = None
        self.renderer = "Chromium"
        self._thread = threading.Thread(
            target=self._run,
            name="storyrig-chromium-raster",
            daemon=True,
        )
        self._thread.start()
        if not self._ready.wait(timeout=45):
            raise RuntimeError("Chromium raster worker did not start within 45 seconds.")
        if self._startup_error is not None:
            cause = self._startup_error
            raise RuntimeError(
                "Could not start the Chromium SVG rasterizer "
                f"({type(cause).__name__}: {cause}). Check that the Python "
                "environment running the StoryRig render worker has the optional "
                'dependency installed with pip install -e ".[chromium-raster]" '
                "and that its Playwright Chromium browser is installed with "
                "python -m playwright install chromium."
            ) from cause

    def _run(self) -> None:
        try:
            from playwright.sync_api import sync_playwright

            launch_args = ["--disable-dev-shm-usage"]
            require_nvidia = _env_enabled("STORYRIG_CHROMIUM_REQUIRE_GPU")
            gpu_requested = _env_enabled("STORYRIG_CHROMIUM_GPU") or require_nvidia
            if gpu_requested:
                launch_args.extend(["--enable-gpu", "--ignore-gpu-blocklist"])
            if sys.platform.startswith("linux"):
                launch_args.append("--no-sandbox")
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True, args=launch_args)
                if gpu_requested:
                    try:
                        cdp = browser.new_browser_cdp_session()
                        details = cdp.send("SystemInfo.getInfo")
                        renderer, is_nvidia = _chromium_gpu_renderer(details)
                        self.renderer = f"Chromium ({renderer})"
                    except Exception as exc:
                        renderer, is_nvidia = "GPU details unavailable", False
                        self.renderer = f"Chromium ({renderer})"
                        if require_nvidia:
                            raise RuntimeError(
                                "Chromium GPU verification failed; "
                                "SystemInfo.getInfo was unavailable."
                            ) from exc
                    if require_nvidia and not is_nvidia:
                        raise RuntimeError(
                            "STORYRIG_CHROMIUM_REQUIRE_GPU is enabled, but Chromium "
                            f"is not using a verified NVIDIA renderer ({renderer}). "
                            "Check the GPU driver and Chromium launch environment."
                        )
                page = browser.new_page(viewport={"width": 1280, "height": 720})
                page.route("http://**/*", lambda route: route.abort())
                page.route("https://**/*", lambda route: route.abort())
                page.set_content(
                    "<!doctype html><html><head><style>"
                    "html,body{margin:0;padding:0;width:100%;height:100%;"
                    "overflow:hidden;background:transparent}"
                    "body > svg{display:block}"
                    "</style></head><body></body></html>"
                )
                self._ready.set()
                try:
                    while True:
                        task = self._tasks.get()
                        if task is None:
                            break
                        try:
                            page.set_viewport_size(
                                {"width": task.width, "height": task.height}
                            )
                            svg = _inline_file_references(task.svg)
                            page.evaluate(
                                "(markup) => { document.body.innerHTML = markup; }",
                                svg,
                            )
                            page.evaluate(
                                """async () => {
                                    await document.fonts.ready;
                                    await Promise.all(Array.from(document.images, image =>
                                        image.decode().catch(() => undefined)
                                    ));
                                    await Promise.all(Array.from(
                                        document.querySelectorAll("image"),
                                        element => {
                                            const source = element.getAttribute("href") ||
                                                element.getAttributeNS(
                                                    "http://www.w3.org/1999/xlink", "href"
                                                );
                                            if (!source || !source.startsWith("data:")) return;
                                            const image = new Image();
                                            image.src = source;
                                            return image.decode().catch(() => undefined);
                                        }
                                    ));
                                    await new Promise(requestAnimationFrame);
                                }"""
                            )
                            page.screenshot(
                                path=str(task.destination),
                                type="png",
                                omit_background=True,
                                animations="disabled",
                            )
                        except BaseException as exc:
                            task.error = exc
                        finally:
                            task.finished.set()
                finally:
                    browser.close()
        except BaseException as exc:
            self._startup_error = exc
            self._ready.set()

    def rasterize(
        self, svg: str, width: int, height: int, destination: Path
    ) -> str:
        task = _RasterTask(svg, width, height, destination)
        self._tasks.put(task)
        if not task.finished.wait(timeout=120):
            raise RuntimeError("Chromium SVG rasterization exceeded 120 seconds.")
        if task.error is not None:
            raise RuntimeError(
                f"Chromium SVG rasterization failed: {task.error}"
            ) from task.error
        return self.renderer

    def close(self) -> None:
        if self._thread.is_alive():
            self._tasks.put(None)
            self._thread.join(timeout=10)


_worker: _ChromiumRasterWorker | None = None
_worker_lock = threading.Lock()


def rasterize_svg_chromium(
    svg: str, width: int, height: int, destination: Path
) -> str:
    global _worker
    if _worker is None:
        with _worker_lock:
            if _worker is None:
                _worker = _ChromiumRasterWorker()
    return _worker.rasterize(svg, width, height, destination)


def _shutdown() -> None:
    if _worker is not None:
        _worker.close()


atexit.register(_shutdown)
