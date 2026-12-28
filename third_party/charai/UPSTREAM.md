# Vendored CharAI snapshot

- Upstream repository: https://github.com/riponcm/CharAI
- Pinned commit: c9d07f2164db328e68bba929c2d8cb22748a74f3
- Engine release: 2.2.0
- Vendored engine bundle: src/storyrig/static/charai-engine.js
- Full pinned catalogue: 224 skin definitions, 46 animal/creature puppet definitions, and 70 action modules.
- Catalogue assets are bundled locally; Studio does not fetch character definitions from upstream at runtime.

The snapshot preserves each upstream source file's header and its original file boundary. The engine and actions are covered by Apache License 2.0. Ready-made character definitions in skins/ (except mannequin.js and classic-mannequin.js) and extras/puppets/ are CC BY 4.0. The two mannequin base definitions are Apache-2.0. See LICENSE, LICENSE-CHARACTERS, and NOTICE. Do not flatten these distinctions when saving, adapting, or exporting a character.
