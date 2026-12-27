# Animation engine research and StoryRig quality plan

Date: 2026-12-27

## Executive summary

StoryRig has substantial infrastructure: typed character rigs, joints and sockets, motion clips, interpolation/blending/layers, IK, props, scene composition, camera channels, SVG rendering, production jobs, dialogue and audio. Yet those primitives do not automatically create strong character designs, convincing acting, coordinated interactions, polished environments or deliberate cinematography.

Do not replace StoryRig wholesale. Keep its Python-first domain model, approval/persistence/job architecture and deterministic timeline. Improve quality by combining CharAI's authored action library and paired choreography, synctoon's timed speech/viseme representation, and Stickman Studio's pose sequences, layered composition, supersampling and visual-inspection workflow.

## 1. CharAI — https://github.com/riponcm/CharAI

Purpose: browser-based 2D character animation engine and agent skill. Characters are defined once and reused across scenes through a concise time-based script.

Documented design: reusable skins; a .char film script; independent body, arms, face, mood and gaze channels; authored actions such as walk, run, sneak, jump, skid, turn, idle, wave, kneel and sit; paired actions such as hug, handshake, high-five, pat, shove, give and throw-to; anticipation, acceleration, deceleration, planted feet, crossfades and spring-based secondary motion; speech/visemes; camera follow, pan, zoom, framing and shake; deterministic sampling; validation, contact sheets and reusable scene examples.

How it works: an AI or human writes a semantic animation script. The engine validates it and resolves actions into deterministic motion behavior. The film can be sampled at arbitrary timestamps. Its workflow is script, validate, render contact sheet, inspect/fix, then export.

StoryRig lessons: actions should be reusable authored performances, not action labels mapped to one pose. Each action needs anticipation, execution, contact/impact, follow-through and recovery. Model separate body, arms, face, gaze, mood and speech channels. Paired interactions coordinate both actors. Add motion diagnostics and contact-sheet review.

Limitations/licensing: CharAI is JavaScript/browser-oriented, not a drop-in Python component. Port semantics and behavior rather than its runtime. It reports Apache-2.0; verify notices and individual media/asset provenance before reuse.

References: https://github.com/riponcm/CharAI ; https://github.com/riponcm/CharAI/blob/main/docs/AUTHORING.md ; https://github.com/riponcm/CharAI/blob/main/docs/STICK.md ; https://github.com/riponcm/CharAI/blob/main/docs/GETTING-STARTED.md ; https://github.com/riponcm/CharAI/blob/main/docs/SCENES.md

## 2. synctoon — https://github.com/Automate-Animation/synctoon

Purpose: Python text-to-2D-cutout animation with lip sync. Script and speech become a controllable frame-level performance.

Documented design: TTS with word timestamps or supplied-audio alignment; structured LLM direction for head angle, eyes, emotion, gesture, intensity, zoom, background and character; phoneme-to-viseme mapping; editable per-frame CSV; cached frame rendering; proposed character manifests with local pivots and parent anchors; proposed timelines with contiguous runs, sparse overrides and deterministic seeds.

Its own audit identifies problems: assets without local pivots/anchors distort proportions; random rendering choices break reproducibility; folder-name-driven selection is brittle; incorrect boolean parsing breaks blinking; discarding phone durations creates floaty lip sync. Its proposed timeline permits compact edits and protects human overrides from regeneration.

StoryRig lessons: map actual phoneme timing into mouth-open/round/width channels; give head orientation, gaze, blink, brows, expression and mouth independent tracks; use actual word/phone timestamps; use tagged pivot/anchor-aware assets; persist sparse overrides; ensure deterministic rendering and report alignment failures clearly.

Limitations/licensing: synctoon labels its character/timeline format as a proposal, not implemented. Its audit reports defects, so treat it as research rather than proven behavior. It reports GPL-3.0; independently implement ideas unless StoryRig deliberately accepts GPL obligations.

References: https://github.com/Automate-Animation/synctoon ; https://github.com/Automate-Animation/synctoon/blob/main/docs/ASSET_FORMAT.md ; https://github.com/Automate-Animation/synctoon/blob/main/docs/AUDIT.md ; https://github.com/Automate-Animation/synctoon/blob/main/core/frame_generator.py

