# StoryRig TypeScript client

This directory contains the dependency-light TypeScript API client and browser
workspace modules.

- `npm install` installs the pinned TypeScript compiler.
- `npm test` type-checks, compiles the client, refreshes the packaged browser
  assets in `src/storyrig/static`, and runs the Node test suite.
- The FastAPI `/projects` page loads the compiled project browser from
  `/static/project-browser.js`; its API client is served alongside it.

The project browser is intentionally read-only. It can inspect saved scene compositions and request on-demand SVG previews through the existing renderer. Project approval and production actions remain in the existing Studio and retain their explicit human approval gate.
