#!/usr/bin/env node
/**
 * Render batch 100% local en Remotion — VIDA EN ORDEN
 * Regla permanente: garantiza que todos los Reels tengan locución (voz estilo EducArte)
 * antes de exportar marketing/reels/out/*.mp4 sin gastar créditos.
 */

import { execSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { syncReelsToIcloud } from "./sync-icloud.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "src", "reels.json"), "utf8"));
const timingsPath = path.join(__dirname, "src", "voice-timings.json");
const outDir = path.join(__dirname, "out");
const skipIcloud = process.argv.includes("--no-icloud");
fs.mkdirSync(outDir, { recursive: true });

const sfxFiles = ["impact.wav", "whoosh.wav", "pop.wav"];
const missingSfx = sfxFiles.some((f) => !fs.existsSync(path.join(__dirname, "public", "sfx", f)));
if (missingSfx) {
  console.log("🔊 Generando los 3 efectos de sonido locales (.wav, sin ffmpeg)...");
  execSync("node generate-sfx.mjs", { cwd: __dirname, stdio: "inherit" });
}

let timings = {};
if (fs.existsSync(timingsPath)) {
  try {
    timings = JSON.parse(fs.readFileSync(timingsPath, "utf8"));
  } catch {
    timings = {};
  }
}

const missingVoice = data.reels.some((reel) => {
  const relAudio = reel.audioFile || `audio/${reel.outputFile.replace(/\.mp4$/i, ".wav")}`;
  const wavPath = path.join(__dirname, "public", relAudio);
  return !fs.existsSync(wavPath) || !(Number(timings[reel.id]) > 0);
});

if (missingVoice && !process.argv.includes("--sin-voz")) {
  console.log("🎙️  Faltan audios de locución; generando voces estilo EducArte (Gemini TTS $0) antes de renderizar...\n");
  execSync("node generate-voice.mjs", {
    cwd: __dirname,
    stdio: "inherit",
  });
}

if (!fs.existsSync(path.join(__dirname, "public", "music", "bg-calma.wav"))) {
  console.log("🎵 Generando música ambiental local libre de derechos (public/music/bg-calma.wav)...");
  execSync("node generate-music.mjs", { cwd: __dirname, stdio: "inherit" });
}
console.log("🎚️  Calculando curvas de auto-ducking (sube/baja volumen según la voz, estilo Edits)...");
execSync("node analyze-ducking.mjs", { cwd: __dirname, stdio: "inherit" });

for (const reel of data.reels) {
  const outPath = path.join("out", reel.outputFile);
  console.log(`\n→ Renderizando ${reel.id} → ${outPath} (1080x1920, con voz, 30fps)...`);
  execSync(`npx remotion render src/index.ts ${reel.id} ${outPath}`, {
    cwd: __dirname,
    stdio: "inherit",
  });
  if (!skipIcloud) {
    syncReelsToIcloud(path.join(__dirname, outPath));
  }
}

console.log(`\n✓ Listo: ${data.reels.length} Reels MP4 CON VOZ renderizados en marketing/reels/out/ a costo $0.`);