## 3. Stickman Studio — https://github.com/atharv01h/Stickman-Studio

Purpose: desktop animation/video editor with scripted storyboards, moving stick figures, illustrated compositions, narration, captions, timeline and MP4 export.

Documented design: Moving character animation and Cinematic Illustrated Stickman; multi-beat joint pose sequences; image/stage/ellipse/line/arrow/underline/text layers; keyframed layer properties; 2x supersampling; tapered/curved limbs and expressive facial details; coherent style packs; kinematics, props and environment effects; storyboard/timeline editing; direct manipulation and undo/redo; streamed frames to FFmpeg.

StoryRig lessons: add explicit multi-beat pose sequences rather than simple joint interpolation; improve character rendering with style packs, curved/tapered anatomy, clothing, hair and secondary motion; add illustrated composition layers; supersample for cleaner output; keep previews fast and memory-bounded; make storyboard review and correction part of production.

Limitations/licensing: it is a large Windows/Python/Qt application, not a clean embeddable renderer. It reports MIT, while bundled components and models have separate notices; check third-party terms before reuse.

References: https://github.com/atharv01h/Stickman-Studio ; https://github.com/atharv01h/Stickman-Studio/blob/main/src/animation/scene_composer.py ; https://github.com/atharv01h/Stickman-Studio/blob/main/src/animation/stickman.py ; https://github.com/atharv01h/Stickman-Studio/blob/main/src/engine/cis_manifest_renderer.py

## Current StoryRig baseline

Inspected StoryRig main: https://github.com/Singhom931/storyrig/blob/main/docs/ARCHITECTURE.md ; https://github.com/Singhom931/storyrig/blob/main/docs/ROADMAP.md ; https://github.com/Singhom931/storyrig/blob/main/src/storyrig/core/rig.py ; https://github.com/Singhom931/storyrig/blob/main/src/storyrig/render/rig_svg.py ; https://github.com/Singhom931/storyrig/blob/main/src/storyrig/core/models.py . Animation primitives live in src/storyrig/animation (clips.py, motions.py, timeline.py). Render modules include scene_svg.py, rig_svg.py, raster.py, video.py and quality.py.

Existing foundations include rig hierarchy, socket evaluation, sprite mapping/atlas regions, materials/outfits, props/grips, IK, motion clips, blending/layers, scene composition, camera channels, timed dialogue/audio and FFmpeg production export.

Diagnosis: the quality gap is not an absence of infrastructure. It is limited expressive art/motion vocabulary and insufficient quality-driven validation of complete scenes. The rig renderer has a simple geometric fallback (head circle, basic eyes, ellipse mouth, torso and line limbs). Asset-backed sprites exist, but they do not automatically create coherent expressive artwork or animation.

## Recommended improvement program

### P0 — Character visual quality and acting library

- Give each character a stable visual profile: face design, body proportions, line treatment, outfit palette, hair and accessories.
- Render richer faces: brows, eyelids, pupils/gaze, blink, mouth/visemes and emotional deformation.
- Build canonical performances: idle/breathing, notice, turn, walk, run, stop/skid, jump/land, wave, point, shrug, laugh, cry, recoil, sit, stand, kneel, reach, pickup, carry and push/pull.
- Every performance includes temporal phases, pose curves, root trajectory, foot-contact markers, secondary motion and transitions.
- Store actions as data/curves/clip references, not a sprawling hardcoded conditional tree.

Acceptance: a deterministic benchmark film with a fixed cast and 8-12 actions should look intentional in contact sheets and normal playback. Sample anticipation, contact/apex, follow-through and end phases; test contact, duration, root motion and transition continuity.

### P1 — Two-character interaction choreography

- Build paired templates for greeting/approach, stopping at social distance, handshake, high-five, hug, handoff, push/block/recoil and conversation turns.
- Coordinate both actors' position, orientation, gaze, reach, IK, contact timing and recovery.
- Derive target positions from evaluated sockets and character dimensions, not arbitrary distances.

Acceptance: interactions show believable reach/contact, no intersections or floating hands, and reaction timing that matches the initiating action.

### P1 — Dialogue performance and facial animation

