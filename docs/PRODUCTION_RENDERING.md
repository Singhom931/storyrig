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

If StoryRig runs on a CPU-only cloud instance, it will use `libx264` even when the user's desktop has an NVIDIA GPU. SVG-to-PNG frame rasterization remains CPU-based; NVENC accelerates MP4 encoding, not the scene drawing stage.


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

StoryRig rasterizes SVG frames in a bounded thread pool so multiple frames can be prepared while the NVENC encoder waits for input. Frame rasterization uses a bounded in-flight queue, and cached PNGs are hard-linked into the FFmpeg work directory when both paths share a volume (otherwise a copy is used). This avoids queuing every SVG frame at once and avoids redundant PNG copies on same-volume caches. SVG rasterization itself remains CPU-based in CairoSVG; NVENC accelerates H.264 encoding, not SVG drawing. Production scenes are rendered concurrently with a shared CPU worker budget.

For NVIDIA encoding, `STORYRIG_NVENC_PRESET=p1` is the default fastest NVENC preset; `p2` through `p7` trade speed for more compression efficiency/quality. This controls the encoding stage only; it does not turn the SVG renderer into a CUDA renderer.

## Render profiling

Production export results include `stage_timings_seconds` for parallel scene rendering, final segment concatenation/audio mixing, final validation/finalization, and output hashing. `scene_stage_timings` contains one entry per rendered scene, including the actual encoder selected and its `stage_timings_seconds`: SVG generation, SVG rasterization/PNG cache work, FFmpeg encoding, per-segment validation/finalization, and hashing. These are wall-clock measurements; scene-level timings can overlap when scenes render concurrently, so do not add them together to estimate total export time. Use `parallel_scene_render_total` as the wall-clock total for that phase. The actual `video_encoder` value is authoritative: `h264_nvenc` means NVENC was used for that segment; `libx264` means CPU encoding was used.

## Experimental Skia GPU raster benchmark

The production renderer still uses CairoSVG for SVG-to-PNG rasterization. An isolated benchmark is available to evaluate Skia's OpenGL SVG renderer on the actual render machine without changing production output:

```powershell
pip install -e ".[gpu-raster]"
python scripts/benchmark_gpu_raster.py "C:\\path\\to\\storyrig-frame.svg" --width 1920 --height 1080 --iterations 30
```

The benchmark creates one hidden OpenGL context, verifies the OpenGL renderer string contains NVIDIA, warms up both renderers, measures median frame time, and compares the resulting PNGs. It refuses to label Intel, Microsoft Basic Render Driver, or software rendering as an NVIDIA run unless `--allow-non-nvidia` is explicitly supplied. Run it on the same Windows machine and GPU that will execute production renders.

**This is an experiment, not a production backend.** Skia's OpenGL context is thread-affine and must remain current on the rendering thread. The benchmark therefore renders serially through one persistent context. It also reports local `file://` image references because Skia's external SVG resource loading must be validated against StoryRig's real character and environment assets. A benchmark result with such references is not production-ready until those images are confirmed in the output. CairoSVG remains the production renderer and automatic fallback; this experiment does not change production rendering behavior.
