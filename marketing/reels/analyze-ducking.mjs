#!/usr/bin/env node
/**
 * Analizador automático de voz para Auto-Ducking estilo Instagram Edits (100% local, $0).
 * Lee cada public/audio/*.wav (PCM 16-bit) y genera src/voice-ducking.json con la curva
 * de volumen de la música cada 0.1 segundos:
 *   - Cuando habla la voz → baja suavemente a ~0.10 (10%)
 *   - En pausas / respiros / cierre → sube suavemente a ~0.27 (27%)
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const reelsData = JSON.parse(fs.readFileSync(path.join(__dirname, "src", "reels.json"), "utf8"));
const outJson = path.join(__dirname, "src", "voice-ducking.json");

const DUCK_LOW = 0.10;   // Volumen música cuando hay voz
const DUCK_HIGH = 0.27;  // Volumen música en pausas y cierre
const STEP_SEC = 0.1;    // 10 muestras por segundo

function parseWavPcm16(filePath) {
  const buf = fs.readFileSync(filePath);
  if (buf.length < 44 || buf.toString("ascii", 0, 4) !== "RIFF") return null;

  let offset = 12;
  let sampleRate = 24000;
  let channels = 1;
  let bitsPerSample = 16;
  let dataStart = 44;
  let dataLength = buf.length - 44;

  while (offset + 8 <= buf.length) {
    const id = buf.toString("ascii", offset, offset + 4);
    const size = buf.readUInt32LE(offset + 4);
    if (id === "fmt ") {
      channels = buf.readUInt16LE(offset + 10);
      sampleRate = buf.readUInt32LE(offset + 12);
      bitsPerSample = buf.readUInt16LE(offset + 22);
    } else if (id === "data") {
      dataStart = offset + 8;
      dataLength = Math.min(size, buf.length - dataStart);
      break;
    }
    offset += 8 + size + (size % 2);
  }

  if (bitsPerSample !== 16) return null;
  return { buf, sampleRate, channels, dataStart, dataLength };
}

function buildDuckingCurve(filePath) {
  const wav = parseWavPcm16(filePath);
  if (!wav) return null;

  const bytesPerFrame = 2 * wav.channels;
  const totalFrames = Math.floor(wav.dataLength / bytesPerFrame);
  const windowFrames = Math.max(1, Math.floor(wav.sampleRate * STEP_SEC));
  const numSteps = Math.ceil(totalFrames / windowFrames);

  const rawTargets = [];
  for (let s = 0; s < numSteps; s++) {
    const startFrame = s * windowFrames;
    const endFrame = Math.min(totalFrames, startFrame + windowFrames);
    let sumSq = 0;
    let count = 0;
    for (let f = startFrame; f < endFrame; f += 2) {
      const sample = wav.buf.readInt16LE(wav.dataStart + f * bytesPerFrame) / 32768;
      sumSq += sample * sample;
      count++;
    }
    const rms = count > 0 ? Math.sqrt(sumSq / count) : 0;
    // Umbral de voz hablada: > 0.018 RMS activa ducking inmediato
    rawTargets.push(rms > 0.018 ? DUCK_LOW : DUCK_HIGH);
  }

  // Suavizado natural (ataque rápido al bajar cuando empieza a hablar, subida suave al soltar)
  const smoothed = [];
  let current = DUCK_HIGH;
  for (let i = 0; i < rawTargets.length; i++) {
    // Look-ahead de 0.1s para bajar un instante antes de que entre la voz
    const target = Math.min(rawTargets[i], rawTargets[Math.min(rawTargets.length - 1, i + 1)]);
    const alpha = target < current ? 0.65 : 0.22;
    current = current + (target - current) * alpha;
    smoothed.push(Number(current.toFixed(3)));
  }
  return smoothed;
}

let existing = {};
if (fs.existsSync(outJson)) {
  try {
    existing = JSON.parse(fs.readFileSync(outJson, "utf8"));
  } catch {
    existing = {};
  }
}

let analyzed = 0;
for (const reel of reelsData.reels) {
  const relAudio = reel.audioFile || `audio/${reel.outputFile.replace(/\.mp4$/i, ".wav")}`;
  const wavPath = path.join(__dirname, "public", relAudio);
  if (fs.existsSync(wavPath)) {
    const curve = buildDuckingCurve(wavPath);
    if (curve && curve.length > 0) {
      existing[reel.id] = curve;
      analyzed++;
    }
  }
}

fs.writeFileSync(outJson, JSON.stringify(existing, null, 2) + "\n", "utf8");
console.log(`✓ Curvas de auto-ducking actualizadas para ${analyzed} Reels → src/voice-ducking.json`);
