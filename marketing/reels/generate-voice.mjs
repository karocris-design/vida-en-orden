#!/usr/bin/env node
/**
 * Generador local de voz ágil estilo EducArte (Gemini TTS a costo $0) — VIDA EN ORDEN
 *
 * Regla permanente: TODOS los Reels de VIDA EN ORDEN llevan locución en voz natural,
 * cercana y ágil (nunca mudos).
 *
 * Uso:
 *   npm run voice                          # Genera los .wav faltantes de src/reels.json
 *   npm run voice:force                    # Regenera todas las voces aunque ya existan
 *   npm run voice:test                     # Genera prueba rápida de voz (1 petición)
 *   node generate-voice.mjs --only=Reel01-Pendientes
 *   node generate-voice.mjs --voice=Orus
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "../..");
const REELS_JSON_PATH = path.join(__dirname, "src", "reels.json");
const TIMINGS_PATH = path.join(__dirname, "src", "voice-timings.json");
const AUDIO_DIR = path.join(__dirname, "public", "audio");

const args = process.argv.slice(2);
const force = args.includes("--force");
const testMode = args.includes("--test-voz");
const onlyArg = args.find((a) => a.startsWith("--only="));
const onlyId = onlyArg ? onlyArg.split("=")[1] : null;
const voiceArg = args.find((a) => a.startsWith("--voice="));
const cliVoice = voiceArg ? voiceArg.split("=")[1] : null;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function loadEnvFile(filePath) {
  if (!fs.existsSync(filePath)) return false;
  const lines = fs.readFileSync(filePath, "utf8").split(/\r?\n/);
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq <= 0) continue;
    const key = line.slice(0, eq).trim();
    const val = line.slice(eq + 1).trim().replace(/^["']|["']$/g, "");
    if (!process.env[key] && val) process.env[key] = val;
  }
  return true;
}

function findEnvAndVoice() {
  const home = os.homedir();
  const candidateDirs = [
    __dirname,
    REPO_ROOT,
    path.resolve(REPO_ROOT, "..", "educ-arte-studio"),
    path.resolve(REPO_ROOT, "..", "Fabrica-Valor-Motivacion"),
    path.join(home, "educ-arte-studio"),
    path.join(home, "Fabrica-Valor-Motivacion"),
    path.join(home, "Documents", "educ-arte-studio"),
    path.join(home, "Documents", "Fabrica-Valor-Motivacion"),
    path.join(home, "Desktop", "educ-arte-studio"),
    path.join(home, "Desktop", "Fabrica-Valor-Motivacion"),
  ];

  for (const dir of candidateDirs) {
    if (!process.env.GEMINI_API_KEY) {
      loadEnvFile(path.join(dir, ".env"));
    }
  }

  let savedVoiceId = null;
  for (const dir of candidateDirs) {
    const vf = path.join(dir, ".gemini_voice_id");
    if (fs.existsSync(vf)) {
      const v = fs.readFileSync(vf, "utf8").trim();
      if (v) {
        savedVoiceId = v;
        break;
      }
    }
  }

  return {
    apiKey: process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY || "",
    savedVoiceId,
  };
}

/**
 * Recorta silencios muertos al inicio/fin y acorta pausas internas >260ms a 130ms
 * sobre PCM 16-bit signed LE mono (regla de ritmo ágil de EducArte, sin depender de ffmpeg).
 */
