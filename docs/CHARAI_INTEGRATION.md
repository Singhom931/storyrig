# CharAI character system integration

This integration brings CharAI's character model into StoryRig without replacing StoryRig's director, scene, timeline, approval, or production-job architecture.

## Character families

CharAI separates anatomy instead of forcing every subject through a humanoid skeleton:

- Human skins: detailed face, body proportions, hair, clothing, accessories, and authored visual identity.
- Animal puppets: dedicated quadruped, bird, snake, amphibian, and other animal rigs.
- Creature designs: humanoid fantasy skins and dedicated creature puppets, including dragons and other non-human bodies.

The pinned upstream snapshot contains 224 skin definitions (204 modern v2 skins and 20 classic skins), 46 animal/creature puppet definitions, and 70 action modules. Character Studio lists modern v2 designs first and marks classic designs explicitly. Prompt generation follows the selected family's documented schema rather than mixing classic and v2 fields. This includes modern and classic designs, humanoid fantasy/monster forms, quadrupeds, birds, snakes, amphibians, dragons, and other non-human bodies. The bundled catalogue is local and records the exact upstream commit.

## Integration boundaries

- StoryRig owns persistent character IDs, story cast membership, scene placement, approval, audio, and final export.
- CharAI owns its skin/puppet visual schema and deterministic character animation behavior.
- A saved StoryRig character is a versioned JSON record. It is data, not JavaScript source.
- The adapter must generate any CharAI registration wrapper itself from validated JSON. Never execute model-generated JavaScript or accept arbitrary script strings from API clients.
- Human skins and animal/creature puppets remain separate forms. Do not map quadrupeds onto the existing two-arm/two-leg humanoid rig.
- The initial engine target is 2D side-view. StoryRig's existing world, camera, scene, and audio pipeline remains authoritative.

## Persistence API

The first integration slice adds a separate /api/v1/library/charai-characters resource. It stores stable IDs, display names, anatomy family, CharAI form, source prompt, optional upstream base character, validated JSON definition, provenance, license, attribution, and optimistic versions in the existing director database.

This resource is intentionally separate from the legacy geometric CharacterDefinition library so existing projects remain backward compatible.

## Upstream licensing and attribution

Upstream: https://github.com/riponcm/CharAI

- Engine source: Apache License 2.0.
- Ready-made character designs: CC BY 4.0.
- Keep upstream LICENSE, LICENSE-CHARACTERS, and NOTICE when redistributing code or ready-made designs.
- Credit the engine in the app About/footer/readme using the line specified by upstream docs/HOSTS.md.
- Videos containing upstream ready-made characters require the attribution line specified by upstream docs/HOSTS.md. User-created original designs do not automatically require that credit.

Upstream source and library commit must be pinned and recorded before vendoring the runtime/catalogue. Do not treat the combined package metadata as a substitute for the distinct engine and character licenses.

## Current implementation status

1. Complete: the pinned CharAI engine and full local catalogue are vendored (224 skins: 204 modern v2 and 20 classic; 46 animal/creature puppets; 70 action modules).
2. Complete: Character Studio uses the real CharAI browser engine, lists modern v2 skins first, labels classic designs, supports prompt-based JSON-safe remixing, previews generated designs, and saves versioned characters.
3. Complete: saved human, animal, and creature designs are available to Creator cast selection with stable IDs, role labels, visual profiles, provenance, and attribution.
4. Complete: auto-composition resolves saved cast IDs and preserves the same CharAI definition across scenes. The scene renderer samples deterministic CharAI frames and composites the transparent SVG layer with the environment and other scene elements; MP4 production export uses that scene renderer.
5. Complete: the production CharAI renderer accepts all 70 bundled no-argument action modules for human skins. Animal and creature puppets retain the species-compatible locomotion/action subset. The generic StoryRig director motion vocabulary remains separate and maps its supported motions to CharAI equivalents; arbitrary action DSL is never accepted.
6. Complete: StoryRig prop definitions used by CharAI human scenes are adapted into renderer-owned native CharAI prop definitions. Authored pickup and release events compile to native `pickup(prop=...)` and `drop()` actions; the same prop is rendered and animated by CharAI instead of being duplicated in the loose-prop layer. Native props are included in automatic camera framing. The adapter uses validated data only and generates the SVG drawing function inside the trusted renderer.
7. Remaining: extend the native adapter to throwing and two-character handover choreography, support initial held-prop state across scene boundaries, add broader prop/material and character-contact visual regression coverage, and continue improving director-to-CharAI acting translation.

The engine and catalogue are bundled locally; production rendering does not fetch upstream assets at runtime. The action validator permits only known action names and explicitly bounded named arguments; arbitrary DSL or JavaScript remains rejected.