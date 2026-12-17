#!/usr/bin/env node
/**
 * Agrega música de fondo con auto-ducking estilo Edits a los MP4 YA RENDERIZADOS
 * en marketing/reels/out/ (sin volver a renderizar el video en Remotion: tarda ~1 seg/video
 * porque usa -c:v copy sin pérdida de calidad) y los vuelve a subir a iCloud Drive.
 *
 * Uso:
 *   npm run music:fix-existing
 *   node add-music-existing.mjs --force               # reaplica música a todos
 *   node add-music-existing.mjs --dir="/otra/carpeta" # procesa otra carpeta (ej. iCloud)
 */

import { execFileSync, execSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { syncReelsToIcloud } from "./sync-icloud.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const musicPath = path.join(__dirname, "public", "music", "bg-calma.wav");
const force = process.argv.includes("--force");
const dirArg = process.argv.find((a) => a.startsWith("--dir="));
const targetDir = dirArg ? dirArg.slice("--dir=".length).trim() : path.join(__dirname, "out");
const markerPath = path.join(targetDir, ".music-mixed.json");

function findFfmpeg() {
  // 1. Intentar ffmpeg del sistema (PATH o rutas estándar de Homebrew en Mac Apple Silicon / Intel)
  for (const sysPath of ["/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"]) {
    if (fs.existsSync(sysPath)) return { bin: sysPath, libDir: null };
  }
  try {
    const resolved = execSync("which ffmpeg", { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
    if (resolved) return { bin: resolved, libDir: null };
  } catch {
    // continuar al fallback de Remotion
  }

  // 2. Fallback al ffmpeg incluido con Remotion en node_modules/@remotion/compositor-*
  const remotionDir = path.join(__dirname, "node_modules", "@remotion");
  if (fs.existsSync(remotionDir)) {
    for (const entry of fs.readdirSync(remotionDir)) {
      if (entry.startsWith("compositor-")) {
        const dir = path.join(remotionDir, entry);
        const candidate = path.join(dir, "ffmpeg");
        if (fs.existsSync(candidate)) return { bin: candidate, libDir: dir };
      }
    }
  }
  return null;
}

if (!fs.existsSync(musicPath)) {
  console.log("🎵 Generando public/music/bg-calma.wav...");
  execSync("node generate-music.mjs", { cwd: __dirname, stdio: "inherit" });
}

const ffmpegInfo = findFfmpeg();
if (!ffmpegInfo) {
  console.error("❌ No se encontró ffmpeg. Instálalo en tu Mac con: brew install ffmpeg");
  process.exit(1);
}

const ffmpegEnv = { ...process.env };
if (ffmpegInfo.libDir) {
  ffmpegEnv.DYLD_LIBRARY_PATH = ffmpegInfo.libDir + (ffmpegEnv.DYLD_LIBRARY_PATH ? `:${ffmpegEnv.DYLD_LIBRARY_PATH}` : "");
  ffmpegEnv.LD_LIBRARY_PATH = ffmpegInfo.libDir + (ffmpegEnv.LD_LIBRARY_PATH ? `:${ffmpegEnv.LD_LIBRARY_PATH}` : "");
}

if (!fs.existsSync(targetDir)) {
  console.log(`ℹ️  La carpeta no existe todavía: ${targetDir}`);
  process.exit(0);
}

let mixed = {};
if (fs.existsSync(markerPath)) {
  try {
    mixed = JSON.parse(fs.readFileSync(markerPath, "utf8"));
  } catch {
    mixed = {};
  }
}

const mp4s = fs
  .readdirSync(targetDir)
  .filter((f) => f.toLowerCase().endsWith(".mp4") && !f.endsWith(".tmp.mp4"))
  .sort();

if (mp4s.length === 0) {
  console.log(`ℹ️  No se encontraron videos .mp4 en ${targetDir}`);
  process.exit(0);
}

function supportsSidechain() {
  try {
    const out = execFileSync(ffmpegInfo.bin, ["-hide_banner", "-filters"], {
      encoding: "utf8",
      env: ffmpegEnv,
      cwd: ffmpegInfo.libDir || __dirname,
      stdio: ["ignore", "pipe", "pipe"],
    });
    return out.includes("sidechaincompress") && out.includes("asplit") && out.includes("afade");
  } catch {
    return false;
  }
}

const hasSidechain = supportsSidechain();
console.log(
  hasSidechain
    ? `🎚️  Agregando música con auto-ducking real estilo Edits (sidechaincompress) a ${mp4s.length} videos...\n`
    : `🎵 Agregando música suave de fondo (modo compatible) a ${mp4s.length} videos...\n`
);

let updated = 0;
let skipped = 0;

for (const file of mp4s) {
  const fullPath = path.join(targetDir, file);
  const stat = fs.statSync(fullPath);
  if (!force && mixed[file] && mixed[file] === stat.size) {
    skipped++;
    continue;
  }

  const tmpPath = path.join(targetDir, `${file}.tmp.mp4`);

  const filterComplex = hasSidechain
    ? [
        "[0:a]asplit=2[voice][sc]",
        "[1:a]volume=0.28,afade=t=in:st=0:d=0.5[bg]",
        "[bg][sc]sidechaincompress=threshold=0.02:ratio=6:attack=35:release=380:makeup=1[bgduck]",
        "[voice][bgduck]amix=inputs=2:duration=first:dropout_transition=1:normalize=0[aout]",
      ].join(";")
    : "[1:a]volume=0.14[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=1:normalize=0[aout]";

  try {
    execFileSync(
      ffmpegInfo.bin,
      [
        "-y",
        "-i", fullPath,
        "-stream_loop", "-1",
        "-i", musicPath,
        "-filter_complex", filterComplex,
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        tmpPath,
      ],
      {
        stdio: "pipe",
        env: ffmpegEnv,
        cwd: ffmpegInfo.libDir || __dirname,
      }
    );

    fs.renameSync(tmpPath, fullPath);
    mixed[file] = fs.statSync(fullPath).size;
    updated++;
    console.log(`✓ Música + auto-ducking aplicados (sin re-render): ${file}`);
  } catch (err) {
    if (fs.existsSync(tmpPath)) fs.unlinkSync(tmpPath);
    console.error(`⚠️  No se pudo procesar ${file}:`, err.stderr ? err.stderr.toString().slice(-300) : err.message);
  }
}

fs.writeFileSync(markerPath, JSON.stringify(mixed, null, 2) + "\n", "utf8");
console.log(`\n✓ Listo: ${updated} videos actualizados con música auto-ducking (${skipped} ya tenían música).`);

// Si procesamos out/, sincronizar automáticamente a iCloud Drive
if (!dirArg && updated > 0) {
  syncReelsToIcloud();
}
