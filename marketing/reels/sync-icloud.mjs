#!/usr/bin/env node
/**
 * Sincronización automática 100% local de Reels MP4 a iCloud Drive (macOS) — VIDA EN ORDEN
 * Copia los videos renderizados de marketing/reels/out/*.mp4 a:
 *   ~/Library/Mobile Documents/com~apple~CloudDocs/VIDA EN ORDEN - Reels/
 * para que aparezcan solos en la app "Archivos" de tu iPhone listos para subir a IG/FB/TikTok/Shorts.
 *
 * Uso:
 *   node sync-icloud.mjs                          # sincroniza todos los MP4 de out/
 *   node sync-icloud.mjs --file=out/01-foo.mp4    # sincroniza solo 1 archivo recién renderizado
 *   VIDA_ICLOUD_DIR="/otra/ruta" node sync-icloud.mjs
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.join(__dirname, "out");
const defaultIcloudRoot = path.join(os.homedir(), "Library", "Mobile Documents", "com~apple~CloudDocs");
const targetDir = process.env.VIDA_ICLOUD_DIR || path.join(defaultIcloudRoot, "VIDA EN ORDEN - Reels");

function parseOnlyFileArg() {
  const arg = process.argv.find((a) => a.startsWith("--file="));
  if (!arg) return null;
  const rel = arg.slice("--file=".length).trim();
  return path.isAbsolute(rel) ? rel : path.join(__dirname, rel);
}

function shouldCopy(src, dst) {
  if (!fs.existsSync(dst)) return true;
  const s = fs.statSync(src);
  const d = fs.statSync(dst);
  return s.size !== d.size || s.mtimeMs > d.mtimeMs;
}

export function syncReelsToIcloud(onlyFilePath = null) {
  // Si no estamos en macOS con iCloud Drive activo (y no se pasó VIDA_ICLOUD_DIR), avisar sin romper el render
  if (!process.env.VIDA_ICLOUD_DIR && !fs.existsSync(defaultIcloudRoot)) {
    console.log("ℹ️  iCloud Drive no detectado en este equipo (se omite copia automática a iCloud).");
    return { copied: 0, skipped: 0, targetDir };
  }

  fs.mkdirSync(targetDir, { recursive: true });

  let files = [];
  if (onlyFilePath) {
    if (fs.existsSync(onlyFilePath)) {
      files = [onlyFilePath];
    } else {
      console.log(`⚠️  Archivo no encontrado para subir a iCloud: ${onlyFilePath}`);
      return { copied: 0, skipped: 0, targetDir };
    }
  } else if (fs.existsSync(outDir)) {
    files = fs
      .readdirSync(outDir)
      .filter((f) => f.toLowerCase().endsWith(".mp4"))
      .sort()
      .map((f) => path.join(outDir, f));
  }

  if (files.length === 0) {
    console.log("ℹ️  No hay archivos .mp4 en marketing/reels/out/ todavía.");
    return { copied: 0, skipped: 0, targetDir };
  }

  let copied = 0;
  let skipped = 0;
  for (const src of files) {
    const name = path.basename(src);
    const dst = path.join(targetDir, name);
    if (shouldCopy(src, dst)) {
      fs.copyFileSync(src, dst);
      copied++;
      console.log(`☁️  Subido a iCloud: ${name}`);
    } else {
      skipped++;
    }
  }

  console.log(`\n✓ iCloud sincronizado (${copied} nuevos/actualizados, ${skipped} ya al día)`);
  console.log(`  📱 En tu iPhone abre: Archivos → iCloud Drive → VIDA EN ORDEN - Reels`);
  return { copied, skipped, targetDir };
}

// Ejecución directa por CLI
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  const onlyFile = parseOnlyFileArg();
  syncReelsToIcloud(onlyFile);
}