function trimAndTightenPcm(pcmBuf, sampleRate = 24000) {
  const totalSamples = Math.floor(pcmBuf.length / 2);
  if (totalSamples === 0) return pcmBuf;

  const winSamples = Math.floor(sampleRate * 0.01); // ventanas de 10ms
  const numWins = Math.floor(totalSamples / winSamples);
  const threshold = 420; // amplitud RMS ~ -38 dBFS

  const isSilent = new Uint8Array(numWins);
  for (let w = 0; w < numWins; w++) {
    let sumSq = 0;
    const start = w * winSamples;
    for (let i = 0; i < winSamples; i++) {
      const s = pcmBuf.readInt16LE((start + i) * 2);
      sumSq += s * s;
    }
    const rms = Math.sqrt(sumSq / winSamples);
    if (rms < threshold) isSilent[w] = 1;
  }

  // Encontrar primer y último bloque con voz (dejando 40ms de aire limpio)
  let first = 0;
  while (first < numWins && isSilent[first]) first++;
  let last = numWins - 1;
  while (last > first && isSilent[last]) last--;

  if (first >= last) return pcmBuf;

  const padWins = 4; // 40ms
  first = Math.max(0, first - padWins);
  last = Math.min(numWins - 1, last + padWins);

  const maxPauseWins = 26; // >260ms
  const keepPauseWins = 13; // acortar a 130ms

  const keptChunks = [];
  let silentRun = 0;
  for (let w = first; w <= last; w++) {
    if (isSilent[w]) {
      silentRun++;
      if (silentRun <= keepPauseWins) {
        keptChunks.push(pcmBuf.subarray(w * winSamples * 2, (w + 1) * winSamples * 2));
      }
    } else {
      if (silentRun > keepPauseWins && silentRun <= maxPauseWins) {
        // Pausa natural corta (<=260ms): restaurar ventanas omitidas para no sonar cortado
        for (let k = w - (silentRun - keepPauseWins); k < w; k++) {
          keptChunks.push(pcmBuf.subarray(k * winSamples * 2, (k + 1) * winSamples * 2));
        }
      }
      silentRun = 0;
      keptChunks.push(pcmBuf.subarray(w * winSamples * 2, (w + 1) * winSamples * 2));
    }
  }

  return Buffer.concat(keptChunks);
}

function pcmToWav(pcmBuf, sampleRate = 24000, channels = 1, bitsPerSample = 16) {
  const byteRate = (sampleRate * channels * bitsPerSample) / 8;
  const blockAlign = (channels * bitsPerSample) / 8;
  const header = Buffer.alloc(44);
  header.write("RIFF", 0);
  header.writeUInt32LE(36 + pcmBuf.length, 4);
  header.write("WAVE", 8);
  header.write("fmt ", 12);
  header.writeUInt32LE(16, 16); // PCM chunk size
  header.writeUInt16LE(1, 20); // PCM format
  header.writeUInt16LE(channels, 22);
  header.writeUInt32LE(sampleRate, 24);
  header.writeUInt32LE(byteRate, 28);
  header.writeUInt16LE(blockAlign, 32);
  header.writeUInt16LE(bitsPerSample, 34);
  header.write("data", 36);
  header.writeUInt32LE(pcmBuf.length, 40);
  return Buffer.concat([header, pcmBuf]);
}

function getWavDurationSec(wavPath) {
  const buf = fs.readFileSync(wavPath);
  if (buf.length < 44) return 22;
  const byteRate = buf.readUInt32LE(28);
  const dataBytes = buf.length - 44;
  if (!byteRate) return 22;
  return Number((dataBytes / byteRate).toFixed(2));
}