- Connect real word/phoneme timestamps to independent face/head tracks.
- Add viseme mapping, neutral/rest state, gaze shifts, deterministic blink variation, brows, eyelids, expression intensity and head nods.
- Use emphasis and pauses as acting cues while preserving existing TTS adapters and dialogue models.

Acceptance: each voiced cue has matching mouth-track coverage; silent cues do not animate speech; frame tests cover visemes, blink, gaze and expression transitions.

### P2 — Art direction, camera and scene composition

- Define style packs for character rendering, line widths, palette, environment treatment, shadow/light, prop styling, transition grammar and motion feel.
- Support establishing, wide two-shot, medium, close-up, reaction and insert/detail shots.
- Compose camera framing from actor bounds and action targets; keep participants and important props visible with margins.
- Add illustrated layers for symbols, diagrams, foreground props, motion trails and kinetic text.
- Improve raster output using supersampling and controlled downsampling.

Acceptance: golden-image/contact-sheet tests for multiple aspect ratios and styles. Multi-character shots must not crop heads, hands or relevant props unless explicitly directed.

### P2 — Visual QA and iterative production

- Render deterministic samples at action start, anticipation, contact/apex, follow-through and end.
- Produce contact sheets per scene and a full-story storyboard sheet.
- Check off-screen actors, implausible reach, missed contact, foot sliding, prop occlusion, unexpected overlap and blank/low-detail frames.
- Add golden fixtures and regression comparison; surface frame references and findings in Studio.
- Re-render only affected scene/frame ranges.

Acceptance: CI checks deterministic frame samples and visual invariants, not just API output and FFmpeg exit status.

## Recommended first vertical slice

Build one 10-15 second benchmark scene: two characters meet. One notices the other, turns, walks over, stops, waves and speaks. The other looks up, reacts happily, waves back and replies. The camera starts wide, moves to a two-shot, then a close-up during dialogue.

This exercises coherent character design, idle/notice/turn/walk/stop/wave performances, paired blocking and gaze, speech/facial timing, camera composition, environment/props, deterministic timeline, FFmpeg export and contact-sheet/visual-QA diagnostics.

## Implementation order

1. Build a visual/action benchmark and preserve current output as baseline.
2. Implement multi-phase action performances with foot contacts, transition blending and action QA.
3. Implement face/gaze/head tracks and real phoneme-to-viseme timing.
4. Implement paired interaction choreography and IK/contact constraints.
5. Upgrade character visual profiles and rendering (face, body, clothing, secondary motion, supersampling).
6. Add style packs, camera shot planning and illustrated composition layers.
7. Add contact-sheet review and automated visual regression/quality gates.

## License and reuse policy

- CharAI reports Apache-2.0; respect notices and verify provenance/license of individual media and character assets.
- synctoon reports GPL-3.0; independently implement ideas unless StoryRig deliberately accepts GPL obligations. Do not casually copy code or bundled assets.
- Stickman Studio reports MIT, but third-party notices cover components/models with distinct terms. Check each asset/model/dependency license.
- This document is architectural research, not license clearance. No source code, character art, sprites, models or video assets have been copied.

## Final recommendation

Prioritize CharAI-style action performances and character acting, then synctoon-style speech/facial timing, then Stickman Studio-style art direction and renderer polish. Retain StoryRig's Python architecture while closing the gap between a sophisticated production pipeline and genuinely good-looking animation.

## Expanded reference set — second research pass

The original three projects remain the core references. These additional repositories broaden the architecture into autonomous production, richer 2D rendering, 3D motion, and production orchestration.

### 4. animeStudio — https://github.com/denerFernandes/animeStudio

**Priority: very high; closest overall technical reference for the 2D animation engine.**

A deterministic TypeScript 2D cartoon engine plus a cross-platform visual production editor. It stores characters, scenes and sequences as open JSON documents, renders SVG, and integrates with Remotion. Every frame is a pure function of document plus time.

