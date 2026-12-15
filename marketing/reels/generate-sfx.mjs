#!/usr/bin/env node
/**
 * Generador local de 3 efectos de sonido (SFX) en WAV nativo — VIDA EN ORDEN
 * 100% Node.js puro: sin internet, sin licencias, sin dependencias y sin ffmpeg extra en Mac.
 *
 * Genera en marketing/reels/public/sfx/:
 *   - impact.wav : impacto suave al seg 0.0 (titular gigante)
 *   - whoosh.wav : barrido limpio para el corte de contraste (1.3s) y entrada de la App (2.8s)
 *   - pop.wav    : pop discreto al aparecer cada paso o tarjeta
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SFX_DIR = path.join(__dirname, "public", "sfx");
const SAMPLE_RATE = 44100;

function writeWav(filePath, floatSamples, sampleRate = SAMPLE_RATE) {
  const numSamples = floatSamples.length;
  const pcm = Buffer.alloc(numSamples * 2);
  for (let i = 0; i < numSamples; i++) {
    const clamped = Math.max(-1, Math.min(1, floatSamples[i]));
    pcm.writeInt16LE(Math.round(clamped * 32767), i * 2);
  }

  const header = Buffer.alloc(44);
  const byteRate = sampleRate * 2;
  header.write("RIFF", 0);
  header.writeUInt32LE(36 + pcm.length, 4);
  header.write("WAVE", 8);
  header.write("fmt ", 12);
  header.writeUInt32LE(16, 16);
  header.writeUInt16LE(1, 20); // PCM
  header.writeUInt16LE(1, 22); // mono
  header.writeUInt32LE(sampleRate, 24);
  header.writeUInt32LE(byteRate, 28);
  header.writeUInt16LE(2, 32); // blockAlign
  header.writeUInt16LE(16, 34); // bitsPerSample
  header.write("data", 36);
  header.writeUInt32LE(pcm.length, 40);

  fs.writeFileSync(filePath, Buffer.concat([header, pcm]));
}

/**
 * 1. Impacto suave editorial (~0.32 s)
 * Sub-golpe cálido (145 Hz -> 46 Hz) + cuerpo medio breve + ataque sedoso sin chasquido.
 */
function buildImpact() {
  const dur = 0.32;
  const n = Math.floor(SAMPLE_RATE * dur);
  const out = new Float64Array(n);
  let phaseSub = 0;
  let phaseBody = 0;

  for (let i = 0; i < n; i++) {
    const t = i / SAMPLE_RATE;
    const attack = Math.min(1, t / 0.008);
    const envSub = attack * Math.exp(-t * 10.5);
    const envBody = attack * Math.exp(-t * 24);

    const freqSub = 46 + (145 - 46) * Math.exp(-t * 22);
    const freqBody = 88 + (240 - 88) * Math.exp(-t * 32);

    phaseSub += (2 * Math.PI * freqSub) / SAMPLE_RATE;
    phaseBody += (2 * Math.PI * freqBody) / SAMPLE_RATE;

    const raw = Math.sin(phaseSub) * envSub * 0.78 + Math.sin(phaseBody) * envBody * 0.28;
    // Saturación suave para calidez editorial
    out[i] = Math.tanh(raw * 1.15) * 0.82;
  }
  return out;
}

/**
 * 2. Whoosh limpio (~0.26 s)
 * Ruido filtrado con filtro pasa-banda biquad cuyo centro barre 320 Hz -> 1900 Hz -> 480 Hz.
 */
function buildWhoosh() {
  const dur = 0.26;
  const n = Math.floor(SAMPLE_RATE * dur);
  const out = new Float64Array(n);

  // Generador pseudoaleatorio determinista (LCG) para sonido reproducible
  let seed = 133791;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return (seed / 0xffffffff) * 2 - 1;
  };

  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  const Q = 1.6;

  for (let i = 0; i < n; i++) {
    const p = i / (n - 1); // 0..1
    // Curva de frecuencia en campana suave
    const sweep = Math.sin(Math.PI * Math.pow(p, 0.85));
    const fc = 320 + 1650 * sweep;
    const w0 = (2 * Math.PI * fc) / SAMPLE_RATE;
    const alpha = Math.sin(w0) / (2 * Q);

    const b0 = alpha;
    const b1 = 0;
    const b2 = -alpha;
    const a0 = 1 + alpha;
    const a1 = -2 * Math.cos(w0);
    const a2 = 1 - alpha;

    const x0 = rand();
    const y0 = (b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
    x2 = x1;
    x1 = x0;
    y2 = y1;
    y1 = y0;

    // Envolvente de campana suave (Hann)
    const env = Math.pow(Math.sin(Math.PI * p), 1.35);
    out[i] = Math.tanh(y0 * 2.6) * env * 0.72;
  }
  return out;
}

/**
 * 3. Pop discreto (~0.11 s)
 * Burbuja/madera limpia (340 Hz -> 760 Hz rápido) con decaimiento ágil para tarjetas y pasos.
 */
function buildPop() {
  const dur = 0.11;
  const n = Math.floor(SAMPLE_RATE * dur);
  const out = new Float64Array(n);
  let phase = 0;
  let phaseHarm = 0;

  for (let i = 0; i < n; i++) {
    const t = i / SAMPLE_RATE;
    const attack = Math.min(1, t / 0.004);
    const env = attack * Math.exp(-t * 38);
    const freq = 340 + 420 * (1 - Math.exp(-t * 55));

    phase += (2 * Math.PI * freq) / SAMPLE_RATE;
    phaseHarm += (2 * Math.PI * freq * 2.02) / SAMPLE_RATE;

    const sig = Math.sin(phase) * 0.82 + Math.sin(phaseHarm) * 0.16 * Math.exp(-t * 60);
    out[i] = sig * env * 0.78;
  }
  return out;
}

function main() {
  fs.mkdirSync(SFX_DIR, { recursive: true });
  const specs = [
    { name: "impact.wav", samples: buildImpact() },
    { name: "whoosh.wav", samples: buildWhoosh() },
    { name: "pop.wav", samples: buildPop() },
  ];

  for (const s of specs) {
    const outPath = path.join(SFX_DIR, s.name);
    writeWav(outPath, s.samples);
    const kb = (fs.statSync(outPath).size / 1024).toFixed(1);
    const dur = (s.samples.length / SAMPLE_RATE).toFixed(2);
    console.log(`✓ public/sfx/${s.name} (${dur}s · ${kb} KB)`);
  }
  console.log("\n🎉 Listo: 3 SFX locales (.wav) generados sin ffmpeg ni dependencias externas.");
}

main();
