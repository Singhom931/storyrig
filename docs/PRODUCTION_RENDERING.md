# Production rendering

StoryRig can use NVIDIA NVENC for H.264 MP4 encoding when the FFmpeg binary on the render worker includes `h264_nvenc` and a usable NVIDIA GPU is available. It automatically falls back to `libx264` if NVENC is unavailable or fails during startup/encoding.

## Configuration

- `STORYRIG_VIDEO_ENCODER=auto` (default): try NVENC when FFmpeg advertises it, then fall back to CPU encoding if NVENC fails.
- `STORYRIG_VIDEO_ENCODER=cpu`: always use `libx264`.
- `STORYRIG_VIDEO_ENCODER=nvenc`: require `h264_nvenc`; do not silently fall back.
- `STORYRIG_PRODUCTION_RENDER_TIMEOUT_SECONDS=7200` (default): maximum wall-clock time for a complete production export, including scene segments, concatenation, validation, and quality analysis.

The timeout value is read by the render worker when it starts a production job. Set it in the environment of the machine/container running the worker, then restart that process.

- `STORYRIG_SCENE_RENDER_WORKERS=auto` (default): render up to two independent scene segments concurrently. Set 1 to serialize scenes or choose 1–4.
- `STORYRIG_FRAME_WORKERS=auto` (default): share up to eight CPU raster workers across concurrent scenes; the budget is divided between scenes to avoid oversubscription.
- `STORYRIG_RENDER_QUALITY_ANALYSIS=0` (default): skip the optional full-decode black/silence/clipping scan. Final MP4 structural validation still runs once. Set to 1 when you want the additional quality report.

## GPU requirements

The render worker—not the browser—must have access to an NVIDIA GPU and an FFmpeg build with NVENC enabled. Installing an NVIDIA driver alone is not sufficient if FFmpeg lacks the `h264_nvenc` encoder. On Windows, check with:

```powershell
ffmpeg -hide_banner -encoders | findstr nvenc
nvidia-smi
```

If StoryRig runs on a CPU-only cloud instance, it will use `libx264` even when the user's desktop has an NVIDIA GPU. SVG-to-PNG frame rasterization is CPU-based by default. An optional experimental Skia/OpenGL backend can run on the render machine's NVIDIA GPU; it is opt-in until local visual and performance validation is complete.


## Neural voice inference on the GPU

The Dialogue & Voice Studio already supports two pre-render checks: **Audition selected voice** synthesizes the current text without saving it, and **Preview saved audio** plays the generated cue. The voice catalog now reports the ONNX execution providers configured for Kokoro, so a CPU fallback is visible rather than silently assumed to be GPU-backed.

For a Windows x64 machine with a supported NVIDIA driver/CUDA runtime, install the optional GPU speech stack in the StoryRig environment:

```powershell
pip install -e ".[kokoro-gpu]"
```

Download the Kokoro ONNX model and voice pack separately, then configure:

```powershell
$env:STORYRIG_KOKORO_MODEL = "C:\\StoryRig\\models\\kokoro-v1.0.onnx"
$env:STORYRIG_KOKORO_VOICES = "C:\\StoryRig\\models\\voices-v1.0.bin"
$env:STORYRIG_TTS_PROVIDER = "auto"
# Optional: require CUDA rather than letting ONNX Runtime choose a fallback.
$env:ONNX_PROVIDER = "CUDAExecutionProvider"
```

With `STORYRIG_TTS_PROVIDER=auto`, StoryRig selects Kokoro when both model files are configured, Piper when a Piper model/registry is configured, and eSpeak NG otherwise. Set `STORYRIG_TTS_PROVIDER=espeak-ng` to force the lightweight fallback. The Kokoro GPU extra supplies ONNX Runtime's GPU build. On Python 3.10, StoryRig constrains ONNX Runtime GPU below 1.24 to match the supported Python/runtime combination; if CUDA is unavailable or its runtime DLLs do not match, the catalog will report CPU execution. Set `ONNX_PROVIDER=CUDAExecutionProvider` to require CUDA explicitly instead of allowing provider auto-selection. The voice catalog reports configured execution providers, not a guarantee that every individual ONNX operator runs on CUDA.

Kokoro model weights and voice packs are not downloaded automatically. This keeps model downloads explicit and avoids unexpected large downloads on startup.


## CharAI draft-size coordinate handling

CharAI's bundled stage renders a fixed 1280x720 logical frame. StoryRig maps that frame into lower-resolution scene exports without shrinking horizontal actor positions or leaving the ground/camera in the 720p coordinate space. A 640x360 render therefore retains the same logical actor placement while scaling the vertical stage to the output height.


## Render throughput controls

