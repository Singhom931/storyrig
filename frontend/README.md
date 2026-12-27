# StoryRig TypeScript client

This directory contains the dependency-light TypeScript API client and browser
workspace modules.

- `npm install` installs the pinned TypeScript compiler.
- `npm test` type-checks, compiles the client, refreshes the packaged browser
  assets in `src/storyrig/static`, and runs the Node test suite.
- The FastAPI `/projects` page loads the compiled project browser from
  `/static/project-browser.js`; its API client is served alongside it.
- The incremental TypeScript character-placement editor is available at
  `/scene-studio` and loads `/static/scene-studio.js`. It edits only pending-
  approval projects and supports camera-aware drag handles, arrow-key nudging
  (Shift for larger steps), numeric placement, facing direction, and mouth-
  expression controls. Previews use the SVG renderer and saves use optimistic
  version checks.
- The existing `/studio` remains the full editing and production workspace; this
  first TypeScript editor milestone does not replace or bypass its approval gate.

The project browser is intentionally read-only. It can inspect saved scene compositions and request on-demand SVG previews through the existing renderer. Project approval and production actions remain in the existing Studio and retain their explicit human approval gate.