Strong features:
- Artist-authored SVG art attached to skeletons; rigid cut-out parts, skinned paths and procedural rubber-hose limbs can coexist.
- Free-form deformers, bend/bulge/pinch, squash/stretch, driven corrective shapes and multiple views.
- Facial switch parts, expressions, lip sync, gaze, blinks and emotion channels.
- Smooth spline interpolation, crossfades, anticipations, overshoots, moving holds, smears, arcs and hand-drawn line boil.
- Character-specific gait styles with measured planted feet; falls, impacts, recoveries and detailed action performances.
- Spring physics, mass-aware secondary motion, deterministic rigid-body props and ground contact.
- Cartoon FX, deterministic particles, cel shading, lighting, grading, parallax, depth of field, camera tracking and shot transitions.
- A director that converts staging and audio-timed lines into a sequence, with validation and continuity checks.
- Frame-level checks for foot skating, failed reaches, incorrect gaze, framing and action relationships; contact sheets with a vision-model acting rubric.
- Desktop editor for cast, rig, sets, scenes, timelines, sequences, keyframes, curves, onion skin, pose libraries, undo/redo and export.
- MIT license for repository code (verified LICENSE file); separately bundled third-party assets/models still need review.

**StoryRig takeaways:** this is the richest source of 2D character/art/rendering capabilities. Prioritize its document model, expressive character construction, deformation and corrective shapes, multi-view rigs, style/gait systems, cartoon timing, camera/FX, frame-level diagnostics and visual editor. Keep our current rig as a compatibility backend while introducing richer art/rig schemas incrementally; do not attempt a wholesale TypeScript migration.

References: https://github.com/denerFernandes/animeStudio ; https://github.com/denerFernandes/animeStudio/blob/master/docs/FORMAT.md ; https://github.com/denerFernandes/animeStudio/blob/master/docs/DIRECTOR.md

### 5. agentic-animation — https://github.com/ZisIsNotZis/agentic-animation

**Priority: very high; strongest reference for autonomous deterministic 2D production pipeline.**

This project compiles one agent-authored episode.yml into a validated performance intermediate representation (IR), then renders it deterministically through Remotion. It separates source language, plugin library, scheduler, staging, performance compiler, renderer, adapters and immutable assets.

Strong features:
- Typed episode DSL and JSON-schema contracts with explicit validation.
- Plugin-discovered category asset library for figures, locations, objects, actions/procedures, voices and audiovisual assets.
- Swappable adapters for TTS, lip-sync, image generation, music and renderer.
- Audio-authoritative scheduling: measured speech audio drives timing for subtitles, lips and actions.
- Automatic staging resolves actor positions, spacing, entrances, facing, interaction slots, camera and subtitle safe areas.
- Procedure/action recipes compile into a closed vocabulary of renderer tracks; renderer never reinterprets story language.
- Immutable assets, deterministic seeded choices, hashes, artifact provenance and resumable/cache-aware pipeline.
- QA checks representative stills/clips, call coverage, actual visible effects, character continuity, sound, framing and final video.
- Explicit acceptance gates and benchmarked render performance.

**StoryRig takeaways:** adopt source -> validate -> compile immutable IR -> render -> inspect -> revise. Add category plugins and immutable versioned asset manifests. Keep story semantics out of low-level renderer. Build production preflight/doctor, resumable stages, content hashes, provenance, adapter interfaces and a QA receipt for each episode. Make audio timing authoritative. Distinguish artistic quality from functional correctness and inspect composed keyframes before rigging.

**Caution:** AGPL-3.0-only. Use as architectural reference; do not copy code unless we intentionally accept the obligations. Its README states there is no CI and calls its episodes demonstrations rather than a finished product.

References: https://github.com/ZisIsNotZis/agentic-animation ; https://github.com/ZisIsNotZis/agentic-animation/blob/main/docs/6_ARCHITECTURE.md ; https://github.com/ZisIsNotZis/agentic-animation/blob/main/docs/9_PIPELINE.md

### 6. DyCraft — https://github.com/jefftan969/dycraft

**Priority: high for autonomous long-horizon planning and optional 3D mode.**

A research system using coding agents to plan, storyboard, create assets, author motion, physically verify and render minute-long 3D animations in Blender. It separates animation, scene, object and plain-agent layers; supports resuming long runs; exports Blender scenes and GLB; and includes benchmark prompts and example films.

Strong features:
- Hierarchical agents for object construction, scene construction and animation orchestration.
- Storyboard and long-horizon action planning.
- Physical verification and motion/scene review.
- Reusable people, animals and robot assets.
- Resumable runs with preserved prior deliveries.
- CPU-capable Blender rendering; optional GPU IK and mocap.
- Benchmark prompts, run logs and export pipeline.

