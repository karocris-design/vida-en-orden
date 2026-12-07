#!/usr/bin/env node
/**
 * Render batch 100% local en Remotion — VIDA EN ORDEN
 * Exporta todos los Reels de src/reels.json a marketing/reels/out/*.mp4 sin gastar créditos.
 */

import { execSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "src", "reels.json"), "utf8"));
const outDir = path.join(__dirname, "out");
fs.mkdirSync(outDir, { recursive: true });

for (const reel of data.reels) {
  const outPath = path.join("out", reel.outputFile);
  console.log(`\n→ Renderizando ${reel.id} → ${outPath} (1080x1920, 22s, 30fps)...`);
  execSync(`npx remotion render src/index.ts ${reel.id} ${outPath}`, {
    cwd: __dirname,
    stdio: "inherit",
  });
}

console.log(`\n✓ Listo: ${data.reels.length} Reels MP4 renderizados en marketing/reels/out/ a costo $0.`);