async function synthesizeGeminiTts({ apiKey, model, voiceName, style, text }) {
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
    model
  )}:generateContent?key=${encodeURIComponent(apiKey)}`;

  const prompt = `${style}\n\nLee exactamente el siguiente guion de Reel en español (sin agregar comentarios ni saludos extra):\n\n${text}`;

  const body = {
    contents: [{ parts: [{ text: prompt }] }],
    generationConfig: {
      responseModalities: ["AUDIO"],
      speechConfig: {
        voiceConfig: {
          prebuiltVoiceConfig: { voiceName },
        },
      },
    },
  };

  for (let attempt = 1; attempt <= 4; attempt++) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (res.status === 429 || res.status === 503) {
      const waitSec = 45;
      console.log(
        `⏳ Límite temporal de capa gratuita (${res.status}); esperando ${waitSec}s (reintento ${attempt}/4)...`
      );
      await sleep(waitSec * 1000);
      continue;
    }

    if (!res.ok) {
      const errText = await res.text();
      throw new Error(`Gemini TTS HTTP ${res.status}: ${errText.slice(0, 300)}`);
    }

    const json = await res.json();
    const parts = json?.candidates?.[0]?.content?.parts || [];
    const audioPart = parts.find((p) => p.inlineData?.data);
    if (!audioPart) {
      throw new Error("Gemini TTS no devolvió audio en la respuesta.");
    }

    const mime = audioPart.inlineData.mimeType || "audio/L16;rate=24000";
    const rateMatch = mime.match(/rate=(\d+)/i);
    const sampleRate = rateMatch ? Number(rateMatch[1]) : 24000;
    const rawBuf = Buffer.from(audioPart.inlineData.data, "base64");

    if (mime.includes("wav")) {
      return rawBuf;
    }
    const cleanPcm = trimAndTightenPcm(rawBuf, sampleRate);
    return pcmToWav(cleanPcm, sampleRate, 1, 16);
  }

  throw new Error("Se agotaron los reintentos por límite de Gemini TTS.");
}

async function main() {
  const data = JSON.parse(fs.readFileSync(REELS_JSON_PATH, "utf8"));
  const voiceCfg = data.voice || {};
  const { apiKey, savedVoiceId } = findEnvAndVoice();

  if (!apiKey) {
    console.error(
      "❌ No encontré GEMINI_API_KEY.\n" +
        "Copia tu archivo .env desde educ-arte-studio o Fabrica-Valor-Motivacion a marketing/reels/.env\n" +
        "o crea marketing/reels/.env con:\n  GEMINI_API_KEY=tu_clave_gratuita_de_google_ai_studio"
    );
    process.exit(1);
  }

  const model = process.env.GEMINI_TTS_MODEL || voiceCfg.model || "gemini-2.5-flash-preview-tts";
  const voiceName = cliVoice || process.env.GEMINI_VOICE_NAME || savedVoiceId || voiceCfg.voiceName || "Orus";
  const style =
    voiceCfg.style ||
    "Locutor cercano, cálido y ágil en español natural estilo EducArte: ritmo dinámico y claro, con ligera sonrisa en la voz.";

  fs.mkdirSync(AUDIO_DIR, { recursive: true });

  if (testMode) {
    console.log(`🎙️  Prueba rápida de voz (${voiceName} · ${model})...`);
    const wav = await synthesizeGeminiTts({
      apiKey,
      model,
      voiceName,
      style,
      text: "No te falta disciplina: traes veinticinco pendientes abiertos en la cabeza. En Vida en Orden lo resuelves en tres minutos.",
    });
    const out = path.join(AUDIO_DIR, "test-voz.wav");
    fs.writeFileSync(out, wav);
    console.log(`✅ Prueba guardada en ${out} (${getWavDurationSec(out)}s). Reprodúcela con: afplay "${out}"`);
    return;
  }

  let timings = {};
  if (fs.existsSync(TIMINGS_PATH)) {
    try {
      timings = JSON.parse(fs.readFileSync(TIMINGS_PATH, "utf8"));
    } catch {
      timings = {};
    }
  }

  const reels = data.reels.filter((r) => !onlyId || r.id === onlyId);
  let generatedCount = 0;

  for (let i = 0; i < reels.length; i++) {
    const reel = reels[i];
    if (!reel.voiceScript) {
      throw new Error(`El Reel ${reel.id} no tiene "voiceScript" en src/reels.json (la voz es obligatoria).`);
    }

    const relAudio = reel.audioFile || `audio/${reel.outputFile.replace(/\.mp4$/i, ".wav")}`;
    const wavPath = path.join(__dirname, "public", relAudio);
    fs.mkdirSync(path.dirname(wavPath), { recursive: true });

    if (!fs.existsSync(wavPath) || force) {
      if (generatedCount > 0) {
        console.log("⏳ Esperando 22s para respetar el límite gratuito de Gemini TTS (3/min)...");
        await sleep(22000);
      }
      console.log(`\n🎙️  Generando voz para ${reel.id} (${voiceName} · estilo EducArte)...`);
      const wav = await synthesizeGeminiTts({
        apiKey,
        model,
        voiceName,
        style,
        text: reel.voiceScript,
      });
      fs.writeFileSync(wavPath, wav);
      generatedCount++;
    }

    const dur = getWavDurationSec(wavPath);
    timings[reel.id] = dur;
    fs.writeFileSync(TIMINGS_PATH, JSON.stringify(timings, null, 2) + "\n");
    console.log(`✅ ${reel.id} → public/${relAudio} (${dur}s)`);
  }

  console.log(`\n🎉 Listo: voces sincronizadas en src/voice-timings.json (voz: ${voiceName}, costo $0).`);
}

main().catch((err) => {
  console.error("❌", err.message);
  process.exit(1);
});