**StoryRig takeaways:** use specialized agents for story planning, scene/asset generation, motion, QA and production rather than one giant prompt. Give every run checkpoints and resume semantics. Keep a 3D/Blender backend as a future optional renderer, not the default for our current 2D goal.

**Caution:** their paper reports high agent-time costs (median around 11 hours per minute of film in its reported setup), so this is not a template for efficient default production. Apache-2.0 code; datasets/assets have separate licenses, including non-commercial examples.

References: https://github.com/jefftan969/dycraft ; https://github.com/jefftan969/dycraft/blob/main/docs/usage.md ; https://arxiv.org/abs/2610.40754

### 7. MotionBricks — https://github.com/NVlabs/motionbricks

**Priority: medium; specialized learned motion backend, not a 2D engine.**

A modular latent generative motion model for articulated humans and robots. It generates continuous movement between recent context poses and target poses. Smart Primitives represent target-pose sequences around objects so behaviors such as vaulting or sitting can be assembled from reusable motion building blocks. The runtime chains generated segments and offers an inbetweener, scene preview and editors.

**StoryRig takeaways:** a hybrid future motion backend could generate natural transitions between authored semantic key poses. Smart primitives are a useful representation for object interaction and procedural action composition. Keep target selection and semantic intent in StoryRig; motion generation should be an optional pluggable solver.

**Caution:** requires NVIDIA GPU/TensorRT and supported skeleton/model formats. It targets 3D SOMA humans and Unitree G1, not 2D SVG rigs. Source code Apache-2.0; docs/skills/assets CC BY 4.0. Model weights and sample assets may have separate terms.

Reference: https://github.com/NVlabs/motionbricks

### 8. AI4AnimationPy — https://github.com/facebookresearch/ai4animationpy

**Priority: medium for motion research; not a commercial reuse candidate without separate permission.**

A Python/NumPy/PyTorch framework for motion-capture processing, neural motion training/inference, IK, skinned rendering, camera, motion import and a game-engine-like ECS/update loop. It runs standalone, headless or manually stepped. It supports GLB, FBX and BVH import and an NPZ motion representation. Its license is CC BY-NC 4.0.

**StoryRig takeaways:** useful reference for modular motion processing, vectorized FK/IK, retargeting and training/inference visualization. Potentially useful as a research-only sandbox for evaluating motion models or importing reference mocap. Do not integrate its code or datasets into a commercial StoryRig distribution without license review/permission.

References: https://github.com/facebookresearch/ai4animationpy ; https://facebookresearch.github.io/ai4animationpy/

### 9. OpenMontage — https://github.com/OpenMontageInc/OpenMontage

**Priority: high for orchestration and configurable media-provider architecture, lower for character animation.**

An agent-operated video production system with a visual Backlot board, multi-provider routing, research, script, asset generation, voice, music, editing and final video composition. It can analyze reference videos for structure, pacing, style and keyframes, then prepare concepts, tool paths and estimated costs. Its storyboard/contact-sheet gate lets a human approve visuals before expensive rendering. It tracks provider decisions and costs and runs technical and media QA.

**StoryRig takeaways:** strong ideas for the user-facing production control plane: live production board, stage status, asset/contact-sheet review, explicit approval gates, provider/model selection, cost estimates, job resumption, tool capability detection and verifiable final delivery. Make autonomy configurable: fully automatic, approval at selected milestones, or manual control. Reference-video analysis can guide style/pacing without copying protected content.

**Caution:** AGPL-3.0. Use architecture concepts only unless we deliberately accept AGPL obligations. Provider claims/routes require independent validation; a configured key does not guarantee entitlement or output quality.

References: https://github.com/OpenMontageInc/OpenMontage ; https://github.com/OpenMontageInc/OpenMontage/blob/main/docs/PROVIDERS.md

### 10. Emotive Engine — https://github.com/joshtol/emotive-engine

**Priority: low-to-medium; reusable emotional gesture concepts.**

A MIT-licensed Canvas 2D/WebGL character animation library with a shared emotion/gesture API, natural-language feel control, gaze and particle effects. Its visual style is mascot-oriented rather than full cinematic character animation.

