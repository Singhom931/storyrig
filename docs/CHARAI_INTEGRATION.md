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

## Follow-on implementation slices

1. Complete: vendor the pinned CharAI engine, all 224 skins, all 46 animal/creature puppets, all 70 actions, and upstream license notices.
2. Add a browser-backed CharAI renderer for transparent character previews and deterministic animation sampling.
3. Upgrade Character Designer into a prompt-to-character studio with category-specific controls, live preview, and versioned save.
4. Add cast selection and role assignment to movie creation. StoryBrief cast_ids must resolve to saved library IDs; scene drafts must preserve those IDs and their visual profiles.
5. Add visual regression/contact-sheet tests for humans, quadrupeds, birds, serpents, and creatures, plus identity continuity across scenes.

The current branch includes the pinned compiled engine bundle and full upstream character/action catalogue, a browser-backed character studio, prompt-based structured skin/puppet remixing, versioned persistence, and a Creator cast picker with role assignment. The Creator sends selected saved character IDs, their role labels, visual profiles, and attribution notices to the director. Final scene rendering still needs the next adapter: the current production renderer does not yet composite CharAI actors and puppets into exported frames.
