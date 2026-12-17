#!/usr/bin/env node
/**
 * Generador 100% local de música ambiental cálida (libre de derechos, costo $0)
 * para los Reels de VIDA EN ORDEN: public/music/bg-calma.wav (65 segundos).
 *
 * Si quieres usar tu propia canción libre de derechos, solo reemplaza
 * public/music/bg-calma.wav (este script NO la sobreescribe a menos que uses --force).
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const musicDir = path.join(__dirname, "public", "music");
const outPath = path.join(musicDir, "bg-calma.wav");
const force = process.argv.includes("--force");

fs.mkdirSync(musicDir, { recursive: true });

if (fs.existsSync(outPath) && !force) {
  console.log("✓ Música de fondo ya existe: public/music/bg-calma.wav (usa --force para regenerar)");
  process.exit(0);
}

const sampleRate = 44100;
const durationSec = 32; // Exacto 2 ciclos de 16s para loop limpio sin saltos
const totalSamples = sampleRate * durationSec;
const samples = new Float32Array(totalSamples);

// Progresión cálida editorial (Cmaj7 -> Am7 -> Fmaj7 -> G6) en Hz suaves (octava media-baja)
const chords = [
  [130.81, 196.0, 246.94, 329.63], // Cmaj7
  [110.0, 164.81, 220.0, 261.63],  // Am7
  [174.61, 220.0, 261.63, 329.63], // Fmaj7
  [196.0, 246.94, 293.66, 329.63], // G6
];

const chordLen = 4.0; // 4 segundos por acorde (ritmo sereno 60 BPM)

for (let i = 0; i < totalSamples; i++) {
  const t = i / sampleRate;
  const chordIdx = Math.floor(t / chordLen) % chords.length;
  const localT = t % chordLen;
  const chord = chords[chordIdx];

  // Envolvente suave de teclado eléctrico (Rhodes cálido) con ataque blando y caída natural
  const attack = Math.min(1, localT / 0.14);
  const decay = Math.exp(-localT * 0.62);
  const padEnv = attack * (0.35 + 0.65 * decay);

  // Pulso sutil de arpegio en el tiempo 2.0s para dar movimiento sin distraer de la voz
  const subT = (t + 2.0) % chordLen;
  const subEnv = Math.min(1, subT / 0.08) * Math.exp(-subT * 1.4) * 0.22;

  let val = 0;
  for (let n = 0; n < chord.length; n++) {
    const f = chord[n];
    // Fundamental + 2º armónico muy suave para calidez
    val += Math.sin(2 * Math.PI * f * t) * 0.22 * padEnv;
    val += Math.sin(2 * Math.PI * f * 2 * t) * 0.045 * padEnv;
  }
  // Nota alta delicada en el tiempo medio
  const topNote = chord[3] * 2;
  val += Math.sin(2 * Math.PI * topNote * t) * subEnv * 0.35;

  // Fade-in inicial (1.0s) y fade-out final (1.5s) para loop limpio
  const fadeIn = Math.min(1, t / 1.0);
  const fadeOut = Math.min(1, (durationSec - t) / 1.5);

  samples[i] = val * fadeIn * fadeOut * 0.65;
}

// Escribir WAV PCM 16-bit mono
const dataSize = totalSamples * 2;
const buffer = Buffer.alloc(44 + dataSize);
buffer.write("RIFF", 0);
buffer.writeUInt32LE(36 + dataSize, 4);
buffer.write("WAVE", 8);
buffer.write("fmt ", 12);
buffer.writeUInt32LE(16, 16);
buffer.writeUInt16LE(1, 20); // PCM
buffer.writeUInt16LE(1, 22); // Mono
buffer.writeUInt32LE(sampleRate, 24);
buffer.writeUInt32LE(sampleRate * 2, 28);
buffer.writeUInt16LE(2, 32);
buffer.writeUInt16LE(16, 34);
buffer.write("data", 36);
buffer.writeUInt32LE(dataSize, 40);

for (let i = 0; i < totalSamples; i++) {
  const clamped = Math.max(-1, Math.min(1, samples[i]));
  buffer.writeInt16LE(Math.round(clamped * 32767), 44 + i * 2);
}

fs.writeFileSync(outPath, buffer);
console.log(`✓ Música ambiental generada localmente (costo $0): public/music/bg-calma.wav (${durationSec}s)`);
