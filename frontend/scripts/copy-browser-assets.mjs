import { copyFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const frontendRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const source = resolve(frontendRoot, "dist");
const destination = resolve(frontendRoot, "../src/storyrig/static");
await mkdir(destination, { recursive: true });
for (const asset of [
  "api.js",
  "project-browser.js",
  "scene-studio.js",
  "character-designer.js",
  "prop-designer.js",
  "scene-template-designer.js",
]) {
  await copyFile(resolve(source, asset), resolve(destination, asset));
}
