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
- Animation clips and their API passed Actions run 51718806638 on commit 628008f79c02e36fc0c890a59f206d1219c42bc3.
- Prop definitions, grip-pose metadata, and socket-relative attachment transforms are implemented.
- Actions run 51718954021 passed Ruff and pytest on the prop attachment test commit f330150d03a5fd26e8deabc4fbdf06bdf2547725. Subsequent changes only update project documentation.

## Completed on the current branch
- Typed character and scene models.
- Motion catalog and deterministic walk/jump primitives.
- Hierarchical rig models, deterministic joint transforms, default humanoid rig, attachment sockets, and SVG preview.
- Time-based motion clips with validated keyframe tracks and linear interpolation.
- Looping clips, normalized weighted sample blending, and ordered additive/override layers.
- Animation-channel to rig-pose mapping.
- FastAPI endpoint for sampling a motion clip.
- Prop definitions, grip-pose metadata, and deterministic prop transforms relative to named rig sockets.
- Tests for rig hierarchy, SVG output, clip interpolation, blending, animation API, and prop attachment.

## Next tasks
1. Render prop geometry in SVG previews and connect grip data to hand articulation.
2. Add outfit/material layers separate from character identity.
3. Add inverse-kinematics constraints for elbows and knees.
4. Add timeline events, transitions, and clip composition.
5. Add a scene preview endpoint and studio integration contract.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