StoryRig rasterizes SVG frames in a bounded thread pool so multiple frames can be prepared while the NVENC encoder waits for input. Frame rasterization uses a bounded in-flight queue, and cached PNGs are hard-linked into the FFmpeg work directory when both paths share a volume (otherwise a copy is used). This avoids queuing every SVG frame at once and avoids redundant PNG copies on same-volume caches. CairoSVG remains the default CPU rasterizer. The optional Skia/OpenGL path uses one persistent GPU context and render target per output size on a dedicated thread; frames are submitted serially to respect OpenGL context thread affinity. NVENC accelerates H.264 encoding separately from SVG drawing. Production scenes continue to render concurrently with a shared CPU worker budget when the CPU backend is selected.

For NVIDIA encoding, `STORYRIG_NVENC_PRESET=p1` is the default fastest NVENC preset; `p2` through `p7` trade speed for more compression efficiency/quality. This controls the encoding stage only; it does not turn the SVG renderer into a CUDA renderer.

## Render profiling

Production export results include `stage_timings_seconds` for parallel scene rendering, final segment concatenation/audio mixing, final validation/finalization, and output hashing. `scene_stage_timings` contains one entry per rendered scene, including the actual encoder selected and its `stage_timings_seconds`: SVG generation, SVG rasterization/PNG cache work, FFmpeg encoding, per-segment validation/finalization, and hashing. These are wall-clock measurements; scene-level timings can overlap when scenes render concurrently, so do not add them together to estimate total export time. Use `parallel_scene_render_total` as the wall-clock total for that phase. The actual `video_encoder` value is authoritative: `h264_nvenc` means NVENC was used for that segment; `libx264` means CPU encoding was used.


## Experimental NVIDIA GPU SVG rasterization

Install the optional renderer dependencies in the same Python environment that runs StoryRig:

```powershell
pip install -e ".[gpu-raster]"
```

The benchmark can now create its own representative two-character Studio scene; you do not need to locate an SVG file:

```powershell
python scripts/benchmark_gpu_raster.py --iterations 30
```

It measures uncached CPU and GPU rasterization, reports the OpenGL renderer name, compares pixels, and only marks the result ready when the NVIDIA renderer is actually selected, the GPU path is faster, and image differences stay within tolerance. You can optionally pass `--scene-json path\\to\\scene.json` to benchmark a saved `ScenePreviewRequest`.

For a repeatable multi-scene comparison, save several representative scene compositions as JSON files accepted by `ScenePreviewRequest` (the file may contain the raw scene object or an object with a top-level `scene` property). Include different cast sizes, environment layers, props, and text/image-heavy scenes rather than benchmarking only one simple composition. Run:

```powershell
python scripts/benchmark_gpu_raster_suite.py `
  --scene-json .\\bench-scenes\\dialogue.json .\\bench-scenes\\crowd.json .\\bench-scenes\\environment.json `
  --iterations 20 `
  --warmup 3 `
  --output-dir .\\gpu-raster-suite
```

The suite benchmarks every input at both 640x360 and 1280x720 by default. It uses separate uncached samples after warm-up, aggregates per-scene median render times, and writes `report.json` plus CPU/GPU/difference PNGs for each scene and resolution. A suite is marked `production_ready` only when every scene reports a verified NVIDIA device, every CPU/GPU comparison stays within the configured mean absolute channel error threshold, and the GPU is faster at both resolutions. A successful CI run validates the harness; it does not replace running this command on the target Windows/NVIDIA machine. Keep the backend opt-in until the local report meets all three conditions.

Then enable the GPU rasterizer for the StoryRig server/worker process (not just the browser):

```powershell
$env:STORYRIG_RASTER_BACKEND = "skia-opengl"
```

Restart StoryRig after setting the variable. The backend creates one persistent hidden OpenGL context on a dedicated thread, reuses render targets by output size, and serializes frame submissions through that context. Renderer-owned local image assets are embedded into the SVG before submission so they do not silently disappear in Skia. The renderer refuses to use a non-NVIDIA OpenGL adapter by default. If a laptop selects integrated graphics, set Windows **Settings → System → Display → Graphics** to High performance for the Python executable. For diagnostics only, `STORYRIG_GPU_ALLOW_NON_NVIDIA=1` permits another OpenGL adapter.

To return to the established CPU renderer:

```powershell
$env:STORYRIG_RASTER_BACKEND = "cpu"
```

This is an experimental production integration, not yet a proven speedup. Skia performs SVG drawing on the GPU, but PNG readback and PNG encoding still involve CPU work. Compare full-export timings and inspect representative character, environment-image, mask, gradient, and text-heavy scenes before adopting it as the default. The production response also reports `raster_backends` and `raster_renderers`; check these to confirm the job actually used Skia/OpenGL and which GPU driver was selected. The renderer's `svg_rasterization_and_png_cache` timing is the main comparison point; `ffmpeg_encode` is a separate stage.