**StoryRig takeaways:** a semantic emotion/gesture interface can be useful for UI previews, avatar-style characters and quick expression prototypes. Do not treat its gesture counts or mascot API as a substitute for a full acting system.

Reference: https://github.com/joshtol/emotive-engine

## Consolidated architecture direction

These projects suggest a modular system with four distinct planes:

1. **Creative direction plane:** story understanding, script, character arcs, scene beats, dialogue, emotional intent and shot planning.
2. **Production compilation plane:** validated project documents, asset/plugin resolution, audio-authoritative scheduling, staging, interaction constraints and immutable performance IR.
3. **Execution plane:** interchangeable 2D vector/puppet renderer, optional generated-video/image adapters, optional 3D/Blender backend, speech, music, sound and motion solvers.
4. **Quality/control plane:** frame-level geometry checks, visual-model review, contact sheets, audio QA, cost/time estimates, checkpoints, resumability, human approval policy and final delivery validation.

Use a common typed intermediate representation and adapter contracts. Do not force every backend to use identical internal rig mechanics. A backend declares its capabilities; the planner selects compatible actions/assets and rejects unsupported requests instead of silently substituting no-op behavior.

## Configuration and autonomy principles

Expose project presets and per-project overrides for:
- Visual medium: 2D cut-out, 2D drawn/vector, illustrated motion graphics, optional 2.5D/3D.
- Style pack, character construction, palettes, proportions, outlines, texture, lighting and environment.
- Character identity, wardrobe, expressions, body language and voice.
- Action vocabulary, motion quality, physical realism/cartoon exaggeration and secondary motion.
- Camera language, shot size, aspect ratio, frame rate, pacing and transitions.
- TTS provider/voice, pronunciation, lip-sync source, music, sound effects, mix and subtitles.
- Image/video/motion providers, local/cloud preference, model, quality/cost/speed trade-off.
- Autonomy mode: fully automatic; approval for script/assets/render; or manual editing.
- Resource budgets, deadlines, concurrency, retry rules and checkpoint retention.

Defaults should be sensible, but no arbitrary small hard caps. Apply limits only for demonstrated technical, security, provider or resource constraints; make genuine constraints explicit and configurable when safe.

## Revised recommended implementation sequence

1. **Benchmark and evidence:** make a short two-character film, capture baseline frames/audio and score visual/acting quality. Add a reference asset/scene QA rubric.
2. **Canonical project schema and compiler IR:** stable IDs, asset manifests, versioned documents, plugins/adapters, immutable compile output and deterministic replay.
3. **Character and art system:** expressive 2D art, multi-view/angle support, deformers, face switches, style packs, character editor and preview.
4. **Action/performance library:** multi-phase actions, foot contacts, arcs, anticipation, settle, secondary motion and transition blending.
5. **Interaction and dialogue:** paired action recipes, socket/IK contact, audio-authoritative timing, phoneme visemes, gaze and expression tracks.
6. **Scene/camera direction:** semantic staging, automatic framing, shot grammar, environments, props, illustrated layers and transitions.
7. **Autonomous production orchestration:** specialized agents, tool/provider adapters, preflight/doctor, checkpoint/resume, artifact hashes, job board and cost/resource planning.
8. **Visual/audio QA loop:** contact sheets, frame sampling, geometric diagnostics, vision-model acting rubric, audio QA, fix/re-render loops and final delivery receipt.
9. **Optional backends:** evaluate MotionBricks/AI4Animation-like learned 3D motion and Blender/DyCraft-style scene production behind explicit backend capability contracts.

## Reference implementation vs direct reuse

No repository should be integrated wholesale merely because it has attractive features. First establish a feature-to-code map, inspect dependencies and tests, verify exact licenses for code/models/assets, run a small isolated proof of concept, and compare it to StoryRig's quality benchmark. Prefer a clean adapter around a compatible standalone component. GPL/AGPL and CC BY-NC components remain architectural references unless their obligations are deliberately accepted. Asset/model/data licenses must be checked independently of repository code licenses.


## Specialized generative animation and dubbing backends

These are not replacements for the deterministic character engine. They are optional model-backed capabilities behind adapters, especially for portrait/avatar output, reference-video motion transfer, or a hybrid workflow.

### 11. Wan-Animate-2 — https://github.com/Wan-Video/Wan-Animate-2

