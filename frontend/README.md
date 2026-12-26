# TypeScript Studio client

This directory is the typed browser-client foundation for the next StoryRig
visual Studio. It deliberately has no framework or styling dependency.

The first slice wraps existing versioned endpoints for project browsing and
scene-composition read/write. Scene documents remain opaque at the API boundary
until the character and timeline editors introduce focused domain types.

## Development

Requires Node.js 20 or newer.

```sh
npm install
npm run typecheck
npm test
```

The client uses same-origin `/api/v1` requests by default. It does not approve
stories, bypass optimistic version checks, or add new server-side behavior.
