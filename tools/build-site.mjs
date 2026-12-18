import { copyFileSync, mkdirSync, rmSync } from "node:fs";

// Only ship the public PWA. Keep repository docs, tests and legacy scripts out.
const assets = [
  "index.html",
  "style.css",
  "save.js",
  "gm.schema.js",
  "app.js",
  "service-worker.js",
  "manifest.json",
  "icon-192.png",
  "icon-512.png",
];

const root = new URL("../", import.meta.url);
const output = new URL("dist/", root);
rmSync(output, { recursive: true, force: true });
mkdirSync(output);
for (const name of assets) {
  copyFileSync(new URL(name, root), new URL(name, output));
}
console.log(`Staged ${assets.length} public files in dist/`);