**Priority: medium-high as an optional reference-video-driven character animation backend.**

An end-to-end video character animation model that takes a reference character image and a driving video, aims to preserve character identity, and supports text-driven viewpoint control. It removes an explicit intermediate motion-extractor stage and provides base and distilled model variants plus Diffusers and ComfyUI integration.

**StoryRig use:** optional generation backend for a scene or shot where a user supplies a character reference and desired performance video. StoryRig would still own character identity references, scene timing, shot plan, selection/QA and compositing. Generated shots must be checked for identity drift, temporal consistency, occlusion and continuity before acceptance.

**Caution:** very heavy hardware defaults (README is tuned for 8x A800 at 720p; 480p tested on 2x A800). This is not a realistic local default for our current hardware. Apache-2.0 repository code; check model-weight terms separately.

Reference: https://github.com/Wan-Video/Wan-Animate-2

### 12. MuseTalk — https://github.com/TMElyralab/MuseTalk

**Priority: high as an optional portrait lip-sync adapter.**

A real-time audio-driven lip-sync model that modifies a face region in an input video using audio features, supporting multiple languages. The project reports 30fps+ on a Tesla V100 and provides inference and training code. Version 1.5 adds perceptual, GAN and synchronization losses for improved visual clarity and speech synchronization.

**StoryRig use:** an optional high-fidelity face/portrait dubbing path when the chosen visual style uses realistic or semi-realistic face footage. For our vector/puppet style, prefer the native deterministic viseme track; MuseTalk should not be forced into scenes where a face-region video model is a mismatch.

**Caution:** model dependencies, datasets and weights require their own license/terms review even though the source repository is MIT.

Reference: https://github.com/TMElyralab/MuseTalk

### 13. LivePortrait — https://github.com/KlingAIResearch/LivePortrait

**Priority: medium as an optional portrait expression/pose retargeting backend.**

A portrait animation system worth evaluating for expression and motion transfer when a production explicitly chooses a portrait/avatar visual style. It is not a general full-body cartoon animation engine.

**Caution:** source code is MIT, but the repository license explicitly calls out InsightFace detection models as non-commercial research-only; commercial use requires replacing those models. Never treat the overall project as unconditionally commercially reusable.

Reference: https://github.com/KlingAIResearch/LivePortrait

### 14. LiveTalking — https://github.com/lipku/LiveTalking

**Priority: low-to-medium for a future interactive/streaming avatar mode.**

A real-time digital-human server with pluggable avatar/lip-sync/TTS modules, interruption support, WebRTC/RTMP output, session APIs and concurrency monitoring. It is more oriented toward live interactive avatars than offline story animation.

**StoryRig use:** ideas for a separate live preview/interactive character endpoint and modular avatar/TTS provider registry, not the offline film renderer.

**Caution:** Apache-2.0 source; check model licenses and the repository's branding/watermark requirements before reuse.

Reference: https://github.com/lipku/LiveTalking

### 15. ComfyUI animation nodes/workflows — https://github.com/Isi-dev/ComfyUI_Animation_Nodes_and_Workflows

**Priority: low; workflow recipe source, not an engine.**

Provides compositing-oriented nodes for joining clips, background replacement, simple portrait-walk effects, background movement and preparing face-driving video for LivePortrait.

**StoryRig use:** potentially useful as external workflow recipes for optional image/video preprocessing. Do not make ComfyUI workflow JSON the canonical project format or core animation runtime.

Reference: https://github.com/Isi-dev/ComfyUI_Animation_Nodes_and_Workflows

### 16. Simple AI short-form video engine — https://github.com/ananthram-g/AI-shortform-video-generation-engine

**Priority: low; simple baseline for configurable social-video output.**

A small Python pipeline that generates a dialogue script, synthesizes speech, places two static/idle-talking avatars, adds sentence-timed captions and composes a vertical video. Fonts, colors, positions, speed and background are configurable in a central config.

**StoryRig use:** a minimal example of exposing visual settings in a simple configuration surface and generating a complete vertical-video artifact. Its idle/talking image swaps are far below our desired animation quality, so use only as a configurability/vertical-export reference.

Reference: https://github.com/ananthram-g/AI-shortform-video-generation-engine
