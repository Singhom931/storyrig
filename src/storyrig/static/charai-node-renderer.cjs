#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const assetRoot = path.resolve(process.argv[2] || "");
const payload = JSON.parse(fs.readFileSync(0, "utf8"));
globalThis.self = globalThis;

function runBundle(file) {
  const source = fs.readFileSync(file, "utf8");
  const wrapped = "(function (module, exports, require) {" + source + "\n})";
  vm.runInThisContext(wrapped, { filename: file }).call(globalThis);
}

for (const file of [
  "charai-engine.js",
  "charai-library-humans.js",
  "charai-library-puppets.js",
  "charai-actions.js",
  "charai-storyrig-actions.js",
]) {
  runBundle(path.join(assetRoot, file));
}

const skins = globalThis.CharSkins || {};
const puppets = globalThis.CharPuppets || {};
for (const character of payload.characters || []) {
  if (character.form === "skin") {
    if (character.definition && Object.keys(character.definition).length) {
      skins[character.id] = character.definition;
    } else if (character.base_character && skins[character.base_character]) {
      skins[character.id] = skins[character.base_character];
    } else {
      throw new Error("Missing CharAI skin definition for " + character.id);
    }
  } else if (character.form === "puppet") {
    if (character.definition && Object.keys(character.definition).length) {
      if (!globalThis.CharQuad || typeof globalThis.CharQuad.make !== "function") {
        throw new Error("CharAI quadruped/puppet factory is unavailable.");
      }
      puppets[character.id] = globalThis.CharQuad.make(character.definition);
    } else if (character.base_character && puppets[character.base_character]) {
      puppets[character.id] = puppets[character.base_character];
    } else {
      throw new Error("Missing CharAI puppet definition for " + character.id);
    }
  } else {
    throw new Error("Unsupported CharAI form for " + character.id);
  }
}

const lib = {
  skins,
  sets: globalThis.CharSets || {},
  puppets,
  props: globalThis.CharProps || {},
};
const parsed = globalThis.CharScript.parse(payload.script);
const film = globalThis.CharStage.compile(parsed, lib);
const errors = (film.diagnostics || []).filter(item => item.severity === "error");
if (errors.length) {
  process.stderr.write(JSON.stringify(errors));
  process.exit(2);
}

const frames = (payload.times || [0]).map(time => film.frame(time));
process.stdout.write(JSON.stringify({
  duration: film.duration,
  diagnostics: film.diagnostics || [],
  frames,
}));
