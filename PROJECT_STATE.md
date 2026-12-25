# StoryRig project state

Last updated: 2026-12-25

## Repository
- GitHub: https://github.com/Singhom931/storyrig
- Default branch: main
- Architecture: Python-first engine; TypeScript is reserved for the future browser studio.

## Current status
- M0 foundation is merged.
- PR #1 fixed the initial Ruff lint failure and added SVG XML/input validation; CI passed.
- M1 character rig system is in progress on `feat/character-rig-system`.

## Completed
- Typed character and scene models.
- Motion catalog and deterministic walk/jump primitives.
- FastAPI health, catalog, and scene-validation endpoints.
- Geometric SVG preview with XML escaping and positive canvas-dimension validation.
- GitHub Actions CI with Ruff and pytest.
- Hierarchical rig models, deterministic joint transforms, default humanoid rig, attachment sockets, and SVG preview are implemented on the current feature branch.
- PR #2 CI run 51718395326 passed: Ruff and pytest both succeeded after correcting one import-order issue.
- PR #2 remains open for review; it has not been merged.

## Next tasks
1. Add pose-channel animation and blendable motion clips.
2. Add hand grip poses and prop attachment data.
3. Add outfit/material layers separate from character identity.
4. Add inverse-kinematics constraints for elbows and knees.
5. Add a scene preview endpoint and studio integration contract.

## Engineering rules
- Read the current repository before changing files.
- Run Ruff and pytest for every change.
- Use GitHub Actions as the verification gate; never claim checks passed without inspecting the run.
- Keep AI-generated scene plans structured, validated, and untrusted; never execute model-generated code.
- Preserve manual approval gates.
- Use a feature branch and PR for uncertain, architectural, or breaking changes.
