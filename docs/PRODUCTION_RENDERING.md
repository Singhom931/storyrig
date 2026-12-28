# Production rendering

StoryRig can use NVIDIA NVENC for H.264 MP4 encoding when the FFmpeg binary on the render worker includes `h264_nvenc` and a usable NVIDIA GPU is available. It automatically falls back to `libx264` if NVENC is unavailable or fails during startup/encoding.

## Configuration

- `STORYRIG_VIDEO_ENCODER=auto` (default): try NVENC when FFmpeg advertises it, then fall back to CPU encoding if NVENC fails.
- `STORYRIG_VIDEO_ENCODER=cpu`: always use `libx264`.
- `STORYRIG_VIDEO_ENCODER=nvenc`: require `h264_nvenc`; do not silently fall back.
- `STORYRIG_PRODUCTION_RENDER_TIMEOUT_SECONDS=7200` (default): maximum wall-clock time for a complete production export, including scene segments, concatenation, validation, and quality analysis.

The timeout value is read by the render worker when it starts a production job. Set it in the environment of the machine/container running the worker, then restart that process.

## GPU requirements

The render worker—not the browser—must have access to an NVIDIA GPU and an FFmpeg build with NVENC enabled. Installing an NVIDIA driver alone is not sufficient if FFmpeg lacks the `h264_nvenc` encoder. On Windows, check with:

```powershell
ffmpeg -hide_banner -encoders | findstr nvenc
nvidia-smi
```

If StoryRig runs on a CPU-only cloud instance, it will use `libx264` even when the user's desktop has an NVIDIA GPU. SVG-to-PNG frame rasterization remains CPU-based; NVENC accelerates MP4 encoding, not the scene drawing stage.
