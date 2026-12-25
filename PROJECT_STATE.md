# StoryRig project state

Last updated: 2026-12-25

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status
- M0 foundation is merged.
- PR #1 fixed the initial Ruff lint failure and added SVG XML/input validation; CI passed.
- PR #2 is open on feat/character-rig-system.
- Latest observed Actions run 51719026897 passed on c04f82fefa75f3e2411d1efa0aed2c7a8aba914e.
- Prop definitions, grip-pose metadata, and socket-relative attachment transforms are implemented.
- SVG previews now render socket-attached prop geometry and grip-driven finger strokes (lightweight preview articulation).

## Completed on the current branch
- Typed character and scene models.
- Motion catalog and deterministic walk/jump primitives.
- Hierarchical rig models, deterministic joint transforms, default humanoid rig, attachment sockets, and SVG preview.
- Time-based motion clips with validated keyframe tracks and linear interpolation.
- Looping clips, normalized weighted sample blending, and ordered additive/override layers.
- Animation-channel to rig-pose mapping.
- FastAPI endpoint for sampling a motion clip.
- Prop definitions, grip-pose metadata, and deterministic prop transforms relative to named rig sockets.
- SVG rendering of attached prop geometry and grip-driven finger strokes.
- Tests for rig hierarchy, SVG output, clip interpolation, blending, animation API, prop attachment, prop rendering, and hand grip previews.

## Next tasks
1. Add outfit/material layers separate from character identity.
2. Add inverse-kinematics constraints for elbows and knees.
3. Add timeline events, transitions, and clip composition.
4. Add a scene preview endpoint and studio integration contract.
5. Expand finger geometry into explicit rig segments and add prop-specific shapes.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
