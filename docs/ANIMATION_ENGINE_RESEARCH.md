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
